#!/usr/bin/env python
"""Piloto único: TPS regularizado (smoothing ridge) con 23 landmarks RTMW refinados + 241 contorno.
Evalúa grid fijo de λ y decide binariamente; no toca malla. Uso: python tools/trazo_regularized_pilot.py
"""
from pathlib import Path
import json,csv
from datetime import datetime,timezone
import numpy as np,cv2
ROOT=Path(__file__).resolve().parents[1]; T3=ROOT/'docs/references/t3_triangle_annotations/checkpoint_008_front'; AL=ROOT/'docs/references/reference_adaptation/giro_front_t3_v01'; OUT=AL/'regularized_pilot'; LAMBDAS=[1e-6,1e-5,1e-4,1e-3,1e-2,.05,.1,.2,.5,1.,2.,5.,10.,50.]

def fit_tps(src,dst,lam):
 mu=src.mean(axis=0); sc=src.std(); s=(src-mu)/sc; n=len(s); d2=((s[:,None,:]-s[None,:,:])**2).sum(axis=2); K=d2*np.log(d2+1e-12); P=np.column_stack([np.ones(n),s]); L=np.zeros((n+3,n+3)); L[:n,:n]=K+lam*np.eye(n); L[:n,n:]=P; L[n:,:n]=P.T; rhs=np.vstack([dst,np.zeros((3,2))]); sol=np.linalg.solve(L,rhs); return {'w':sol[:n],'poly':sol[n:],'mu':mu,'scale':sc,'src_norm':s}
def apply_tps(pts,model):
 s=(pts-model['mu'])/model['scale']; d2=((s[:,None,:]-model['src_norm'][None,:,:])**2).sum(axis=2); K=d2*np.log(d2+1e-12); return K@model['w']+np.column_stack([np.ones(len(s)),s])@model['poly']
def areas(a): return .5*((a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,2,0]-a[:,0,0])*(a[:,1,1]-a[:,0,1]))
def iou(pred,ref):
 inter=int((pred&ref).sum()); union=int((pred|ref).sum()); return inter/union if union else 0.
