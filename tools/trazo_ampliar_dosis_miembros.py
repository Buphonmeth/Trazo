#!/usr/bin/env python3
"""Dosis simétricas en controles locales de músculo de brazos y pantorrillas.

Amplía el conjunto de puntos donde actúa la propuesta. Cada lado recibe exactamente
la misma dosis. No modifica el forward R2; es una capa exploratoria de magnitud
registrada en el estado y aplicada por el mismo despachador/render/jiggle.
"""
from __future__ import annotations
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2"
STATE = V / "editor_tamano/EDITOR_TAMANO_STATE.json"
OUT = V / "medidas_R1"
DISPATCH = ROOT / "tools/trazo_laboratorio_acciones.py"
GROUPS = {"upperarm_muscle": ("l-upperarm-muscle-incr", "r-upperarm-muscle-incr"), "lowerleg_muscle": ("l-lowerleg-muscle-incr", "r-lowerleg-muscle-incr"), "thigh_scale_depth": ("l-upperleg-scale-depth-incr", "r-upperleg-scale-depth-incr")}
SCHEMA = "trazo.ampliacion_dosis_miembros/1"


def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def atomic(p, obj):
    p = Path(p); tmp = p.with_name(p.name + f".tmp.{os.getpid()}"); tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"); os.replace(tmp, p)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--delta", type=float, default=.25); ap.add_argument("--upperarm-delta", type=float, default=None); ap.add_argument("--lowerleg-delta", type=float, default=None); ap.add_argument("--thigh-delta", type=float, default=0.0); ap.add_argument("--log", default=str(OUT / "ultimo_ampliar.log")); ap.add_argument("--sin-aplicar", action="store_true"); a = ap.parse_args()
    a.upperarm_delta = a.upperarm_delta if a.upperarm_delta is not None else a.delta; a.lowerleg_delta = a.lowerleg_delta if a.lowerleg_delta is not None else a.delta
    if any(not (0.0 <= d <= .55) for d in (a.upperarm_delta, a.lowerleg_delta, a.thigh_delta)): print("DOSIS_FUERA_DE_RANGO_EXPLORATORIO 0...55"); return 2
    state = json.loads(STATE.read_text(encoding="utf-8")); before = sha(STATE); m = state["morphs"]; changes = {}; checks = {}
    for group, (lk, rk) in GROUPS.items():
        if lk not in m or rk not in m: print("FALTA_CONTROL_NATIVO", group); return 3
        if abs(float(m[lk]) - float(m[rk])) > 1e-12: print("RECHAZADO_ESTADO_PREVIO_ASIMETRICO", group); return 4
        group_delta = {"upperarm_muscle": a.upperarm_delta, "lowerleg_muscle": a.lowerleg_delta, "thigh_scale_depth": a.thigh_delta}[group]
        old = float(m[lk]); new = min(1.0, old + group_delta); changes[lk] = [old, new]; changes[rk] = [old, new]; checks[group] = {"antes": old, "despues": new, "delta_efectivo": new - old, "par_igual": True}
    OUT.mkdir(parents=True, exist_ok=True); (OUT / "historial").mkdir(exist_ok=True); stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"); backup = OUT / "historial" / f"EDITOR_TAMANO_STATE_ANTES_AMPLIACION_{stamp}.json"; shutil.copyfile(STATE, backup); assert sha(backup) == before
    record = {"schema": SCHEMA, "started_at_utc": now(), "status": "APLICANDO_AMPLIACION_MIEMBROS", "estado_previo_sha256": before, "respaldo": str(backup.relative_to(ROOT)).replace("\\", "/"), "delta_solicitado": a.delta, "grupos": checks, "cambios": changes, "politica": "pares_l_r_iguales_solo_controles_locales_nativos"}
    lr = OUT / "ULTIMA_AMPLIACION_MIEMBROS.json"; atomic(lr, record)
    if a.sin_aplicar: print("AMPLIACION_SOLO_BORRADOR", before); return 0
    for k, (old, new) in changes.items(): m[k] = new
    state["mode"] = "personalizado_medidas_y_amplitud_local"; state["saved_at_utc"] = now(); state["ampliacion_miembros"] = {"schema": SCHEMA, "record": str(lr.relative_to(ROOT)).replace("\\", "/"), "dosis": {k: new for k, (old, new) in changes.items()}, "simetria": "L/R identicos; controles globales forward14 permanecen"}
    atomic(STATE, state); after = sha(STATE); record["estado_nuevo_borrador_sha256"] = after; atomic(lr, record)
    t = time.time(); log = Path(a.log).resolve(); log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("w", encoding="utf-8") as fh:
        rr = subprocess.run([sys.executable, str(DISPATCH), "aplicar"], cwd=str(ROOT), stdout=fh, stderr=subprocess.STDOUT); rc = rr.returncode
    record.update({"apply_returncode": rc, "apply_elapsed_s": round(time.time() - t, 2), "log": str(log.relative_to(ROOT)).replace("\\", "/")})
    appp = V / "editor_aplicar_R1/EDITOR_APPLY_STATE.json"
    if rc == 0 and appp.exists():
        app = json.loads(appp.read_text(encoding="utf-8")); applied = app.get("state", {}).get("sha256") == after and sha(STATE) == after
        record.update({"apply_generated_at_utc": app.get("generated_at_utc"), "apply_status": app.get("status"), "estado_coincide_con_manifiesto": bool(applied), "render_changed": bool((app.get("renders") or {}).get("changed")), "glb_import_ok": bool(((app.get("candidate") or {}).get("glb_import") or {}).get("ok")), "render_sha256": (app.get("renders") or {}).get("after", {}).get("sha256"), "blend_sha256": (app.get("candidate") or {}).get("blend", {}).get("sha256"), "glb_sha256": (app.get("candidate") or {}).get("glb", {}).get("sha256"), "final_status": "AMPLIACION_MIEMBROS_APLICADA_Y_RENDERIZADA_NO_APROBADA" if applied and app.get("renders", {}).get("changed") else "ERROR_AMPLIACION_NO_VERIFICADA"})
    else: record.update({"final_status": "ERROR_AL_APLICAR_AMPLIACION"})
    record["finished_at_utc"] = now(); record["status"] = record.get("final_status"); atomic(lr, record)
    try: subprocess.run([sys.executable, str(ROOT / "tools/trazo_ui_status.py")], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
    except Exception: pass
    print("AMPLIACION_MIEMBROS_OK" if record["status"].startswith("AMPLIACION") else "AMPLIACION_MIEMBROS_FALLIDA", json.dumps({"status": record["status"], "rc": rc, "elapsed_s": record["apply_elapsed_s"], "previo": before, "nuevo": after, "cambios": changes, "render": record.get("render_sha256")}, ensure_ascii=True)); return 0 if record["status"].startswith("AMPLIACION") else 6


if __name__ == "__main__": raise SystemExit(main())
