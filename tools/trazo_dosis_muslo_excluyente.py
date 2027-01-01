#!/usr/bin/env python3
"""Sustituye la dosis nativa de profundidad de muslo por la clave bilateral con exclusión lateral."""
from __future__ import annotations
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2"; STATE = V / "editor_tamano/EDITOR_TAMANO_STATE.json"; OUT = V / "medidas_R1"; DISPATCH = ROOT / "tools/trazo_laboratorio_acciones.py"; KEY = "trazo_thigh_depth_sin_cadera_lateral_v1"; SHAPE = "trazo_muslo_forma_huso_v1"; LK = "l-upperleg-scale-depth-incr"; RK = "r-upperleg-scale-depth-incr"; PREV = ROOT / "build/backup_pre_muslos_independientes_20261225/docs/references/motor_proporciones/t3_rgb_v2/editor_tamano/EDITOR_TAMANO_STATE.json"
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def atomic(p, o):
 p = Path(p); tmp = p.with_name(p.name + f".tmp.{os.getpid()}"); tmp.write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"); os.replace(tmp, p)
def main():
 ap = argparse.ArgumentParser(); ap.add_argument("--value", type=float, default=1.0); ap.add_argument("--forma", type=float, default=1.0); ap.add_argument("--sin-aplicar", action="store_true"); a = ap.parse_args()
 if not (0.0 <= a.value <= 1.0) or not (-1.0 <= a.forma <= 1.0): print("DOSIS_CUSTOM_FUERA_DE_RANGO"); return 2
 state = json.loads(STATE.read_text(encoding="utf-8")); m = state["morphs"]; prev = json.loads(PREV.read_text(encoding="utf-8"))["morphs"]; old_native = float(prev[LK]); assert abs(float(prev[LK]) - float(prev[RK])) < 1e-12; oldl, oldr = float(m[LK]), float(m[RK]); before = sha(STATE)
 if abs(oldl - oldr) > 1e-12: print("ESTADO_PREVIO_NO_BILATERAL"); return 3
 OUT.mkdir(parents=True, exist_ok=True); (OUT / "historial").mkdir(exist_ok=True); stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"); backup = OUT / "historial" / f"EDITOR_TAMANO_STATE_ANTES_MUSLO_EXCLUYENTE_{stamp}.json"; shutil.copyfile(STATE, backup); assert sha(backup) == before
 rec = {"schema": "trazo.dosis_muslo_excluyente/1", "started_at_utc": now(), "status": "APLICANDO_MUSLO_EXCLUYENTE", "estado_previo_sha256": before, "respaldo": str(backup.relative_to(ROOT)).replace("\\", "/"), "key": KEY, "morph_nuevo": a.value, "reemplaza_dosis_nativa": {LK: [oldl, old_native], RK: [oldr, old_native]}, "politica": "dosis custom bilateral con cero exacto en caja lateral de cadera"}
 m[LK] = old_native; m[RK] = old_native; m[KEY] = a.value; m[SHAPE] = a.forma; state["mode"] = "personalizado_medidas_y_muslo_excluyente_y_forma"; state["saved_at_utc"] = now(); state["dosis_muslo_excluyente"] = {"schema": rec["schema"], "key": KEY, "valor": a.value, "forma_key": SHAPE, "forma_valor": a.forma, "forma_regla": "profile(z)=-sin(2*pi*t) a lo largo del muslo; parte alta expande, parte baja contrae; no escala uniforme", "proteccion": {"z_m": [0.735, 0.940], "abs_x_m": [0.140, 0.235], "fade_m": 0.025}, "nota": "reemplaza la dosis nativa de profundidad de muslo; claves generadas en copia candidata por editor, no en T3 fuente"}; rec["forma_key"] = SHAPE; rec["forma_valor"] = a.forma
 atomic(STATE, state); after = sha(STATE); rec["estado_nuevo_borrador_sha256"] = after; rp = OUT / "ULTIMA_DOSIS_MUSLO_EXCLUYENTE.json"; atomic(rp, rec)
 if a.sin_aplicar: print("BORRADOR_EXCLUYENTE", after); return 0
 log = ROOT / "build/aplicar_muslo_excluyente.log"; t = time.time()
 with log.open("w", encoding="utf-8") as fh: rr = subprocess.run([sys.executable, str(DISPATCH), "aplicar"], cwd=str(ROOT), stdout=fh, stderr=subprocess.STDOUT); rc = rr.returncode
 rec.update({"apply_returncode": rc, "apply_elapsed_s": round(time.time() - t, 2), "log": str(log.relative_to(ROOT)).replace("\\", "/")}); appp = V / "editor_aplicar_R1/EDITOR_APPLY_STATE.json"
 if rc == 0 and appp.exists():
  app = json.loads(appp.read_text(encoding="utf-8")); applied = app.get("state", {}).get("sha256") == after and sha(STATE) == after; meta = (app.get("custom_morphs", {}).get("keys") or {}).get(KEY); shape_meta = (app.get("custom_morphs", {}).get("keys") or {}).get(SHAPE); rec.update({"apply_generated_at_utc": app.get("generated_at_utc"), "estado_coincide_con_manifiesto": bool(applied), "render_changed": bool((app.get("renders") or {}).get("changed")), "glb_import_ok": bool(((app.get("candidate") or {}).get("glb_import") or {}).get("ok")), "render_sha256": (app.get("renders") or {}).get("after", {}).get("sha256"), "blend_sha256": (app.get("candidate") or {}).get("blend", {}).get("sha256"), "glb_sha256": (app.get("candidate") or {}).get("glb", {}).get("sha256"), "custom_key_meta": meta, "shape_key_meta": shape_meta, "final_status": "MUSLO_EXCLUYENTE_APLICADO_Y_RENDERIZADO_EXPLORATORIO" if applied and meta and (a.forma == 0 or shape_meta) else "ERROR_MUSLO_EXCLUYENTE_NO_VERIFICADO"})
 else: rec.update({"final_status": "ERROR_AL_APLICAR_MUSLO_EXCLUYENTE"})
 rec["finished_at_utc"] = now(); rec["status"] = rec.get("final_status"); atomic(rp, rec)
 try: subprocess.run([sys.executable, str(ROOT / "tools/trazo_ui_status.py")], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
 except Exception: pass
 print("MUSLO_EXCLUYENTE_OK" if rec["status"].startswith("MUSLO_EXCLUYENTE_APLICADO") else "MUSLO_EXCLUYENTE_FALLIDO", json.dumps({"status": rec["status"], "rc": rc, "elapsed_s": rec["apply_elapsed_s"], "previo": before, "nuevo": after, "meta": rec.get("custom_key_meta"), "shape_meta": rec.get("shape_key_meta"), "render": rec.get("render_sha256")}, ensure_ascii=True)); return 0 if rec["status"].startswith("MUSLO_EXCLUYENTE_APLICADO") else 6
if __name__ == "__main__": raise SystemExit(main())