def main():
 OUT.mkdir(parents=True,exist_ok=True); now=datetime.now(timezone.utc).isoformat(timespec='seconds'); z=np.load(T3/'t3_triangle_projection.npz',allow_pickle=False); xy=np.stack([z['vertices_px'],z['vertices_py']],axis=1).astype(float); world=z['vertices_world_xyz'].astype(float); tris=z['triangles']; keep=z['triangle_front_facing'].astype(bool)&z['triangle_in_frame'].astype(bool); tk=tris[keep]
 al=np.load(AL/'t3_reference_alignment.npz',allow_pickle=False); src1=al['landmark_src_t3'].astype(float); dst1=al['landmark_dst_ref'].astype(float)
 D=AL/'dense_contour'; rows=[r for r in csv.DictReader((D/'contour_landmarks_registered.csv').open(encoding='utf-8'))]; src2=np.array([[float(r['t3_original_x_px']),float(r['t3_original_y_px'])] for r in rows]); dst2=np.array([[float(r['ref_boundary_x_px']),float(r['ref_boundary_y_px'])] for r in rows]); src=np.vstack([src1,src2]); dst=np.vstack([dst1,dst2]);
 # reference mask from wireframe measurements
 agg=json.loads((ROOT/'docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json').read_text(encoding='utf-8')); e=next(x for x in agg['entries'] if x['label']=='referencia_giro_3vistas.png · p1'); m=json.loads((ROOT/e['json']).read_text(encoding='utf-8')); refmask=cv2.imread(str(ROOT/m['mask']),cv2.IMREAD_GRAYSCALE)>127; H,W=refmask.shape
 A=np.array(json.loads((AL/'alignment_summary.json').read_text(encoding='utf-8'))['warp_model']['affine_t3_to_ref_matrix_3x2'],float); Alin=A[:2]; Ainv=np.linalg.inv(Alin); base=np.column_stack([xy,np.ones(len(xy))])@A
 SX=np.polyfit(world[:,0],xy[:,0],1); SZ=np.polyfit(world[:,2],xy[:,1],1); print('px fit',SX,'py fit',SZ)
 base_area=areas(base[tk]); med=lambda v:float(np.median(v)); p99=lambda v:float(np.percentile(v,99)); results=[]; best=None
 for lam in LAMBDAS:
  model=fit_tps(src,dst,lam); refxy=apply_tps(xy,model); rel=refxy-base; dxr=rel@Ainv; dx=dxr[:,0]/SX[0]; dz=dxr[:,1]/SZ[0]; warp=refxy; d=np.stack([dx,np.zeros(len(dx)),dz],axis=1)
  # raster mask warped triangles
  mask=np.zeros((H,W),np.uint8)
  for tri in tk:
   p=np.round(warp[tri]*8).astype(np.int32); cv2.fillPoly(mask,[p],1,shift=3)
  iou_=iou(mask.astype(bool),refmask); war_area=areas(warp[tk]); ar=np.abs(war_area)/np.abs(base_area); flip=np.sign(war_area)!=np.sign(base_area); ctrl_err=np.linalg.norm(apply_tps(src,model)-dst,axis=1)
  r={'lambda':lam,'iou':iou_,'flips':int(flip.sum()),'area_ratio_median':med(ar),'area_ratio_p99':p99(ar),'area_ratio_min':float(ar.min()),'area_ratio_max':float(ar.max()),'control_residual_median_px':med(ctrl_err),'control_residual_p95_px':p99(ctrl_err),'max_abs_dx_px':float(np.max(np.abs(dx))),'max_abs_dz_px':float(np.max(np.abs(dz))),'delta_world_max_m':float(np.linalg.norm(d,axis=1).max())}; results.append(r)
  ok=(r['flips']==0 and r['iou']>=.6171 and r['area_ratio_median']>=.75 and r['area_ratio_p99']<=2.0)
  r['passes_predeclared'] = bool(ok)
  if ok and best is None: best=(lam,model,r,d)
 with (OUT/'regularized_lambda_grid.csv').open('w',newline='',encoding='utf-8') as f:
  wr=csv.DictWriter(f,fieldnames=list(results[0])); wr.writeheader(); wr.writerows(results)
 chosen=None
 if best is not None: chosen=best[0]; d=best[3]; model=best[1]; rr=best[2]; decision='CANDIDATO_2D_PASA_CRITERIO / LISTO_PARA_APLICAR_SOLO_A_EDITABLES'; np.savez_compressed(OUT/'regularized_field_arrays.npz',delta_world_xyz=d,delta_render_px=dxr,ref_target_xy=apply_tps(xy,model),baseline_affine_ref_xy=base,vertices_px=xy,vertices_world_xyz=world,source_scale_px_per_world=[float(SX[0]),float(SZ[0])],t3_triangles=tk)
 else:
  # no candidate; choose diagnostic best minimal flips then max iou but DO NOT apply
  diag=sorted(results,key=lambda r:(r['flips'],-r['iou']))[0]; decision='RECHAZADO_NINGUN_LAMBDA_CUMPLE_CRITERIOS_PREDECLARADOS / NO_APLICADO'; np.savez_compressed(OUT/'regularized_field_diagnostic_only.npz',vertices_px=xy,vertices_world_xyz=world)
 summary={'schema':'trazo.regularized_pilot_field/1','generated_at':now,'status':decision,'candidate_2d_pass':bool(best is not None),'chosen_lambda':chosen,'grid':results,'diagnostic_best_if_rejected':None if best is not None else diag,'criteria_predeclared':{'flips':0,'iou_min':.6171,'iou_affine':.4195,'area_ratio_median_min':.75,'area_ratio_p99_max':2.0},'controls':{'n':int(len(src)),'rtmw_seeds':len(src1),'contour_landmarks':len(src2)},'mapping_evidencia':{'evaluated_vertices':13380,'evaluated_to_original_unique':13380,'editable_visible_eval_vertices':310,'editable_original_mask_vertices':480,'protected_eval_vertices':13070},'world_projection_fit':{'px_vs_world_x':SX.tolist(),'py_vs_world_z':SZ.tolist()},'application':{'performed':False,'note':'Este script no modifica blend. Si chosen_lambda existe, tools/blender_apply_regularized_t3.py aplicará solo a vértices editables y guardará candidato para medición.'},'geometry_changed':False,'r6_validated':False,'r7_applied':0,'measurement_fit':False}
 (OUT/'regularized_field_choice.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8'); print('REGULARIZED_PILOT_FIELD',json.dumps({'candidate_2d_pass':bool(best is not None),'chosen_lambda':chosen,'status':decision,'best_diag':None if best is not None else diag,'grid_summary':[{k:r[k] for k in ['lambda','iou','flips','area_ratio_median','area_ratio_p99']} for r in results]},ensure_ascii=False))
if __name__=='__main__': main()
