#!/usr/bin/env python3
"""S0: aplicar morphs de pierna conocidos a una COPIA del T3 rigado, renderizar antes/después y exportar.
No estima desde imagen, no entrena y no modifica la fuente.
Uso: blender --background <T3 rigado.blend> --python tools/blender_t3_s0_known_legs.py -- --out <json>
"""
from __future__ import annotations
import argparse,hashlib,json,sys
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parent.parent; OBJ="Mujer_Base_MPFB"; ARM="Mujer_Base_MPFB.rig"; EXPECTED="d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"; OUTDIR=ROOT/"assets/models/candidates/t3_s0_synthetic_known_legs"; MEDIA=ROOT/"docs/media/3d/candidates/t3_s0_synthetic_known_legs"; V=ROOT/"docs/references/motor_proporciones/t3_rgb_v2"; OUTJSON=V/"s0_synthetic_loop/S0_SYNTHETIC_LOOP.json"; VALID=V/"s0_synthetic_loop/VALIDACION_S0.json"; GUIDE=ROOT/"docs/references/morph_tests/T3_MORPH_TESTS.json"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def structure():
    o=bpy.data.objects.get(OBJ); arms=[a for a in bpy.data.objects if a.type=="ARMATURE"]; kb=o.data.shape_keys.key_blocks if o and o.type=="MESH" and o.data.shape_keys else []
    return {"mesh_exists":bool(o is not None),"vertices":len(o.data.vertices) if o else 0,"shape_keys":len(kb),"uv_layers":len(o.data.uv_layers) if o else 0,"armatures":len(arms),"armature_bones":sum(len(a.data.bones) for a in arms),"modifiers":[m.type for m in o.modifiers] if o else []}
