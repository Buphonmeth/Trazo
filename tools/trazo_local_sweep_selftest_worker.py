#!/usr/bin/env python3
"""Trabajador sintético de autoprueba del lanzador de barridos. No mide anatomía."""
import argparse,hashlib,json,os
from pathlib import Path
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--x",type=float,required=True); ap.add_argument("--y",type=float,required=True); ap.add_argument("--seed",type=int,required=True); ap.add_argument("--metrics",required=True); a=ap.parse_args()
    if a.x==0: raise RuntimeError("fallo sintético deliberado para probar registro de trial fallido")
    h=int(hashlib.sha256(f"{a.seed}:{a.x}:{a.y}".encode()).hexdigest()[:8],16); nv=(h%100000)/100000.0; nt=(int.from_bytes(hashlib.sha256(f"test:{a.seed}:{a.x}:{a.y}".encode()).digest()[:4],"little")%100000)/100000.0
    base=(a.x-2.0)**2+(a.y-2.0)**2; metrics={"val_score":base+0.001*nv,"val_rmse_synthetic":nv,"x":a.x,"y":a.y,"seed":a.seed,"note":"métrica cuadrática sintética; no anatómica"}
    if os.environ.get("TRAZO_SWEEP_FINAL_EVAL")=="1": metrics.update({"test_score":base+0.001*nt,"test_rmse_synthetic":nt})
    p=Path(a.metrics); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding="utf-8"); print("SELFTEST_WORKER",json.dumps(metrics,ensure_ascii=False)); return 0
if __name__=="__main__": raise SystemExit(main())
