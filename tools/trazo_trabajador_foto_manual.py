#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mide una foto con el esqueleto manual de 15 puntos de la app y aplica al T3.

Sin Sapiens2 ni RTMW: no usa modelos de IA. La silueta se obtiene con GrabCut
(algoritmo clásico de grafos, OpenCV) sembrado con el esqueleto que el usuario
coloca en la pantalla de foto; los anchos se miden perpendiculares a cada hueso
y se normalizan por sqrt(área del torso). Sirve para cualquier pose (de pie,
sentado, arrodillado, girado) porque no exige verticalidad ni cuerpo completo.

El JSON de entrada lo escribe la app:
  {"schema":"trazo.foto.manual_t3/1","path":"...","width":W,"height":H,
   "joints":[[x,y],...15]}
con coordenadas normalizadas 0..1 en el orden PH_* de photo.h.
"""
from __future__ import annotations
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if hasattr(sys.stdout, "reconfigure"):
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2"
OUTDIR = V / "medidas_R1"
MEAS = OUTDIR / "MEDICION_FOTO_ACTUAL.json"
PROGRESS = OUTDIR / "ULTIMA_CAPTURA_FOTO.json"
TRANSLATOR = ROOT / "tools/trazo_medidas_a_modelo.py"
UI_STATUS = ROOT / "tools/trazo_ui_status.py"
STAGE = ROOT / "build/medicion_foto_manual"
MODEL = V / "forward_R2/forward_completo_R2/J_COMPLETO_R2.json"
SCHEMA = "trazo.medidas_foto.manual_t3/1"
KEYS = ["upper_arm:left", "upper_arm:right", "lower_arm:left", "lower_arm:right", "upper_leg:left", "upper_leg:right", "lower_leg:left", "lower_leg:right"]


def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def sha(p):
    h = hashlib.sha256()
    with Path(p).open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""): h.update(b)
    return h.hexdigest()


def atomic_json(path, obj):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp.{os.getpid()}")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"); os.replace(tmp, path)


def progress(status, phase, **kw):
    d = {"schema": "trazo.medidas_foto.progreso/1", "status": status, "phase": phase, "updated_at_utc": now()}
    d.update(kw); atomic_json(PROGRESS, d)
    try: subprocess.run([sys.executable, str(UI_STATUS)], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
    except Exception: pass


def unit(v):
    n = float(np.linalg.norm(v)); return v / n if n > 1e-9 else np.array([1.0, 0.0])


def grip_mask(bgr, joints_px, h, w, alpha=None):
    """Máscara sin IA: alfa real si la imagen la trae (render); si no, GrabCut
    clásico con cápsulas del esqueleto como probable primer plano y fondo fuera."""
    import cv2
    if alpha is not None:
        a = np.asarray(alpha)
        if a.ndim == 3: a = a[:, :, 0]
        if a.shape[:2] != (h, w): a = cv2.resize(a, (w, h), interpolation=cv2.INTER_NEAREST)
        if a.size and int(a.min()) < 250 and int(a.max()) > 10:
            m = (a > 10).astype(np.uint8)
            if m.sum() > 0.002 * h * w:
                return m
    mask = np.full((h, w), cv2.GC_BGD, np.uint8)
    # torso (hombros-caderas) dilatado para incluir pecho/cadera
    poly = np.array([joints_px[3], joints_px[4], joints_px[10], joints_px[9]], np.int32)
    shape = np.zeros((h, w), np.uint8); cv2.fillPoly(shape, [poly], 1)
    k = max(3, int(0.06 * h)); kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*k+1, 2*k+1))
    mask[cv2.dilate(shape, kernel) > 0] = cv2.GC_PR_FGD
    segs = [(0,1),(1,2),(2,3),(2,4),(3,4),(3,5),(5,7),(4,6),(6,8),(9,10),(9,11),(11,13),(10,12),(12,14),(2,3),(2,4),(2,9),(2,10)]
    r = max(6, int(0.055 * h))
    for a_i, b_i in segs:
        p0 = tuple(np.rint(joints_px[a_i]).astype(int)); p1 = tuple(np.rint(joints_px[b_i]).astype(int))
        cv2.line(mask, p0, p1, cv2.GC_PR_FGD, 2 * r)
    thick = max(2, int(0.015 * h))
    for a_i, b_i in segs:
        p0 = tuple(np.rint(joints_px[a_i]).astype(int)); p1 = tuple(np.rint(joints_px[b_i]).astype(int))
        cv2.line(mask, p0, p1, cv2.GC_FGD, thick)
    for i in range(15):
        cv2.circle(mask, tuple(np.rint(joints_px[i]).astype(int)), max(2, thick // 2), cv2.GC_FGD, -1)
    bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(bgr, mask, None, bgd, fgd, 5, cv2.GC_INIT_WITH_MASK)
        out = ((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD))
        if out.sum() < 0.002 * h * w: raise RuntimeError("mascara_vacia")
        return out.astype(np.uint8)
    except Exception:
        out = np.zeros((h, w), np.uint8)
        cv2.fillPoly(out, [poly], 1)
        for a_i, b_i in segs:
            p0 = tuple(np.rint(joints_px[a_i]).astype(int)); p1 = tuple(np.rint(joints_px[b_i]).astype(int))
            cv2.line(out, p0, p1, 1, 2 * r)
        return out


def width_perp(mask, center, direction, max_t):
    n = np.array([-direction[1], direction[0]], float); n = unit(n)
    ts = np.arange(-max_t, max_t + 0.5, 0.5)
    xs = np.rint(center[0] + ts * n[0]).astype(int); ys = np.rint(center[1] + ts * n[1]).astype(int)
    ok = (xs >= 0) & (xs < mask.shape[1]) & (ys >= 0) & (ys < mask.shape[0])
    val = np.zeros(len(ts), bool); val[ok] = mask[ys[ok], xs[ok]] > 0
    mid = len(ts) // 2
    if not val[mid]:
        # busca el punto de máscara más cercano a lo largo de la perpendicular
        idx = np.where(val)[0]
        if len(idx) == 0: return None
        j = int(idx[np.argmin(np.abs(idx - mid))]); mid = j
    l = mid
    while l > 0 and val[l-1]: l -= 1
    r = mid
    while r < len(ts)-1 and val[r+1]: r += 1
    if l == 0 or r == len(ts)-1: return None
    return float((r - l) * 0.5)


def measure(bgr, joints, alpha=None):
    h, w = bgr.shape[:2]; j = np.asarray(joints, float).copy(); j[:, 0] *= w; j[:, 1] *= h
    mask = grip_mask(bgr, j, h, w, alpha)
    def width(a, b):
        p0 = j[a]; p1 = j[b]; d = p1 - p0; L = float(np.linalg.norm(d))
        if L < 4: return None
        mid = (p0 + p1) * 0.5
        return width_perp(mask, mid, d / L, max(8.0, L * 0.9))
    out = {}
    for side, (sh, el, wr, hip, kn, an) in (("left", (3, 5, 7, 9, 11, 13)), ("right", (4, 6, 8, 10, 12, 14))):
        out[f"upper_arm:{side}"] = width(sh, el)
        out[f"lower_arm:{side}"] = width(el, wr)
        out[f"upper_leg:{side}"] = width(hip, kn)
        out[f"lower_leg:{side}"] = width(kn, an)
    # área del torso: cuadrilátero hombros-caderas dentro de la máscara
    # trapecio del torso: bases hombros y caderas expandidas para incluir
    # pecho/cadera sin incluir los brazos que quedan fuera de los hombros
    shL, shR, hpL, hpR = j[3], j[4], j[9], j[10]
    shv = (shR - shL) * 0.35; hpv = (hpR - hpL) * 0.35
    poly = np.rint(np.array([shL - shv, shR + shv, hpR + hpv, hpL - hpv], float)).astype(np.int32)
    tm = np.zeros((h, w), np.uint8)
    import cv2
    cv2.fillPoly(tm, [poly], 1)
    area = float(((mask > 0) & (tm > 0)).sum()); scale = float(np.sqrt(max(1.0, area)))
    # busto: a 36% del eje hombros->caderas, perpendicular al eje
    sm = (j[3] + j[4]) * 0.5; hm = (j[9] + j[10]) * 0.5; axis = hm - sm; L = float(np.linalg.norm(axis))
    if L > 4:
        bust = width_perp(mask, sm + axis * 0.36, axis / L, max(8.0, L * 0.7))
    else:
        bust = None
    out["bust_width"] = bust
    norm = {k: (float(v) / scale if v is not None else None) for k, v in out.items()}
    return {"widths_px": out, "widths_by_key": norm, "torso_area_px": area, "sqrt_torso_area_px": scale, "mask_pixels": int((mask > 0).sum())}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", required=True)
    ap.add_argument("--solo-medir", action="store_true", help="mide y guarda sin traducir ni aplicar")
    a = ap.parse_args()
    t0 = time.time(); started = now()
    jp = Path(a.json)
    data = json.loads(jp.read_text(encoding="utf-8"))
    photo = Path(data["path"])
    if not photo.is_file(): print("FOTO_MANUAL_NO_ENCONTRADA", photo); return 2
    joints = data.get("joints") or []
    if len(joints) != 15: print("ESQUELETO_INCOMPLETO", len(joints)); return 3
    info = {"schema": SCHEMA, "started_at_utc": started, "input": {"name": photo.name, "path": str(photo), "sha256": sha(photo), "joints": joints, "modo": "manual_15_puntos_sin_ia"}}
    progress("MIDIENDO_FOTO", "midiendo_manual", **info)
    try:
        from PIL import Image
        import cv2
        _src = Image.open(photo); W, H = _src.size
        _rgba = _src.convert("RGBA"); alpha = np.array(_rgba)[:, :, 3]
        img = _rgba.convert("RGB"); maxd = 900
        if max(W, H) > maxd:
            _sc = maxd / float(max(W, H)); img = img.resize((max(1, int(W*_sc)), max(1, int(H*_sc))))
            alpha = cv2.resize(alpha, img.size, interpolation=cv2.INTER_NEAREST)
        bgr = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        res = measure(bgr, joints, alpha)
        widths = res["widths_by_key"]
        # si falta un miembro, espejo contralateral o baseline del modelo (marcado)
        base = json.loads(MODEL.read_text(encoding="utf-8")) if MODEL.exists() else {}
        baseline = {k: float(o.get("baseline_observado", 0.0)) for k, o in (base.get("salidas") or {}).items()}
        pairs = [("upper_arm:left", "upper_arm:right"), ("lower_arm:left", "lower_arm:right"), ("upper_leg:left", "upper_leg:right"), ("lower_leg:left", "lower_leg:right")]
        state = {}; rel = {}; direct = {}; reasons = {}
        for k, v in widths.items():
            ok = v is not None and np.isfinite(v) and float(v) > 0
            direct[k] = bool(ok); state[k] = "observado_directo" if ok else "no_utilizable"; rel[k] = 1.0 if ok else 0.0; reasons[k] = "ok_manual" if ok else "sin_ancho_en_la_perpendicular"
        for lk, rk in pairs:
            if not direct.get(lk) and direct.get(rk):
                widths[lk] = widths[rk]; state[lk] = "inferido_por_simetria_contralateral"; rel[lk] = 0.35; direct[lk] = True; reasons[lk] = "espejo_contralateral_manual"
            elif not direct.get(rk) and direct.get(lk):
                widths[rk] = widths[lk]; state[rk] = "inferido_por_simetria_contralateral"; rel[rk] = 0.35; direct[rk] = True; reasons[rk] = "espejo_contralateral_manual"
            elif not direct.get(lk) and not direct.get(rk):
                bv = baseline.get(lk) or baseline.get(rk)
                if bv:
                    widths[lk] = widths[rk] = float(bv); state[lk] = state[rk] = "inferido_estandar_proporcional"; rel[lk] = rel[rk] = 0.15; direct[lk] = direct[rk] = True; reasons[lk] = reasons[rk] = "baseline_modelo_sin_medida_manual"
        if not direct.get("bust_width"):
            bv = baseline.get("bust_width") or 0.65
            widths["bust_width"] = float(bv); state["bust_width"] = "inferido_estandar_proporcional"; rel["bust_width"] = 0.15; direct["bust_width"] = True; reasons["bust_width"] = "baseline_modelo_sin_medida_manual"
        valid = {k: True for k in direct}; valid_by = {k: bool(direct.get(k)) for k in widths}
        perfil = {"schema": "trazo.foto.perfil_2d_completo/1", "valid": {k: False for k in ("shoulder_n", "waist_n", "hip_n", "glute_n", "torso_len_n", "head_w_n", "head_h_n")},
                  "dims": {}, "reasons": {"manual": "medicion_manual_por_esqueleto: no se usan dimensiones de tronco normalizadas por altura en pose arbitraria; se miden anchos por hueso y busto"}, "gates": {"manual": True, "standing": None, "pose_frontal": None}}
        aptitud = {"schema": "trazo.foto.aptitud_pose_proporciones/1", "apta": True, "de_pie": None, "frontal": None, "cuerpo_completo": None,
                   "reasons": ["medicion_manual_esqueleto_15_puntos"], "resumen_ui": "Medición manual por esqueleto: pose arbitraria aceptada (sin exigir de pie ni frontal)."}
        # Cotejo de la retícula 2D de la foto con los triángulos reales T3 (sin IA).
        cotejo_info = {}
        try:
            sys.path.insert(0, str(ROOT / "tools"))
            import trazo_cotejo_reticula as C_RET
            cdir = V / "cotejo_reticula_R1" / "ultima_foto"
            cdoc = C_RET.run(str(photo), str(jp), cdir, t3_angle=0, label="foto manual app (sin IA)", mask_method="auto")
            cotejo_info = {"json": str((cdir / "COTEJO_RETICULA.json").relative_to(ROOT)).replace("\\", "/"),
                           "overlay": str((cdir / "cotejo_reticula_overlay.png").relative_to(ROOT)).replace("\\", "/"),
                           "sha256": sha(cdir / "COTEJO_RETICULA.json"),
                           "silhouette_iou": cdoc.get("silhouette_iou_vs_t3_triangles"),
                           "boundary_median_px": (cdoc.get("boundary") or {}).get("median_px"),
                           "per_region": cdoc.get("per_region")}
        except Exception as ex_c:
            cotejo_info = {"error": str(ex_c)[:300]}
        info["cotejo_reticula"] = cotejo_info
        meas = {"schema": "trazo.medidas_foto.manual_t3/1", "generated_at_utc": now(), "status": "FOTO_MEDIDA_MANUAL", "source": {"original_name": photo.name, "original_sha256": info["input"]["sha256"], "modo": "manual_15_puntos_sin_ia"},
                "normalized_image": {"width": W, "height": H}, "joints_normalizados": joints, "widths_by_key": {k: (round(float(v), 6) if v is not None else None) for k, v in widths.items()},
                "valid_by_key": valid_by, "reasons_by_key": reasons, "measurement_state_by_key": state, "measurement_reliability_by_key": rel,
                "measurements_px": res["widths_px"], "torso_area_px": res["torso_area_px"], "sqrt_torso_area_px": res["sqrt_torso_area_px"], "mask_pixels": res["mask_pixels"],
                "perfil_2d_completo": perfil, "aptitud_pose_para_proporciones": aptitud,
                "calidad": {"estado": "MANUAL_ESQUELETO", "resumen_ui": "Medición manual por esqueleto de 15 puntos; silueta GrabCut; pose arbitraria"},
                "cotejo_reticula": cotejo_info,
                "instruments": {"landmarks": "esqueleto manual de 15 puntos de la app (sin IA)", "silhouette": "GrabCut clásico de OpenCV sembrado con el esqueleto (sin modelos de IA)", "width": "ancho perpendicular a cada hueso / sqrt(área torso)", "bust": "ancho perpendicular al eje torso a 36% hombros->caderas / sqrt(área torso)"},
                "limits": ["Medición manual sin IA: depende de que el usuario coloque los 15 puntos; aproximada frente a BODY2.", "GrabCut es segmentación clásica, no IA; fondos complejos pueden requerir ajustar puntos.", "Anchos 2D normalizados; no es verdad 3D ni valida R1-R6/R7; T3 NO APROBADO."]}
        OUTDIR.mkdir(parents=True, exist_ok=True); (OUTDIR / "historial").mkdir(exist_ok=True)
        atomic_json(MEAS, meas)
        info["medidas"] = {"path": str(MEAS.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(MEAS), "widths": meas["widths_by_key"], "perfil_dims": "solo anchos por hueso y busto"}
        info["finished_at_utc"] = now(); info["elapsed_s"] = round(time.time() - t0, 2)
        if a.solo_medir:
            progress("PROPUESTA_LISTA", "medido_manual", **info)
            print("FOTO_MANUAL_MEDIDA_OK", json.dumps({"widths": meas["widths_by_key"], "torso_area_px": res["torso_area_px"], "ms": info["elapsed_s"] * 1000}, ensure_ascii=False), flush=True)
            return 0
        progress("APLICANDO_PROPUESTA", "traduciendo_y_aplicando", **info)
        log = STAGE / "aplicar_manual.log"; STAGE.mkdir(parents=True, exist_ok=True)
        with log.open("w", encoding="utf-8") as fh:
            r = subprocess.run([sys.executable, str(TRANSLATOR), "traducir", "--medidas", str(MEAS), "--forzar", "--aplicar"], cwd=str(ROOT), stdout=fh, stderr=subprocess.STDOUT)
        info["aplicacion"] = {"returncode": int(r.returncode), "log": str(log.relative_to(ROOT)).replace("\\", "/")}
        info["finished_at_utc"] = now(); info["elapsed_s"] = round(time.time() - t0, 2)
        if r.returncode != 0:
            progress("ERROR_MEDICION_FOTO", "error_aplicar", **info)
            print("FOTO_MANUAL_APLICAR_ERROR", json.dumps({"rc": int(r.returncode), "log": info["aplicacion"]["log"]}, ensure_ascii=True), flush=True)
            return 4
        progress("APLICADA", "completo", **info)
        print("FOTO_MANUAL_APLICADA_OK", json.dumps({"elapsed_s": info["elapsed_s"], "status": "APLICADA"}, ensure_ascii=True), flush=True)
        return 0
    except Exception as ex:
        info.update({"finished_at_utc": now(), "elapsed_s": round(time.time() - t0, 2), "error": str(ex)[:800]})
        try: progress("ERROR_MEDICION_FOTO", "error", **info)
        except Exception: pass
        print("FOTO_MANUAL_ERROR", json.dumps({"error": str(ex)[:500]}, ensure_ascii=True), flush=True)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
