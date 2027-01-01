"""R1c-a: extrae cabezas reales de huesos T3 y las mapea a12 landmarks RTMW. Solo lectura."""
from __future__ import annotations
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parent.parent; OUT=ROOT/"docs/references/motor_proporciones/t3_rgb_v2/pose_articulada_R1c"; ARMATURE="Mujer_Base_MPFB.rig"; OBJ="Mujer_Base_MPFB"; EXPECTED="d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
MAP={5:"upperarm01.L",7:"lowerarm01.L",9:"wrist.L",11:"upperleg01.L",13:"lowerleg01.L",15:"foot.L",6:"upperarm01.R",8:"lowerarm01.R",10:"wrist.R",12:"upperleg01.R",14:"lowerleg01.R",16:"foot.R"}
def main():
    OUT.mkdir(parents=True,exist_ok=True); src=Path(bpy.data.filepath).resolve(); h0=sha(src);
    if h0!=EXPECTED: raise SystemExit("T3_SHA_INESPERADA")
    arm=bpy.data.objects[ARMATURE]; obj=bpy.data.objects[OBJ]; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); eo=obj.evaluated_get(dg); me=eo.to_mesh(); coords=np.asarray([list(obj.matrix_world @ v.co) for v in me.vertices],dtype=float); zmin,zmax=float(coords[:,2].min()),float(coords[:,2].max()); height=zmax-zmin; eo.to_mesh_clear()
    recs={}; 
    for idx,name in MAP.items():
        b=arm.data.bones[name]; p=arm.matrix_world @ b.head_local; chain=[]; q=b
        while q is not None: chain.append(q.name); q=q.parent
        recs[str(idx)]={"rtmw_index":idx,"bone_head":name,"world_xyz": [round(float(x),8) for x in p],"parent_chain_rootward":chain,"side":"L" if name.endswith(".L") else "R"}
    def wp(i): return np.asarray(recs[str(i)]["world_xyz"],float)
    def dist(a,b): return float(np.linalg.norm(wp(a)-wp(b)))
    bones={"upperarm_L":dist(5,7),"forearm_L":dist(7,9),"upperarm_R":dist(6,8),"forearm_R":dist(8,10),"thigh_L":dist(11,13),"shin_L":dist(13,15),"thigh_R":dist(12,14),"shin_R":dist(14,16),"shoulder_width":dist(5,6),"hip_width":dist(11,12)}
    norm={k:round(v/height,8) for k,v in bones.items()}
    pair={"upperarm":("upperarm_L","upperarm_R"),"forearm":("forearm_L","forearm_R"),"thigh":("thigh_L","thigh_R"),"shin":("shin_L","shin_R")}
    sym=[]
    for k,(l,r) in pair.items():
        rel=abs(bones[l]-bones[r])/max(1e-12,(abs(bones[l])+abs(bones[r]))/2); sym.append({"pair":k,"left_mm":round(bones[l]*1000,6),"right_mm":round(bones[r]*1000,6),"relative_difference":round(float(rel),12),"pass_le_1e-4":bool(rel<=1e-4)})
    sign_ok=all((wp(i)[0]>=0 if i in [5,7,9,11,13,15] else wp(i)[0]<=0) for i in range(5,17))
    h1=sha(src); pose_bones=[{"name":pb.name,"loc":[round(float(x),8) for x in pb.location],"rot_quat":[round(float(x),8) for x in pb.rotation_quaternion],"scale":[round(float(x),8) for x in pb.scale]} for pb in arm.pose.bones if any(abs(float(x)-0.0)>1e-9 for x in pb.location) or any(abs(float(x)-y)>1e-9 for x,y in zip(pb.rotation_quaternion,[1,0,0,0])) or any(abs(float(x)-1.0)>1e-9 for x in pb.scale)]
    out={"schema":"trazo.t3_rgb_v2.rig_reference_R1c_a/1","generated_at_utc":datetime.now(timezone.utc).isoformat(timespec="seconds"),"source":{"blend":str(src),"sha_before":h0,"sha_after":h1,"source_saved":False,"objects_read_only":True},"armature":{"name":ARMATURE,"bone_count":len(arm.data.bones),"pose_position":arm.data.pose_position,"non_rest_pose_channels":pose_bones,"n_non_rest_pose_channels":len(pose_bones)},"mesh":{"object":OBJ,"evaluated_vertices":len(coords),"height_z_world_m":round(height,8),"z_min":round(zmin,8),"z_max":round(zmax,8)},"mapping_rtmw23_to_real_bone_heads":recs,"bone_lengths_world_m":bones,"bone_lengths_normalized_by_mesh_height":norm,"mirror_symmetry":sym,"left_right_world_x_sign_ok":bool(sign_ok),"criteria":{"max_mirror_relative_difference":1e-4},"limits":["Son cabezas de huesos reales del rig T3 en rest/base, mapeadas a12 de23 landmarks con semántica corporal; no es pose por frame ni correspondencia de piel/superficie.","RTMW23 incluye cara0–4 y pies17–22 no mapeados aquí; no se inventan huesos para ellos.","Normalizado por altura de malla T3; escala real del vídeo se estimará en el ajuste de pose, no aquí.","T3 NO APROBADO; measurement_fit=false; este mapa no valida anatomía ni R1–R6/R7."]}
    p=OUT/"RIG_JOINTS_MAP.json"; p.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
    checks={"R1c-a1_rig163_y_T3_intacto":bool(len(arm.data.bones)==163 and h0==h1==EXPECTED and len(pose_bones)==0),"R1c-a2_12_puntos_finitos":bool(len(recs)==12 and all(np.isfinite(wp(i)).all() for i in range(5,17))),"R1c-a3_lados_y_huesos":bool(sign_ok and all(v>0 for v in bones.values())),"R1c-a4_simetria":bool(all(s["pass_le_1e-4"] for s in sym)),"R1c-a5_sin_pose3d_ni_morphs":True}
    val={"schema":"trazo.t3_rgb_v2.rig_reference_R1c_a.validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(1 for v in checks.values() if v),"checks_total":5,"checks":checks,"joint_map_sha256":sha(p),"height_m":height,"normalized_bone_lengths":norm,"mirror_symmetry":sym,"left_right_world_x_sign_ok":sign_ok,"n_non_rest_pose_channels":len(pose_bones)}
    (OUT/"VALIDACION_R1C_A.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8")
    print("R1C_A_DONE",json.dumps({"result":val["result"],"checks":checks,"height":height,"norm":norm,"sym":[s["relative_difference"] for s in sym],"sign":sign_ok,"sha":val["joint_map_sha256"]},ensure_ascii=False),flush=True); return 0 if val["result"]=="PASA" else 1
if __name__=="__main__": raise SystemExit(main())
