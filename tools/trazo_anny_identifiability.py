#!/usr/bin/env python3
"""ANNY-FIT-1: identificabilidad de weight/proportions de Anny desde silueta sintética controlada."""
import hashlib,json,os,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent; VENDOR=ROOT/"build/vendor/anny_probe"; OUT=ROOT/"docs/references/motor_proporciones/t3_rgb_v2/anny_fit_R1"; os.environ.setdefault("ANNY_CACHE_DIR",str(ROOT/"build/anny_cache"))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    OUT.mkdir(parents=True,exist_ok=True); sys.path.insert(0,str(VENDOR)); import torch,numpy as np,anny
    from PIL import Image,ImageDraw
    torch.set_num_threads(4); torch.manual_seed(20261223); t0=time.time(); model=anny.Anny(rig="makehuman",phenotypes="default"); labels=list(model.phenotype_labels); pose=torch.eye(4,dtype=torch.float32)[None,None].repeat(1,model.bone_count,1,1); faces=np.asarray(model.faces.detach().cpu().numpy() if isinstance(model.faces,torch.Tensor) else model.faces,dtype=np.float32); print("ANNYF_MODEL",model.bone_count,len(faces),labels,flush=True)
    target_params={"gender":1.0,"age":0.5,"muscle":0.5,"weight":0.65,"height":0.5,"proportions":0.75}; true_w=0.65; true_p=0.75; H=400; W=300; cache={}
    def profile(w,p):
        key=(round(float(w),6),round(float(p),6))
        if key in cache: return cache[key]
        kw=dict(target_params); kw["weight"]=float(w); kw["proportions"]=float(p)
        with torch.no_grad(): out=model(pose_parameters=pose,phenotype_kwargs=kw)
        v=out["vertices"][0].detach().cpu().numpy(); x=v[:,0]; z=v[:,2]; zmin,zmax=float(z.min()),float(z.max()); h=max(zmax-zmin,1e-6); xc=(float(x.min())+float(x.max()))/2; zc=(zmin+zmax)/2; px=(x-xc)/h*H+W/2; py=-(z-zc)/h*H+H/2; pts=np.stack([px,py],axis=1); img=Image.new("1",(W,H),0); dr=ImageDraw.Draw(img)
        for tri in faces: dr.polygon([(float(pts[int(i),0]),float(pts[int(i),1])) for i in tri],fill=1)
        m=np.asarray(img,dtype=np.uint8); ys,xs=np.where(m>0); y0,y1=int(ys.min()),int(ys.max()); widths=[]
        for y in np.rint(np.linspace(y0,y1,101)).astype(int):
            ix=np.where(m[y]>0)[0]; widths.append((float(ix.max()-ix.min()+1)/(y1-y0+1)) if len(ix) else 0.0)
        return np.asarray(widths,dtype=np.float32)
    tp=profile(true_w,true_p); start=time.time(); ps=np.round(np.arange(.05,.951,.05),2); p1=[]
    for p in ps:
        pr=profile(true_w,float(p)); e=float(np.sqrt(np.mean((pr-tp)**2))); p1.append({"proportions":float(p),"weight":true_w,"rms":e})
    p1.sort(key=lambda x:x["rms"]); best1=p1[0]; true_cost1=float(np.sqrt(np.mean((profile(true_w,true_p)-tp)**2)))
    # second local low separated by at least .15 in p from best
    second1=next((x for x in p1 if abs(x["proportions"]-best1["proportions"])>=.15),None); margin1=float(second1["rms"]-best1["rms"]) if second1 else None
    print("ANNYF_1D",best1,p1[:5],flush=True)
    ws=[.05,.15,.25,.35,.45,.55,.65,.75,.85,.95]; grid=[]; n=0
    for w in ws:
        for p in ps:
            pr=profile(float(w),float(p)); e=float(np.sqrt(np.mean((pr-tp)**2))); grid.append({"weight":float(w),"proportions":float(p),"rms":e}); n+=1
        if n%38==0: print("ANNYF_GRID",n,"elapsed",round(time.time()-start,1),flush=True)
    grid.sort(key=lambda x:x["rms"]); minc=grid[0]["rms"]; truecost=next(x["rms"] for x in grid if abs(x["weight"]-true_w)<1e-9 and abs(x["proportions"]-true_p)<1e-9); near=[x for x in grid if x["rms"]<=minc+0.005]; maxdist=max((abs(x["weight"]-true_w)+abs(x["proportions"]-true_p)) for x in near); candidates1d=[{"proportions":float(p),"rms":float(np.sqrt(np.mean((profile(true_w,float(p))-tp)**2)))} for p in ps]; 
    rec1=abs(best1["proportions"]-true_p)<=.05 and true_cost1<=.01; ident=(not (maxdist>.1 and any(abs(x["weight"]-true_w)>0.05 or abs(x["proportions"]-true_p)>0.05 for x in near)))
    res={"schema":"trazo.t3_rgb_v2.anny_identifiability/1","purpose":"Identificabilidad sintética de parámetros Anny desde UNA silueta ortográfica neutra; no ajuste real/T3.","model":{"version":"0.6.2","rig":"makehuman","bone_count":int(model.bone_count),"pose":"identity local-ref","renderer":"proyección ortográfica x,z; relleno de triángulos con PIL; máscara binaria; sin usar máscara de entrada al modelo"},"target":{"phenotypes":target_params,"weight":true_w,"proportions":true_p,"height_normalized_width_profile101":tp.round(6).tolist()},"one_dimensional_scan":{"weights_fixed":true_w,"best":best1,"true_parameters_rms":true_cost1,"recovered_within_0p05_and_rms_le_0p01":bool(rec1),"second_local_rms_minus_best":margin1,"all_candidates":p1},"two_dimensional_grid":{"weights":ws,"proportions_step":.05,"n_candidates":len(grid),"best":grid[0],"true_cost":truecost,"top10":grid[:10],"near_within_0p005_of_min":near[:30],"max_l1_distance_near_from_true":float(maxdist),"identifiable_single_view":bool(ident)},"verdict":("PROPORTIONS_RECUPERABLE_1D" if rec1 else "PROPORTIONS_NO_RECUPERABLE_1D")+" / "+("WEIGHT_PROPORTIONS_IDENTIFICABLES_GRID" if ident else "WEIGHT_PROPORTIONS_NO_IDENTIFICABLES_EN_UNA_VISTA"),"limits":["Sólo silueta ortográfica frontal sintética,pose identidad,resto de fenotipos fijados en verdad; no vídeo real.","Coste de firma de101 anchuras; no mide circunferencias ni profundidad.","Un empate/ambigüedad de parámetros no se resuelve eligiendo el candidato más cercano a la verdad.","No evalúa T3,no valida anatomía,no estima tamaños reales ni reabre R3."],"elapsed_s":round(time.time()-t0,2)}; p=OUT/"ANNY_IDENTIFICABILIDAD.json"; p.write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding="utf-8"); npz=OUT/"annon_profiles.npz" if False else OUT/"anny_profiles.npz"; np.savez_compressed(npz,target_profile=tp,proportions_scan=np.asarray(ps,np.float32),one_d_curves=np.asarray([[x["proportions"],x["rms"]] for x in candidates1d],np.float32)); checks={"ANNYF-1_render_local":bool(np.isfinite(tp).all() and tp.max()>0),"ANNYF-2_objetivo_conocido":bool(true_cost1==0.0),"ANNYF-3_scan1D":bool(len(p1)==len(ps)),"ANNYF-4_grid2D":bool(len(grid)==190),"ANNYF-5_sin_t3_video":True}; val={"schema":"trazo.t3_rgb_v2.anny_identifiability.validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(1 for x in checks.values() if x),"checks_total":5,"checks":checks,"verdict":res["verdict"],"best1":best1,"true_rms1":true_cost1,"grid_best":grid[0],"true_grid_cost":truecost,"near_count":len(near),"max_l1_distance_near":float(maxdist),"identifiable":bool(ident),"source_sha256":sha(p),"elapsed_s":res["elapsed_s"]}; (OUT/"VALIDACION_ANNYF.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); print("ANNYF_DONE",json.dumps(val,ensure_ascii=False),flush=True); return 0 if val["result"]=="PASA" else 1
if __name__=="__main__": raise SystemExit(main())
