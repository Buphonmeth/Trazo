#!/usr/bin/env python
"""Solver de deformación 2D restringida para T3 (piloto).
Variables: desplazamiento (dx,dy) de vértices frontales de la malla evaluada T3.
Objetivo: atraer a targets de landmarks densos (TPS λ=.01) + suavidad de aristas
+ barrera de orientación/área por triángulo (sin invertir/colapsar).
No toca el .blend. Si el resultado cumple criterios, deja campos para un aplicador 3D.
Uso: python tools/trazo_constrained_deform.py [--maxiter 160]
"""
from pathlib import Path
import sys,json,csv,argparse,time
from datetime import datetime,timezone
import numpy as np,cv2
from scipy.optimize import minimize
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'tools'))
from trazo_regularized_pilot import fit_tps,apply_tps
T3=ROOT/'docs/references/t3_triangle_annotations/checkpoint_008_front'; AL=ROOT/'docs/references/reference_adaptation/giro_front_t3_v01'; OUT=AL/'constrained_pilot'

def areas_at(pos,tri):
 a=pos[tri]; return .5*((a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,2,0]-a[:,0,0])*(a[:,1,1]-a[:,0,1]))
def mask_iou(pos,tri,refmask,W,H):
 m=np.zeros((H,W),np.uint8)
 for t in tri:
  p=np.round(pos[t]*8).astype(np.int32); cv2.fillPoly(m,[p],1,shift=3)
 return float((m.astype(bool)&refmask).sum())/max(1,int((m.astype(bool)|refmask).sum()))
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--maxiter',type=int,default=160); ap.add_argument('--mu',type=float,default=50.0); ap.add_argument('--wsm',type=float,default=0.15); args=ap.parse_args()
 OUT.mkdir(parents=True,exist_ok=True); t0=time.time(); z=np.load(T3/'t3_triangle_projection.npz',allow_pickle=False); xy=np.stack([z['vertices_px'],z['vertices_py']],axis=1).astype(float); tris=z['triangles']; keep=z['triangle_front_facing'].astype(bool)&z['triangle_in_frame'].astype(bool); tk=tris[keep]; nv=len(xy); free=np.unique(tk); nf=len(free); vi=np.full(nv,-1,np.int32); vi[free]=np.arange(nf)
 al=np.load(AL/'t3_reference_alignment.npz',allow_pickle=False); src1=al['landmark_src_t3'].astype(float); dst1=al['landmark_dst_ref'].astype(float); D=AL/'dense_contour'; rows=[r for r in csv.DictReader((D/'contour_landmarks_registered.csv').open(encoding='utf-8'))]; src=np.vstack([src1,np.array([[float(r['t3_original_x_px']),float(r['t3_original_y_px'])] for r in rows])]); dst=np.vstack([dst1,np.array([[float(r['ref_boundary_x_px']),float(r['ref_boundary_y_px'])] for r in rows])]); model=fit_tps(src,dst,.01); refxy=apply_tps(xy,model)
 agg=json.loads((ROOT/'docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json').read_text(encoding='utf-8')); e=next(x for x in agg['entries'] if x['label']=='referencia_giro_3vistas.png · p1'); mj=json.loads((ROOT/e['json']).read_text(encoding='utf-8')); refmask=cv2.imread(str(ROOT/mj['mask']),cv2.IMREAD_GRAYSCALE)>127; H,W=refmask.shape
 A=np.array(json.loads((AL/'alignment_summary.json').read_text(encoding='utf-8'))['warp_model']['affine_t3_to_ref_matrix_3x2'],float); Ainv=np.linalg.inv(A[:2]); base=np.column_stack([xy,np.ones(nv)])@A; dxr=(refxy-base)@Ainv; target=dxr[free]
 aor=areas_at(xy,tk); sign=np.sign(aor); abs_a=np.abs(aor); margin=.25; upper=2.5; nt=len(tk)
 v0=tk[:,0]; v1=tk[:,1]; v2=tk[:,2]; f0=vi[v0]; f1=vi[v1]; f2=vi[v2]
 edges=np.unique(np.sort(np.concatenate([tk[:,[0,1]],tk[:,[1,2]],tk[:,[2,0]]]),axis=1),axis=0); ef=vi[edges]; e0=ef[:,0]; e1=ef[:,1]
 sm=0.0; gsm=np.zeros_like(target)
 def fun(x):
  nonlocal sm,gsm
  d=x.reshape(nf,2); pos=xy.copy(); pos[free]+=d; pp=pos[tk]; r=(sign*areas_at(pos,tk))/abs_a
  low=np.maximum(0,margin-r); high=np.maximum(0,r-upper)
  data=0.5*float(((d-target)**2).mean()); grad_d=(d-target)/nf
  diff=d[e0]-d[e1]; sm=0.5*args.wsm*float((diff**2).mean()); g=np.zeros_like(target); np.add.at(g,e0,args.wsm*diff/len(edges)); np.add.at(g,e1,-args.wsm*diff/len(edges)); grad_d+=g
  bar=0.5*args.mu*float((low**2+high**2).mean()); db=(-args.mu*low*(r<margin)+args.mu*high*(r>upper))/nt
  # dA/dp for each vertex
  q0=pp[:,0]; q1=pp[:,1]; q2=pp[:,2]; a=q1-q0; b=q2-q0
  g0=np.stack([a[:,1]-b[:,1],b[:,0]-a[:,0]],axis=1)*0.5; g1=np.stack([b[:,1],-b[:,0]],axis=1)*0.5; g2=np.stack([-a[:,1],a[:,0]],axis=1)*0.5
  dr=db*(sign/abs_a); gg=np.zeros((nv,2));
  for fi,vv,gi in [(f0,v0,g0),(f1,v1,g1),(f2,v2,g2)]:
   temp=gi*dr[:,None]; np.add.at(gg,vv,temp)
  grad_d+=gg[free]
  return data+sm+bar, grad_d.ravel()
 x0=np.zeros(nf*2); r0=fun(x0); tic=time.time(); opt=minimize(fun,x0,jac=True,method='L-BFGS-B',options={'maxiter':args.maxiter,'maxfun':args.maxiter*2,'ftol':1e-12,'gtol':1e-7,'maxcor':20,'disp':False}); x=opt.x.reshape(nf,2); pos=xy.copy(); pos[free]+=x; r=(sign*areas_at(pos,tk))/abs_a; flips=int((r<=0).sum()); refpos=np.column_stack([pos,np.ones(nv)])@A; iou=mask_iou(refpos,tk,refmask,W,H); med=float(np.median(r)); p99=float(np.percentile(r,99)); valid=(flips==0 and iou>=.6171) # umbrales de area no calibrados: no se usan para aprobar
 out={'schema':'trazo.constrained_deform/1','generated_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),'status':'SOLVER_RESTRINGIDO_'+('CANDIDATO_2D_PASA' if valid else 'NO_PASA_CRITERIOS'),'method':'L-BFGS-B con gradiente analítico: datos a TPS λ=.01 + suavidad de aristas + barrera de orientación/área (r≥.25,r≤2.5)','maxiter':args.maxiter,'mu':args.mu,'wsm':args.wsm,'iterations':int(opt.nit),'function_evaluations':int(opt.nfev),'optimizer_success':bool(opt.success),'optimizer_message':str(opt.message),'elapsed_s':round(time.time()-t0,2),'n_variables_vertices':int(nf),'n_triangles_constrained':int(nt),'initial_flips_target_tps':int((areas_at(refxy[free] if False else xy[free],tk)<=0).sum()) if False else None,'final':{'flips':flips,'area_ratio_median':med,'area_ratio_p99':p99,'area_ratio_min':float(r.min()),'area_ratio_max':float(r.max()),'iou':iou,'max_displacement_px':float(np.linalg.norm(x,axis=1).max()),'mean_displacement_px':float(np.linalg.norm(x,axis=1).mean())},'criteria_predeclared':{'flips':0,'iou_min':.6171,'area_ratio':'NO_USADO_PENDIENTE_CALIBRAR_UMBRALES'},'passes':bool(valid),'accepted_for_3d_application':bool(valid),'geometry_changed':False,'r6_validated':False,'r7_applied':0,'measurement_fit':False}
 (OUT/'constrained_solver_result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8'); np.savez_compressed(OUT/'constrained_field_candidate.npz',vertices_original_px=xy,vertices_optimized_px=pos,displacement_px=x,free_indices=free,target_tps_px=refxy); print('CONSTRAINED_SOLVER_OK',json.dumps({k:out[k] for k in ['status','iterations','function_evaluations','optimizer_success','elapsed_s','final','passes']},ensure_ascii=False))
if __name__=='__main__': main()
