"""R1e-b1: genera poses articuladas aleatorias en el rig T3 y guarda12 posiciones de huesos. No guarda blend."""
from __future__ import annotations
import hashlib,json,math
from pathlib import Path
from datetime import datetime,timezone
import bpy,numpy as np
ROOT=Path(__file__).resolve().parent.parent; OUT=ROOT/"docs/references/motor_proporciones/t3_rgb_v2/pose_inferencia_R1e_b"; ARMATURE="Mujer_Base_MPFB.rig"; EXPECTED="d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"; N=800; SEED=20261223
ORDER=[5,6,7,8,9,10,11,12,13,14,15,16]; MAP={5:"upperarm01.L",7:"lowerarm01.L",9:"wrist.L",11:"upperleg01.L",13:"lowerleg01.L",15:"foot.L",6:"upperarm01.R",8:"lowerarm01.R",10:"wrist.R",12:"upperleg01.R",14:"lowerleg01.R",16:"foot.R"}
VAR=[("spine02",10,20),("spine03",10,20),("upperarm01.L",25,55),("upperarm01.R",25,55),("lowerarm01.L",25,55),("lowerarm01.R",25,55),("upperleg01.L",18,45),("upperleg01.R",18,45),("lowerleg01.L",20,45),("lowerleg01.R",20,45)]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    OUT.mkdir(parents=True,exist_ok=True); src=Path(bpy.data.filepath).resolve(); h0=sha(src)
    if h0!=EXPECTED: raise SystemExit("T3_SHA_INESPERADA")
    arm=bpy.data.objects[ARMATURE]; rng=np.random.default_rng(SEED)
    for pb in arm.pose.bones:
        pb.rotation_mode="XYZ"; pb.location=(0,0,0); pb.scale=(1,1,1); pb.rotation_euler=(0,0,0)
    arm.rotation_mode="XYZ"; arm.location=(0,0,0); arm.scale=(1,1,1); arm.rotation_euler=(0,0,0)
    P=np.zeros((N,len(ORDER),3),np.float32); Q2=np.zeros((N,len(ORDER),2),np.float32); params=np.zeros((N,len(VAR)+1),np.float32)
    for k in range(N):
        for pb in arm.pose.bones:
            if pb.rotation_mode!="XYZ": pb.rotation_mode="XYZ"
            pb.rotation_euler=(0,0,0); pb.location=(0,0,0); pb.scale=(1,1,1)
        for j,(bn,sd,clip) in enumerate(VAR):
            ang=np.clip(rng.normal(0,sd,size=3),-clip,clip)*math.pi/180.0; arm.pose.bones[bn].rotation_euler=tuple(ang); params[k,j]=float(np.linalg.norm(ang))
        yaw=float(rng.uniform(0,2*math.pi)); arm.rotation_euler=(0,0,yaw); params[k,-1]=yaw; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); dg.update()
        for j,idx in enumerate(ORDER): P[k,j]=np.asarray(arm.matrix_world @ arm.pose.bones[MAP[idx]].head,dtype=np.float32)
        xz=P[k][:,[0,2]].copy(); c=xz.mean(0); h=float(xz[:,1].max()-xz[:,1].min()); h=max(h,1e-6); Q2[k]=(xz-c)/h
    # restore rest-ish state without saving
    for pb in arm.pose.bones: pb.rotation_euler=(0,0,0); pb.location=(0,0,0); pb.scale=(1,1,1)
    arm.rotation_euler=(0,0,0); bpy.context.view_layer.update(); h1=sha(src)
    if h1!=EXPECTED: raise SystemExit("T3_SHA_CAMBIO")
    p=OUT/"pose_bank_T3_articuladas.npz"; np.savez_compressed(p,positions3d_world=P,xy2d_norm=Q2,order=np.asarray(ORDER),bone_names=np.asarray([MAP[i] for i in ORDER]),variation_names=np.asarray([v[0] for v in VAR]+["yaw"]),variation_params_rad=params,seed=np.int32(SEED),source_sha256=np.asarray(EXPECTED),height_rest_m=np.float32(1.7000221898779273))
    meta={"schema":"trazo.t3_rgb_v2.posebank_T3_R1e_b/1","generated_at_utc":datetime.now(timezone.utc).isoformat(timespec="seconds"),"n_poses":N,"seed":SEED,"order_rtmw_indices":ORDER,"bones":[MAP[i] for i in ORDER],"variation":[{"bone":bn,"sigma_deg":sd,"clip_deg":cl} for bn,sd,cl in VAR]+[{"global_yaw_deg":[0,360]}],"normalization":"xy2d=(world_x,world_z);se resta media de12 y se divide por rango z del esqueleto","source_T3_sha256":EXPECTED,"source_saved":False,"npz":str(p.relative_to(ROOT)).replace('\\','/'),"npz_sha256":sha(p),"limits":["Poses sintéticas aleatorias del rig T3;no son poses humanas reales ni verdad anatómica.","Rotaciones locales aleatorias pueden producir poses poco naturales; sirven para probar el predictor, no como dataset de producción.","Sólo se guardan12 cabezas de huesos,no malla/render ni rotaciones para reaplicar todavía."]}
    (OUT/"POSE_BANK_R1E_B_MANIFEST.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8"); print("R1E_B1_BANK_DONE",json.dumps({"n":N,"npz_sha256":sha(p),"min_height":float((P[:,:,2].max(1)-P[:,:,2].min(1)).min()),"finite":bool(np.isfinite(P).all() and np.isfinite(Q2).all())}),flush=True)
if __name__=="__main__": main()
