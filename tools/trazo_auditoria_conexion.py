#!/usr/bin/env python3
"""Auditoría reproducible de conexión real de las herramientas existentes con la app nativa."""
import hashlib,json,re
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parent.parent; OUT=ROOT/"docs/AUDITORIA_CONEXION_HERRAMIENTAS.json"; MD=ROOT/"docs/AUDITORIA_CONEXION_HERRAMIENTAS.md"
DIRECT={"comfy_bridge.py":"Menú 2D/IA · plat_start_tool","makehuman_bridge.py":"Menú 3D · plat_start_tool","onnx_engine.py":"Menú 2D/IA · plat_start_tool","app_selfcheck_bridge.py":"Módulos Prueba 3D · botón autoverificación","app_volume_bridge.py":"Módulos Prueba 3D · botón volúmenes","blender_mpfb_morph.py":"platform_win32 · puente MPFB","refs_privadas.py":"platform_win32 · referencias privadas","trazo_app_worker.py":"SC_CHAR3D · worker de acciones","trazo_constrained_deform.py":"Módulos · botón Solver restringido (Python)","trazo_intake.py":"platform_win32 · referencias locales","trazo_laboratorio_acciones.py":"Módulos Laboratorio/Tamaño · despachador de acciones","trazo_perchance.py":"Módulos Perchance · mod_tool","trazo_reference_db.py":"platform_win32 · botón base referencias","trazo_rgb_informe_local.py":"Módulos T3-RGB · Regenerar informe local","trazo_ui_status.py":"Módulos · mod_refresh"}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    tools=sorted(p for p in (ROOT/"tools").glob("*.py") if p.name!="trazo_auditoria_conexion.py"); names={p.name for p in tools}; refmap={}
    for p in tools:
        t=p.read_text(encoding="utf-8",errors="ignore"); refmap[p.name]=sorted(o.name for o in tools if o.name!=p.name and o.name in t)
    reach=set(DIRECT); stack=list(reach)
    while stack:
        for q in refmap[stack.pop()]:
            if q not in reach: reach.add(q); stack.append(q)
    rows=[]
    for p in tools:
        if p.name in DIRECT: st="CONECTADA_DIRECTA_APP"
        elif p.name in reach: st="REFERENCIADA_DESDE_HERRAMIENTA_CONECTADA"
        else: st="SOLO_CLI_SIN_REFERENCIA_APP"
        rows.append({"name":p.name,"category":p.name.split("_")[1] if p.name.startswith("trazo_") and len(p.name.split("_"))>1 else p.name.split("_")[0],"bytes":p.stat().st_size,"sha256":sha(p),"status":st,"direct_binding":DIRECT.get(p.name),"references_tools":refmap[p.name]})
    natives=[{"name":"AvatarTrainingSuite.exe","path":"dist/AvatarTrainingSuite.exe","status":"HOST_APP_NATIVA","evidence":"interfaz Win32 activa"},{"name":"TrazoMeasure.exe","path":"dist/measure/TrazoMeasure.exe","status":"CONECTADA_INDIRECTA_NATIVA","evidence":"platform_win32.c plat_compare_views lo invoca;plat_measure_native existe sin llamada directa localizada"},{"name":"TrazoCompare.exe","path":"dist/compare/TrazoCompare.exe","status":"CONECTADA_DIRECTA_NATIVA","evidence":"menú M_2D_COMPARE → plat_compare_views() → compare/TrazoCompare.exe"},{"name":"TrazoSolver.exe","path":"dist/TrazoSolver.exe","status":"EXE_NO_INVOCADO_POR_APP_ACTUAL","evidence":"no hay llamada en C a TrazoSolver.exe;el botón Solver restringido llama al solver Python trazo_constrained_deform.py"},{"name":"avatar_render.exe","path":"dist/avatar_render.exe","status":"NO_CONECTADA","evidence":"sin referencia en app/src/main/c"}]
    for x in natives: x.update({"bytes":(ROOT/x["path"]).stat().st_size,"sha256":sha(ROOT/x["path"])})
    cnt=Counter(r["status"] for r in rows); out={"schema":"trazo.auditoria_conexiones/1","created_at_utc":datetime.now(timezone.utc).isoformat(timespec="seconds"),"scope":"Herramientas Python en tools/*.py y ejecutables en dist;el estado de conexión directa exige llamada C observada,no aparición en textos o documentación.","summary":{"python_tools":len(rows),"python_direct":cnt["CONECTADA_DIRECTA_APP"],"python_indirect":cnt["REFERENCIADA_DESDE_HERRAMIENTA_CONECTADA"],"python_cli_only":cnt["SOLO_CLI_SIN_REFERENCIA_APP"],"native_executables":len(natives)},"native_executables":natives,"direct_script_bindings":DIRECT,"python_tools":rows,"limits":["Referencia indirecta=el nombre del archivo aparece en el código de una herramienta conectada;no prueba que esa rama se ejecute ni que la conexión sea visible para el usuario.","Conexión directa = llamada de lanzamiento en C;no prueba clic real ni que el resultado sea correcto.","El estado refleja la fuente actual,no la promesa de producto.","No se ejecutaron herramientas ni se modificaron mallas en esta auditoría."]}; OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
    bycat=Counter(r["category"] for r in rows if r["status"]=="SOLO_CLI_SIN_REFERENCIA_APP")
    md=["# Auditoría de conexión de herramientas existentes","",f"Generado `{out['created_at_utc']}`.","", "## Resumen","",f"- Herramientas Python en `tools/`: **{len(rows)}**.",f"- Conectadas directas a la app: **{cnt['CONECTADA_DIRECTA_APP']}**.",f"- Referenciadas desde una herramienta conectada (indirectas,no verificado en ejecución): **{cnt['REFERENCIADA_DESDE_HERRAMIENTA_CONECTADA']}**.",f"- Sólo CLI sin referencia en la app: **{cnt['SOLO_CLI_SIN_REFERENCIA_APP']}**.",f"- Ejecutables nativos inventariados: **{len(natives)}**.","", "## Ejecutables nativos","", "| Nombre | Estado | Evidencia |","|---|---|---|"]
    for n in natives: md.append(f"| {n['name']} | `{n['status']}` | {n['evidence']} |")
    md+=["", "## Scripts con conexión directa","", "| Script | Punto de llamada |","|---|---|"]
    for k,v in sorted(DIRECT.items()): md.append(f"| `{k}` | {v} |")
    md+=["", "## Scripts referenciados de forma indirecta","",", ".join(f"`{r['name']}`" for r in rows if r["status"]=="REFERENCIADA_DESDE_HERRAMIENTA_CONECTADA"), "", "## Scripts sólo CLI (agrupado por prefijo)","", "| Prefijo | Cantidad |","|---|---:|"]
    for k,v in bycat.most_common(): md.append(f"| `{k}` | {v} |")
    md+=["", "## Lectura","", "- La conexión directa es sólo **15 de252** scripts;hay219 sólo CLI.","- **TrazoCompare.exe** está conectado por ruta nativa desde el menú de comparación. **TrazoMeasure.exe** sólo se usa dentro de esa comparación;su función nativa directa no tiene llamada localizada. **TrazoSolver.exe** no es el solver que lanza el botón Solver restringido. **avatar_render.exe** no está referenciado por la app.","- Entre los no conectados están herramientas sustantivas de medición,pose,entrenamiento,wireframe,geometría,exportación,calibración y recetas;el detalle completo por nombre,hash,referencias y estado está en el JSON de al lado.","- Esta auditoría no arregla ni lanza nada;fija la lista de trabajo."]; MD.write_text("\n".join(md)+"\n",encoding="utf-8"); print("AUDIT_CONEXIONES",json.dumps({"summary":out["summary"],"bycat_unconnected":bycat.most_common(12)},ensure_ascii=True))
if __name__=="__main__": main()
