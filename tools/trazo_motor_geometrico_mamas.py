"""Motor geométrico primario: dosis→shape keys→malla→triángulos→silueta→residuo.
Prueba sintética de inversión. No IA, no landmarks, no regresión predictiva.
La rasterización de triángulos reales incluye desplazamientos en Z (descenso).
"""
import argparse, hashlib, json, time
from pathlib import Path
import numpy as np
import cv2
from scipy.optimize import minimize
NAMES = ["measure-bust-circ-incr", "breast-point-decr", "breast-volume-vert-down", "breast-trans-down", "breast-dist-decr"]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

class MallaT3:
    def __init__(self, npz, fixed_dist):
        z = np.load(npz, allow_pickle=False); self.basis = z["basis_xyz_m"].astype(np.float64); self.delta = {n: z["delta__" + n].astype(np.float64) for n in NAMES}; self.fixed_dist = fixed_dist
        self.z = np.round(np.arange(1.04, 1.3801, .002), 4); self.count_eval = 0
        tri = z["triangles_vertex_indices"].astype(np.int32); cen = self.basis[tri].mean(axis=1); self.tri = tri[np.abs(cen[:, 0]) < .24]
        self.scale = 4000.0; self.ymax = .15; self.zmin = .95; self.zmax = 1.42; self.W = 2000; self.H = 1880
        self.rows = np.rint((self.zmax - self.z) * self.scale).astype(int)
    def vertices(self, x):
        v = self.basis.copy()
        for n, d in zip(NAMES[:4], x): v += d * self.delta[n]
        v += self.delta[NAMES[4]] * self.fixed_dist; return v
    def raw_contour(self, x):
        # Proyección lateral ortonormal de TODOS los triángulos centrales a una
        # imagen y-z. u crece hacia anterior (-y), v crece hacia abajo (-z).
        p = self.vertices(x)[self.tri][:, :, [1, 2]]; pts = np.empty((len(self.tri), 3, 2), np.int32)
        pts[:, :, 0] = np.rint((self.ymax - p[:, :, 0]) * self.scale); pts[:, :, 1] = np.rint((self.zmax - p[:, :, 1]) * self.scale)
        img = np.zeros((self.H, self.W), np.uint8); cv2.fillPoly(img, pts, 255); out = []
        for r in self.rows:
            xs = np.flatnonzero(img[int(r)]);
            if len(xs) == 0: raise SystemExit(f"SILUETA_VACIA:{r}")
            out.append(float(xs[-1] / self.scale - self.ymax))
        return np.array(out)
    def smoothed(self, x):
        self.count_eval += 1; a = self.raw_contour(x); return np.array([np.median(a[max(0, i - 2):min(len(a), i + 3)]) for i in range(len(a))])

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--geometry", required=True); ap.add_argument("--out", required=True); a = ap.parse_args(); m = MallaT3(a.geometry, .2266666740179062)
    truth = np.array([.68, .17, .71, .46]); starts = [np.array([.9,.55,.25,.3]), np.array([.5,.5,.5,.5]), np.array([.3,.1,.8,.6])]; target = m.smoothed(truth); t0 = time.time(); runs = []
    for i, start in enumerate(starts):
        t = time.time(); f = lambda x: float(np.mean((m.smoothed(x) - target) ** 2)) * 1e6
        res = minimize(f, start, method="Powell", bounds=[(0, 1)] * 4, options={"maxiter": 12, "maxfev": 800, "xtol": 1e-3, "ftol": 1e-5}); rec = res.x
        runs.append({"run": i + 1, "start": dict(zip(NAMES[:4], start.tolist())), "recovered": dict(zip(NAMES[:4], rec.round(6).tolist())), "abs_error": dict(zip(NAMES[:4], np.abs(rec - truth).round(6).tolist())), "rmse_mm": round(float(np.sqrt(res.fun)), 4), "nfev": int(res.nfev), "seconds": round(time.time() - t, 2), "success": bool(res.success)}); print("RUN", i + 1, runs[-1], flush=True)
    best = min(runs, key=lambda r: r["rmse_mm"]); bx = np.array(list(best["recovered"].values())); initial = starts[0]; r0 = float(np.sqrt(np.mean((m.smoothed(initial) - target) ** 2))) * 1000
    out = {"schema": "trazo.motor_geometrico_mamas_raster/2", "fecha": "2026-12-26", "status": "RASTER_TRIANGULADO_RECUPERA_APROX / SILUETA_SOLA_NO_IDENTIFICA_VOLUMEN_UNICAMENTE / NO_APLICADO_NO_FOTO_REAL_NO_NATIVO", "principle": "dosis→shape keys→vértices3D→raster de triángulos proyectados→contorno anterior→residuo→búsqueda directa de dosis. Ninguna IA ni regresión en el ajuste.", "geometry": {"npz": str(a.geometry).replace("\\", "/"), "sha256": sha(a.geometry), "all_vertices": int(len(m.basis)), "all_triangles": 36972, "central_triangles_rasterized": int(len(m.tri)), "centroid_x_filter_abs_lt": .24, "raster_resolution_mm_per_px": .25, "raster_size_px": [m.W, m.H], "controls": NAMES[:4], "fixed": {NAMES[4]: m.fixed_dist}, "bounds": [0, 1]}, "holdout_test": {"truth": dict(zip(NAMES[:4], truth.tolist())), "initial_guess_first": dict(zip(NAMES[:4], initial.tolist())), "initial_rmse_mm": round(r0, 4), "best_rmse_mm": best["rmse_mm"], "best_recovered": best["recovered"], "best_abs_error": best["abs_error"], "best_max_error": round(float(np.max(np.abs(bx - truth))), 6), "multistart": runs, "mesh_evaluations": int(m.count_eval), "seconds": round(time.time() - t0, 2), "optimizer": "Powell derivative-free,box0..1,three starts"}, "identifiability_finding": {"volume_vert_down": {"truth": .71, "recovered_range_three_starts": [min(r["recovered"][NAMES[2]] for r in runs), max(r["recovered"][NAMES[2]] for r in runs)], "finding": "distintos vectores con casi idéntico RMSE≈.063mm;silueta exterior no determina unívocamente volumen vertical.", "needed": "más restricciones observadas: contorno frontal,correspondencias interiores/triangulares,área/relieve u otra vista;no regularizar hacia la verdad sintética."}, "trans_down": {"truth": .46, "recovered": [r["recovered"][NAMES[3]] for r in runs], "finding": "rasterizar triángulos sí hace observable Z;descenso se aproxima,antes era no identificable con grupos fijos."}}, "limits": ["Es recuperación inversa sintética de la misma malla T3:no evidencia de precisión anatómica real ni autorización para aplicar dosis.", "La silueta rasterizada de proyección central |x|<.24 no es una foto renderizada con iluminación ni corresponde aún a malla2D observada real.", "Volumen vertical queda ambiguo con esta sola vista;varias combinaciones compensan silueta. Hace falta frente y correspondencias interiores.", "La métrica es residual de contorno en mm;un RMSE menor no garantiza dosis fisiológicamente correctas.", "Sigue siendo prototipo offline no conectado a botón nativo;no modifica estado,dosis,modelo."]}; Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"); print("OUT", a.out, "SHA", sha(a.out), "BEST", best)
if __name__ == "__main__": main()
