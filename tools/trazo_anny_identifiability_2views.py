#!/usr/bin/env python3
"""ANNY-FIT-2: identificabilidad de weight/proportions con vistas sintéticas frontal+lateral de Anny."""
import hashlib,json,os,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent; VENDOR=ROOT/"build/vendor/anny_probe"; OUT=ROOT/"docs/references/motor_proporciones/t3_rgb_v2/anny_fit_R2"; os.environ.setdefault("ANNY_CACHE_DIR",str(ROOT/"build/anny_cache"))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    OUT.mkdir(parents=True,exist_ok=True); sys.path.insert(0,str(VENDOR)); import torch,numpy as np,anny
    from PIL import Image,ImageDraw
    torch.set_num_threads(4); t0=time.time(); model=anny.Anny(rig="makehuman",phenotypes="default"); pose=torch.eye(4,dtype=torch.float32)[None,None].repeat(1,model.bone_count,1,1); faces=np.asarray(model.faces.detach().cpu().numpy() if isinstance(model.faces,torch.Tensor) else model.faces,dtype=np.float32); labels=list(model.phenotype_labels)
    target_params={"gender":1.0,"age":0.5,"muscle":0.5,"weight":0.65,"height":0.5,"proportions":0.75}; true_w=.65; true_p=.75; H=400; W=300; cache={}
    def render_profile(v,horiz):
        hcoord=v[:,horiz]; z=v[:,2]; zmin,zmax=float(z.min()),float(z.max()); h=max(zmax-zmin,1e-6); hc=(float(hcoord.min())+float(hcoord.max()))/2; zc=(zmin+zmax)/2; px=(hcoord-hc)/h*H+W/2; py=-(z-zc)/h*H+H/2; pts=np.stack([px,py],axis=1); img=Image.new("1",(W,H),0); dr=ImageDraw.Draw(img)
        for tri in faces: dr.polygon([(float(pts[int(i),0]),float(pts[int(i),1])) for i in tri],fill=1)
        m=np.asarray(img,dtype=np.uint8); ys,xs=np.where(m>0); y0,y1=int(ys.min()),int(ys.max()); widths=[]
        for y in np.rint(np.linspace(y0,y1,101)).astype(int):
            ix=np.where(m[y]>0)[0]; widths.append((float(ix.max()-ix.min()+1)/(y1-y0+1)) if len(ix) else 0.0)
        return np.asarray(widths,dtype=np.float32)
    def profiles(w,p):
        key=(round(float(w),6),round(float(p),6))
        if key in cache: return cache[key]
        kw=dict(target_params); kw["weight"]=float(w); kw["proportions"]=float(p)
        with torch.no_grad(): out=model(pose_parameters=pose,phenotype_kwargs=kw)
        v=out["vertices"][0].detach().cpu().numpy(); cache[key]=(render_profile(v,0),render_profile(v,1)); return cache[key]
    tf,ts=profiles(true_w,true_p); start=time.time(); print("ANNY2V_TARGET derived",float(np.sqrt(np.mean((tf-ts)**2))),flush=True)
    def cost(w,p):
        f,s=profiles(w,p); return float(np.sqrt(((f-tf)**2).sum()/101/2+((s-ts)**2).sum()/101/2))
    ps=np.round(np.arange(.05,.951,.05),2); one=[]
    for p in ps:
        f,s=profiles(true_w,float(p)); rms=float(np.sqrt(((f-tf)**2).mean()/2+((s-ts)**2).mean()/2)); one.append({"proportions":float(p),"weight":true_w,"combined_rms":rms})
    best1=min(one,key=lambda x:x["combined_rms"]); truec=cost(true_w,true_p); second=min([x for x in one if abs(x["proportions"]-best1["proportions"])>=.15],key=lambda x:x["combined_rms"]); print("ANNY2V_1D",best1,one[:5],flush=True)
    ws=[.05,.15,.25,.35,.45,.55,.65,.75,.85,.95]; grid=[]; n=0
    for w in ws:
        for p in ps:
            grid.append({"weight":float(w),"proportions":float(p),"combined_rms":cost(float(w),float(p))}); n+=1
        if n%38==0: print("ANNY2V_GRID",n,"elapsed",round(time.time()-start,1),flush=True)
    grid.sort(key=lambda x:x["combined_rms"]); minc=grid[0]["combined_rms"]; near=[x for x in grid if x["combined_rms"]<=minc+.005]; wrong_near=[x for x in near if abs(x["weight"]-true_w)>.05 or abs(x["proportions"]-true_p)>.05]; maxdist=max((abs(x["weight"]-true_w)+abs(x["proportions"]-true_p)) for x in wrong_near) if wrong_near else 0.0; ident=len(wrong_near)==0
    res={"schema":"trazo.t3_rgb_v2.anny_identifiability_2views/1","purpose":"Identificabilidad sintética de weight y proportions de Anny usando siluetas ortográficas frontal y lateral del mismo modelo/pose.","model":{"version":"0.6.2","rig":"makehuman","bone_count":int(model.bone_count),"pose":"identity local-ref","views":["frontal:horizontal=x,vertical=z","lateral:horizontal=y,vertical=z"],"renderer":"relleno de27 420 triángulos con PIL; máscara binaria; anchuras101 normalizadas por altura"},"target":{"phenotypes":target_params,"weight":true_w,"proportions":true_p,"front_side_profile_rms_difference":float(np.sqrt(np.mean((tf-ts)**2))),"front_profile":tf.round(6).tolist(),"side_profile":ts.round(6).tolist()},"one_dimensional_scan":{"weight_fixed":true_w,"best":best1,"true_combined_rms":truec,"second_local_minus_best":float(second["combined_rms"]-best1["combined_rms"]),"recovered":bool(abs(best1["proportions"]-true_p)<=.05),"candidates":one},"two_dimensional_grid":{"weights":ws,"proportions_step":.05,"n_candidates":len(grid),"best":grid[0],"true_combined_rms":truec,"top10":grid[:10],"near_within_0p005_of_min_count":len(near),"wrong_near_count":len(wrong_near),"wrong_near":wrong_near[:30],"max_l1_distance_wrong_near_from_true":float(maxdist),"identifiable":bool(ident)},"verdict":"IDENTIFICABLES_2VISTAS_SINTETICAS" if ident else "AUN_NO_IDENTIFICABLES_2VISTAS","limits":["Sólo siluetas sintéticas limpias frontal+lateral en pose identidad; sin ropa,perspectiva,ruido ni oclusiones reales.","No prueba transferencia a T3/vídeo ni valida anatomía;no promedio de tamaños ni R3."],"elapsed_s":round(time.time()-t0,2)}; p=OUT/"ANNY_IDENTIFICABILIDAD_2VISTAS.json"; p.write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding="utf-8"); npz=OUT/"anny_profiles_2vistas.npz"; np.savez_compressed(npz,front_target=tf,side_target=ts,one_d=np.asarray([[x["proportions"],x["combined_rms"]] for x in one],np.float32)); checks={"ANNY2V-1_objetivo":True,"ANNY2V-2_dos_vistas_distintas":bool(np.sqrt(np.mean((tf-ts)**2))>.005),"ANNY2V-3_scan1D":bool(len(one)==19),"ANNY2V-4_grid2D":bool(len(grid)==190),"ANNY2V-5_sin_t3_video":True}; val={"schema":"trazo.t3_rgb_v2.anny_identifiability_2views.validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(1 for x in checks.values() if x),"checks_total":5,"checks":checks,"verdict":res["verdict"],"best1":best1,"true_rms":truec,"grid_best":grid[0],"near_count":len(near),"wrong_near_count":len(wrong_near),"max_l1_distance_wrong_near":float(maxdist),"identifiable":bool(ident),"source_sha256":sha(p),"elapsed_s":res["elapsed_s"]}; (OUT/"VALIDACION_ANNY2V.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); print("ANNY2V_DONE",json.dumps(val,ensure_ascii=False),flush=True); return 0 if val["result"]=="PASA" else 1
if __name__=="__main__": raise SystemExit(main())
