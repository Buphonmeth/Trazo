#!/usr/bin/env python3
"""Trabajador de un trial para lanzar la cadena prioridad 1 con el launcher existente."""
import argparse,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
ap=argparse.ArgumentParser(); ap.add_argument("--run",required=True); ap.add_argument("--seed",type=int,default=1); ap.add_argument("--metrics",required=True); a=ap.parse_args()
r=subprocess.run([sys.executable,str(ROOT/"tools/trazo_laboratorio_acciones.py"),"analizar_referencia"],cwd=str(ROOT))
state_path=ROOT/"docs/references/motor_proporciones/t3_rgb_v2/laboratorio_R1/LAB_ESTADO.json"
state=json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
Path(a.metrics).write_text(json.dumps({"status_ok":1 if r.returncode==0 else 0,"returncode":r.returncode,"lab_status":state.get("status"),"lab_action":state.get("last_action"),"notified":bool(state.get("notified"))},ensure_ascii=False,indent=2),encoding="utf-8")
raise SystemExit(r.returncode)
