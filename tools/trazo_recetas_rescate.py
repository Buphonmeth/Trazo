#!/usr/bin/env python3
"""CLI de la biblioteca rescatada de senos: listar, ver y validar recetas reutilizables."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent; DIR=ROOT/"assets/recipes/salvado_senos_v01"
def load(n): return json.loads((DIR/n).read_text(encoding="utf-8"))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd",required=True); sub.add_parser("list"); s=sub.add_parser("show"); s.add_argument("id"); sub.add_parser("validate"); a=ap.parse_args(); f=load("BREAST_FORM_RECIPES_V01.json"); p=load("AREOLA_APPEARANCE_RECIPES_V01.json"); m=load("RESCATE_MANIFEST.json")
    if a.cmd=="list":
        print("FORMS",len(f["entries"]),"preferred",f["preferred_entry"])
        for x in f["entries"]: print(" ",x["id"],"preferred" if x.get("preferred") else "",x["values"])
        print("AREOLA",len(p["entries"]))
        for x in p["entries"]: print(" ",x["id"])
        return 0
    if a.cmd=="show":
        for x in f["entries"]+p["entries"]:
            if x["id"]==a.id: print(json.dumps(x,ensure_ascii=False,indent=2)); return 0
        raise SystemExit("id no encontrado")
    checks={"7 formas":len(f["entries"])==7,"preferred coincide":f["preferred_entry"]=="breast_form_04_sentada_frontal_brazos_abajo" and sum(1 for x in f["entries"] if x.get("preferred"))==1,"targets no validados":all(x["status"]=="TARGET_2D_PROXY_NO_VALIDADO" and x["applies_to_geometry"] is False for x in f["entries"]),"14 apariencias":len(p["entries"])==14 and all(x["status"]=="USABLE_APPEARANCE_VARIANT_NOT_APPLIED" for x in p["entries"]),"tiles existen y sha":all((ROOT/x["values"]["rgba_tile_path"]).exists() and sha(ROOT/x["values"]["rgba_tile_path"])==x["values"]["rgba_tile_sha256"] for x in p["entries"]),"sin geometria candidata":m["summary"]["geometry_candidates_rescued"]==0,"R6 no validado":m["r6_validated"] is False and m["measurement_fit"] is False}
    out={"schema":"trazo.recipe_library.rescue_validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(bool(x) for x in checks.values()),"checks_total":len(checks),"checks":checks,"forms":len(f["entries"]),"areola_variants":len(p["entries"]),"preferred":f["preferred_entry"],"manifest_sha256":sha(DIR/"RESCATE_MANIFEST.json")}
    (DIR/"VALIDACION_BIBLIOTECA_RESCATE.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8"); print(json.dumps(out,ensure_ascii=True)); return 0 if out["result"]=="PASA" else 1
if __name__=="__main__": raise SystemExit(main())
