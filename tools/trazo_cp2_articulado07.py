#!/usr/bin/env python3
"""CP2 articulado 07: prepara cámara/objetivos3D del pointmap y lanza el rig T3 en Blender."""
import hashlib,json,subprocess,sys
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent; V=ROOT/"docs/references/motor_proporciones/t3_rgb_v2"; CP1=V/"cp1_observacion07_R1"; OUT=V/"cp2_posefit07_articulado_R1"; BLENDER=r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"; SRC=ROOT/"assets/models/base_t3/trazo_base_t3_v01_rigged.blend"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rel(p): return str(Path(p).resolve().relative_to(ROOT)).replace("\\","/")
def umeyama3(A,B):
    A=np.asarray(A,float); B=np.asarray(B,float); ma=A.mean(0); mb=B.mean(0); C=(B-mb).T@(A-ma)/len(A); U,D,Vt=np.linalg.svd(C); S=np.eye(3); S[2,2]=1 if np.linalg.det(U@Vt)>=0 else -1; R=U@S@Vt; s=float(np.trace(np.diag(D)@S)/np.mean(np.sum((A-ma)**2,axis=1))); t=mb-s*R@ma; return s,R,t
def sample(xyz,i):
    p=json.loads((CP1/"CP1_OBSERVACION07.json").read_text(encoding="utf-8"))["rtmw"]["points23"][i]; H,W=xyz.shape[:2]; x,y=int(round(p["x"])),int(round(p["y"])); v=xyz[max(0,y-3):min(H,y+4),max(0,x-3):min(W,x+4)].reshape(-1,3); v=v[np.isfinite(v).all(axis=1)]; return np.median(v,axis=0) if len(v) else None
def main():
    OUT.mkdir(parents=True,exist_ok=True); cp1=json.loads((CP1/"CP1_OBSERVACION07.json").read_text(encoding="utf-8")); px=np.array([[p["x"],p["y"]] for p in cp1["rtmw"]["points23"]],float); xyz=np.load(CP1/"pointmap07.npz")["xyz"]; P={i:sample(xyz,i) for i in range(23)}; strong=[5,6,7,8,9,10,11,12,13,14,15]; fit3=[i for i in strong if P.get(i) is not None]; 
    X=[]; b=[]; Y=[]; by=[]
    for i in fit3:
        x,y,z=P[i]; X.append([x/z,1]); b.append(px[i,0]); Y.append([y/z,1]); by.append(px[i,1])
    fx,cx=np.linalg.lstsq(np.array(X),np.array(b),rcond=None)[0]; fy,cy=np.linalg.lstsq(np.array(Y),np.array(by),rcond=None)[0]; reproj={str(i):round(float(np.linalg.norm(np.array([fx*P[i][0]/P[i][2]+cx,fy*P[i][1]/P[i][2]+cy])-px[i])),3) for i in fit3}
    rig=json.loads((V/"pose_articulada_R1c/RIG_JOINTS_MAP.json").read_text(encoding="utf-8"))["mapping_rtmw23_to_real_bone_heads"]; rest={i:np.array(rig[str(i)]["world_xyz"],float) for i in strong+[16]}; A=np.array([rest[i] for i in fit3]); B=np.array([P[i] for i in fit3]); s,R,t=umeyama3(A,B)
    # baseline metrics of similarity3D before articulation
    pred3D=(s*(R@A.T)).T+t; proj=np.c_[fx*pred3D[:,0]/pred3D[:,2]+cx,fy*pred3D[:,1]/pred3D[:,2]+cy]; err=np.linalg.norm(proj-px[fit3],axis=1); body_h=float(px[[p["score"]>=.5 for p in cp1["rtmw"]["points23"]],1].max()-px[[p["score"]>=.5 for p in cp1["rtmw"]["points23"]],1].min())
    prep={"schema":"trazo.cp2.articulated_prep/1","timestamp_utc":datetime.now(timezone.utc).isoformat(timespec="seconds"),"reference":"07_arrodillada_lago","reference_shape_hw":cp1["reference"]["shape_hw"],"source_t3":rel(SRC),"source_t3_sha256":sha(SRC),"cp1_manifest":rel(CP1/"CP1_OBSERVACION07.json"),"camera":{"fx":float(fx),"cx":float(cx),"fy":float(fy),"cy":float(cy),"reprojection_mean_px":float(np.mean(list(reproj.values()))),"reprojection_max_px":float(max(reproj.values())),"reprojection_by_joint":reproj},"similarity3D":{"scale":float(s),"R":R.tolist(),"t":t.tolist(),"fit_indices":fit3,"fit_excludes_weak16":True},"similarity_baseline_metrics":{"observed_body_height_px":round(body_h,3),"joint_error_pct_height":round(float(100*err.mean()/body_h),3),"joint_error_px_mean":round(float(err.mean()),3)},"rest_joint_xyz_t3":{str(i):rest[i].tolist() for i in rest},"target_pointmap_xyz_camera":{str(i):P[i].tolist() for i in fit3+[16] if P.get(i) is not None},"target_px":{str(i):px[i].tolist() for i in list(range(5,17))},"scores":{str(i):float(cp1["rtmw"]["points23"][i]["score"]) for i in range(5,17)},"symmetry":{"pose07_status":"pose_asimetrica_abstiene_relleno","contralateral_pose_fill_used":False,"reason":"La simetría se comprobó;al ser asimétrica no se usa para inventar articulaciones."},"limits":["Pointmap es superficie visible aproximada;direcciones de huesos no corrigen longitudes corporales T3.","El tobillo16 score.5799 queda fuera del ajuste y se evalúa/registra aparte como débil.","Pose hipótesis de trabajo;no aprobación CP2 ni morphs."]}
    pp=OUT/"CP2_PREP.json"; pp.write_text(json.dumps(prep,ensure_ascii=False,indent=2),encoding="utf-8"); print("PREP",json.dumps({"camera":prep["camera"]["reprojection_mean_px"],"similarity_scale":float(s),"baseline_err_pct":prep["similarity_baseline_metrics"]["joint_error_pct_height"]},ensure_ascii=True))
    cmd=[BLENDER,"--background",str(SRC),"--python",str(ROOT/"tools/blender_cp2_pose07.py"),"--",str(pp),str(OUT)]; r=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",errors="replace"); (OUT/"blender_pose.log").write_text(r.stdout+"\nSTDERR\n"+r.stderr,encoding="utf-8"); print("BLENDER_EXIT",r.returncode); print(r.stdout[-1400:]); print(r.stderr[-600:]); return r.returncode
if __name__=="__main__": raise SystemExit(main())