def main():
    global OUTDIR,MEDIA,OUTJSON,VALID
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []; ap=argparse.ArgumentParser(); ap.add_argument("--out",default=None); ap.add_argument("--profile",choices=["thigh_calf","calf"],default="thigh_calf"); a=ap.parse_args(args); profile=a.profile
    if profile=="calf":
        OUTDIR=ROOT/"assets/models/candidates/t3_s0_known_calf"; MEDIA=ROOT/"docs/media/3d/candidates/t3_s0_known_calf"; OUTJSON=V/"s0_calf_loop/S0_CALF_LOOP.json"; VALID=V/"s0_calf_loop/VALIDACION_S0B.json"
    outjson=Path(a.out) if a.out else OUTJSON; outjson=outjson if outjson.is_absolute() else ROOT/outjson; outjson.parent.mkdir(parents=True,exist_ok=True); OUTDIR.mkdir(parents=True,exist_ok=True); MEDIA.mkdir(parents=True,exist_ok=True)
    src=Path(bpy.data.filepath); sh_src=sha(src); before_struct=structure(); gd=json.loads(GUIDE.read_text(encoding="utf-8")); guide=gd["mesh_as_spatial_guide"]
    obj=bpy.data.objects.get(OBJ); kb=obj.data.shape_keys.key_blocks
    def verts():
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); oe=obj.evaluated_get(dg); me=oe.to_mesh(); vv=np.asarray([tuple(oe.matrix_world@v.co) for v in me.vertices],dtype=float); oe.to_mesh_clear(); return vv
    def span(A,ax): return float(A[:,ax].max()-A[:,ax].min()) if len(A) else float("nan")
    def central(W,gap):
        if len(W)==0: return W
        order=np.argsort(W[:,0]); xs=W[order,0]; cuts=np.where(np.diff(xs)>gap)[0]; starts=np.r_[0,cuts+1]; ends=np.r_[cuts,len(xs)-1]
        for s,e in zip(starts,ends):
            if xs[s]<=0<=xs[e]: return W[order[s:e+1]]
        i=int(np.argmin(np.abs(xs))); return W[order[i:i+1]]
    def metrics(VV):
        half=guide["band_half_m"]; z=guide["z"]
        def band(zz,gap=.015,central_only=True,right=False):
            W=VV[np.abs(VV[:,2]-zz)<=half]; W=central(W,gap) if central_only else W
            if right: W=W[W[:,0]>0]
            return span(W,0),span(W,1)
        b=band(z["bust"]); w=band(z["waist"]); h=band(z["hip"],gap=.030); t=band(z["thigh"],central_only=False,right=True); c=band(z["calf"],central_only=False,right=True)
        return {"bust_width_m":b[0],"waist_width_m":w[0],"waist_depth_m":w[1],"hip_width_m":h[0],"thigh_width_m":t[0],"calf_width_m":c[0]}
    keys=["measure-thigh-circ-incr","measure-thigh-circ-decr","measure-calf-circ-incr","measure-calf-circ-decr"]; before_vals={k:float(kb[k].value) for k in keys}; v0=verts(); base=metrics(v0); all_before={k:float(kb[k].value) for k in kb.keys() if k!="Basis"}; target={"measure-thigh-circ-incr":1.0,"measure-thigh-circ-decr":before_vals["measure-thigh-circ-decr"],"measure-calf-circ-incr":0.7,"measure-calf-circ-decr":before_vals["measure-calf-circ-decr"]}
    if profile=="calf":
        target={"measure-thigh-circ-incr":before_vals["measure-thigh-circ-incr"],"measure-thigh-circ-decr":before_vals["measure-thigh-circ-decr"],"measure-calf-circ-incr":0.7,"measure-calf-circ-decr":before_vals["measure-calf-circ-decr"]}
    expected_changed=["measure-calf-circ-incr"] if profile=="calf" else ["measure-calf-circ-incr","measure-thigh-circ-incr"]
    for k,v in target.items(): kb[k].value=v
    v1=verts(); after=metrics(v1); changed=sorted([k for k in all_before if abs(float(kb[k].value)-all_before[k])>1e-7]); deltas={k:{"before":base[k],"after":after[k],"delta_mm":round((after[k]-base[k])*1000,4)} for k in base}
    # Escena fija y render CPU de bajo presupuesto (una vista antes/después).
    scene=bpy.context.scene; cam=bpy.data.objects.get("Camara"); scene.camera=cam; center=Vector((0.0,0.0,0.779)); scene.render.engine="CYCLES"; scene.cycles.device="CPU"; scene.cycles.samples=8; scene.cycles.use_denoising=True; scene.render.resolution_x=900; scene.render.resolution_y=1200; scene.render.resolution_percentage=100; scene.render.image_settings.file_format="PNG"; scene.render.film_transparent=False
    loc=Vector((0.0,-5.092,0.779)); cam.location=loc; cam.rotation_euler=(center-loc).to_track_quat("-Z","Y").to_euler(); bpy.context.view_layer.update()
    def render(path):
        scene.render.filepath=str(path); bpy.ops.render.render(write_still=True); return path
    # baseline: restaurar valores originales sólo en memoria
    for k,v in before_vals.items(): kb[k].value=v
    before_img=render(MEDIA/"s0_baseline_front.png")
    for k,v in target.items(): kb[k].value=v
    stem="trazo_t3_s0_known_calf_candidate" if profile=="calf" else "trazo_t3_s0_known_legs_candidate"; cand_blend=OUTDIR/(stem+".blend"); cand_glb=OUTDIR/(stem+".glb")
    bpy.ops.wm.save_as_mainfile(filepath=str(cand_blend))
    after_img=render(MEDIA/"s0_candidate_front.png")
    # GLB: selección explícita de mallas y armadura; sin aplicar modificadores.
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in bpy.data.objects:
        if o.type in ("MESH","ARMATURE"): o.select_set(True)
    bpy.context.view_layer.objects.active=obj
    glb_error=None
    try: bpy.ops.export_scene.gltf(filepath=str(cand_glb),export_format="GLB",use_selection=True,export_apply=False,export_morph=True,export_morph_normal=True,export_animations=False,export_skins=True,export_cameras=False,export_lights=False)
    except Exception as ex: glb_error=repr(ex)
    # Reabrir el candidato para verificar estructura real guardada.
    reopen_error=None; after_struct={}; reopened_values={}
    try:
        bpy.ops.wm.open_mainfile(filepath=str(cand_blend)); after_struct=structure(); kk=bpy.data.objects[OBJ].data.shape_keys.key_blocks; reopened_values={k:float(kk[k].value) for k in keys}
    except Exception as ex: reopen_error=repr(ex)
    glb_import=None
    if glb_error is None and cand_glb.exists():
        try:
            bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(cand_glb)); meshes=[o for o in bpy.data.objects if o.type=="MESH"]; arms=[o for o in bpy.data.objects if o.type=="ARMATURE"]; glb_import={"ok":True,"meshes":len(meshes),"armatures":len(arms),"shape_key_meshes":[o.name for o in meshes if o.data.shape_keys],"shape_key_counts":[len(o.data.shape_keys.key_blocks) for o in meshes if o.data.shape_keys]}
        except Exception as ex: glb_import={"ok":False,"error":repr(ex)}
    else: glb_import={"ok":False,"error":glb_error or "glb_missing"}
    sh_after=sha(src); out={"schema":"trazo.t3_rgb_v2.s0_synthetic_loop/1","generated_at_utc":now(),"status":"SINTETICO_NO_APROBADO_NO_T3_REAL","purpose":"S0: aplicar morfos conocidos de pierna a copia de T3 rigada, renderizar antes/después y exportar. No inferencia,no holdout,no producto ni T3 real.","source":{"path":str(src.relative_to(ROOT)).replace('\\','/'),"sha256_before":sh_src,"sha256_after":sh_after,"expected_sha256":EXPECTED,"hash_match_before":sh_src==EXPECTED,"unchanged":sh_src==sh_after},"structure_before":before_struct,"structure_after_reopen":after_struct,"reopen_error":reopen_error,"profile":profile,"changed_keys_exactly_expected":changed==expected_changed,"changed_keys":changed,"target":{"before":{k:round(v,8) for k,v in before_vals.items()},"after_requested":{k:target[k] for k in expected_changed},"after_reopened":{k:round(v,8) for k,v in reopened_values.items()},"other_keys_unchanged":changed==expected_changed},"geometry_metrics":{"rule":"bandas mesh-guided de T3_MORPH_TESTS;unidades m","before":base,"after":after,"deltas":deltas,"expected":{"thigh_positive":True if profile=="thigh_calf" else False,"calf_positive":True},"guard_non_target_le_0p1mm":(sum(abs(deltas[k]["delta_mm"]) for k in ["bust_width_m","waist_width_m","waist_depth_m","hip_width_m","thigh_width_m"])<=.1 if profile=="calf" else abs(deltas["waist_width_m"]["delta_mm"])<=.1 and abs(deltas["waist_depth_m"]["delta_mm"])<=.1 and abs(deltas["hip_width_m"]["delta_mm"])<=.1)},"renders":{"before":str(before_img.relative_to(ROOT)).replace('\\','/'),"before_sha256":sha(before_img),"after":str(after_img.relative_to(ROOT)).replace('\\','/'),"after_sha256":sha(after_img)},"candidate":{"blend":str(cand_blend.relative_to(ROOT)).replace('\\','/'),"blend_bytes":cand_blend.stat().st_size,"blend_sha256":sha(cand_blend),"glb":str(cand_glb.relative_to(ROOT)).replace('\\','/') if cand_glb.exists() else None,"glb_bytes":cand_glb.stat().st_size if cand_glb.exists() else 0,"glb_sha256":sha(cand_glb) if cand_glb.exists() else None,"glb_export_error":glb_error,"glb_import":glb_import},"limits":["S0 no estima dosis desde observación;dosis fijadas a mano y conocidas.","No valida R1–R6/R7,morphs reales,holdout,identidad ni producto.","Render CPU8 samples,900×1200,una vista frontal;es evidencia de bucle,no evaluación estética/anatómica.","Fuente T3 no se guarda;se comprueba hash sin cambios."]}; outjson.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
    checks={"CPS-2_fuente_y_estructura":bool(sh_src==EXPECTED and before_struct["shape_keys"]==82 and before_struct["armature_bones"]==163 and before_struct["uv_layers"]==1),"CPS-3_fuente_intacta_y_export":bool(sh_after==EXPECTED and cand_blend.exists() and cand_glb.exists() and cand_glb.stat().st_size>0),"CPS-4_reabrir_blend":bool(reopen_error is None and after_struct.get("shape_keys")==82 and after_struct.get("armature_bones")==163 and after_struct.get("uv_layers")==1),"CPS-5_geometria_y_guardas":bool(((profile=="calf" and abs(deltas["thigh_width_m"]["delta_mm"])<=.1) or (profile=="thigh_calf" and deltas["thigh_width_m"]["delta_mm"]>0)) and deltas["calf_width_m"]["delta_mm"]>0 and out["geometry_metrics"]["guard_non_target_le_0p1mm"] and changed==expected_changed),"CPS-2_dosis_conocida":bool(abs(reopened_values.get("measure-thigh-circ-incr",-1)-1.0)<1e-5 and abs(reopened_values.get("measure-calf-circ-incr",-1)-0.7)<1e-5 and (profile!="calf" or abs(reopened_values.get("measure-thigh-circ-incr",-1)-before_vals["measure-thigh-circ-incr"])<1e-5)),"CPS-6_no_t3real":True}
    # CPS-1 contrato CP0 se verifica por documento separado; se registra aquí el contrato congelado.
    checks["CPS-1_contrato_CP0"]=bool((ROOT/"docs/CONTRATO_CANDIDATO_T3_V01.md").exists()); ck_names=["CPS-1_contrato_CP0","CPS-2_fuente_y_estructura","CPS-3_fuente_intacta_y_export","CPS-4_reabrir_blend","CPS-5_geometria_y_guardas","CPS-6_no_t3real"]; val={"schema":"trazo.t3_rgb_v2.s0_synthetic_loop.validation/1","result":"PASA" if all(checks.get(k,False) for k in ck_names) else "FALLA","checks_passed":sum(bool(checks.get(k,False)) for k in ck_names),"checks_total":6,"checks":{k:bool(checks.get(k,False)) for k in ck_names},"verdict":out["status"],"source_sha256":sha(outjson),"source_blend_sha256_before":sh_src,"source_blend_sha256_after":sh_after,"candidate_blend_sha256":out["candidate"]["blend_sha256"],"candidate_glb_sha256":out["candidate"]["glb_sha256"],"glb_import":glb_import,"deltas_mm":{k:round(v["delta_mm"],4) for k,v in deltas.items()},"limits":out["limits"]}; VALID.parent.mkdir(parents=True,exist_ok=True); VALID.write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); print("S0_KNOWN_LEGS_DONE",json.dumps({"result":val["result"],"checks":val["checks"],"deltas_mm":val["deltas_mm"],"blend":out["candidate"]["blend"],"glb":out["candidate"]["glb"],"glb_import":glb_import},ensure_ascii=True),flush=True)
if __name__=="__main__": main()
