"""Mide proxies geométricos R4/R5 del campo medial suave al valor1 (solo lectura)."""
import hashlib
import json
from pathlib import Path
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "build/relleno_medial_suave_v02/t3_pose_v02_relleno_medial_suave_v02.blend"
SRC_SHA = "3e09312b0ad9b517fa56c54c622160e2b1c8ddb3e67b511f8f6653f17f64b714"
KEY = "trazo_muslo_medial_volumen_suave_v2"
OUT = ROOT / "build/relleno_medial_suave_v02/GEOMETRIA_VALOR_UNO.json"
ORIG = ROOT / "build/campana_forma_tren_inferior/CAMPANA_FORMA_GEOMETRIA.json"


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


src = Path(bpy.data.filepath).resolve()
if src.resolve() != SRC.resolve() or sha(src) != SRC_SHA:
    raise SystemExit("TEMPLATE_SHA_INESPERADO")
obj = bpy.data.objects["Mujer_Base_MPFB"]; arm = obj.modifiers["Armature"].object; kb = obj.data.shape_keys.key_blocks
if len(kb) != 91 or KEY not in kb:
    raise SystemExit("CLAVE_MEDIAL_AUSENTE")
masks = [m for m in obj.modifiers if m.type == "MASK"]
st = {m.name: bool(m.show_viewport) for m in masks}
obj.data.update()
def coords(val):
    kb[KEY].value = val
    for m in masks: m.show_viewport = False
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    eo = obj.evaluated_get(dg); me = eo.to_mesh()
    a = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", a); eo.to_mesh_clear()
    for m in masks: m.show_viewport = st[m.name]
    bpy.context.view_layer.update()
    return a.reshape(-1, 3).astype(float)
c0 = coords(0.0); c1 = coords(1.0)
dmm = np.linalg.norm(c1 - c0, axis=1) * 1000.0
rest = np.array([list(v.co) for v in obj.data.vertices], float)
x, y, z = rest.T
zones = {
    "cintura_R4": (z > 0.94) & (z < 1.00) & (np.abs(x) < 0.24),
    "cadera_R5": (z > 0.76) & (z < 0.86) & (np.abs(x) < 0.25),
    "gluteo_post": (z > 0.65) & (z < 0.95) & (y > 0.02) & (np.abs(x) < 0.24),
    "muslo_L": (z > 0.48) & (z < 0.73) & (x > 0.015) & (x < 0.30),
    "muslo_R": (z > 0.48) & (z < 0.73) & (x < -0.015) & (x > -0.30),
    "pantorrilla_L": (z > 0.15) & (z < 0.38) & (x > 0.015) & (x < 0.30),
    "pantorrilla_R": (z > 0.15) & (z < 0.38) & (x < -0.015) & (x > -0.30),
}
gm = {}
for n, idx in zones.items():
    p = c1[idx]
    gm[n] = {"n": int(idx.sum()), "ancho_x_mm": float((p[:, 0].max()-p[:, 0].min())*1000),
             "profundidad_y_mm": float((p[:, 1].max()-p[:, 1].min())*1000),
             "mean_x_m": float(p[:, 0].mean()), "mean_y_m": float(p[:, 1].mean()),
             "desplazamiento_rms_mm": float(np.sqrt(np.mean(np.sum((p-c0[idx])**2, axis=1)))*1000),
             "desplazamiento_max_mm": float(np.linalg.norm(p-c0[idx], axis=1).max()*1000)}
old = json.loads(ORIG.read_text(encoding="utf-8")); g0 = next(c["geometria"] for c in old["candidatos"] if c["id"] == "base")
after = coords(0.0)  # no se guarda
out = {"schema": "trazo.t3.verificar_relleno_medial_suave/1",
       "template_sha256": SRC_SHA, "template_unchanged": sha(src) == SRC_SHA, "valor_evaluado": 1.0,
       "vertices": len(c1), "movidos_gt_0p001mm": int((dmm > 0.001).sum()), "movidos_gt_1mm": int((dmm > 1).sum()),
       "max_mm": round(float(dmm.max()), 4), "rms_mm": round(float(np.sqrt(np.mean(dmm**2))), 4),
       "geometria_absoluta": gm,
       "acumulados_vs_pose_original": {
           "waist_width_delta_mm": gm["cintura_R4"]["ancho_x_mm"] - g0["cintura_R4"]["ancho_x_mm"],
           "waist_depth_delta_mm": gm["cintura_R4"]["profundidad_y_mm"] - g0["cintura_R4"]["profundidad_y_mm"],
           "hip_width_delta_mm": gm["cadera_R5"]["ancho_x_mm"] - g0["cadera_R5"]["ancho_x_mm"],
           "glute_mean_y_growth_mm": (gm["gluteo_post"]["mean_y_m"] - g0["gluteo_post"]["mean_y_m"])*1000,
           "thigh_max_growth_mm": max(gm["muslo_L"]["ancho_x_mm"]-g0["muslo_L"]["ancho_x_mm"], gm["muslo_L"]["profundidad_y_mm"]-g0["muslo_L"]["profundidad_y_mm"]),
           "calf_max_growth_mm": max(gm["pantorrilla_L"]["ancho_x_mm"]-g0["pantorrilla_L"]["ancho_x_mm"], gm["pantorrilla_L"]["profundidad_y_mm"]-g0["pantorrilla_L"]["profundidad_y_mm"])},
       "limites": ["Value1 key applied in memory only; template disk unchanged. Proxy measurements, not anatomy."]}
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print("VERIFICAR_MEDIAL_SUAVE_OK", sha(OUT), "maxmm", out["max_mm"], "rms", out["rms_mm"], "delta", out["acumulados_vs_pose_original"], flush=True)
