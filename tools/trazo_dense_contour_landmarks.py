#!/usr/bin/env python
"""Landmarks adicionales de CONTORNO (2D) entre T3 proyectada (warped TPS §67.5) y
los vértices de borde de la malla anotada 2D giro frontal. No son landmarks internos.
Uso: python tools/trazo_dense_contour_landmarks.py
"""
from pathlib import Path
import json, csv, hashlib
from datetime import datetime, timezone
import numpy as np
import cv2
from PIL import Image
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parents[1]
T3=ROOT/"docs/references/t3_triangle_annotations/checkpoint_008_front"
BASE=ROOT/"docs/references/reference_adaptation/giro_front_t3_v01"; OUT=BASE/"dense_contour"
REF_PANEL="referencia_giro_3vistas.png · p1"
SPACING_PX=6.0; MAX_DIST_PX=10.0

def sha(p):
    h=hashlib.sha256()
    with Path(p).open("rb") as f:
        for b in iter(lambda:f.read(1<<20), b""): h.update(b)
    return h.hexdigest()

def sample_closed_contour(cnt, spacing):
    p=cnt[:,0,:].astype(float)
    if len(p)<8: return np.zeros((0,2))
    q=np.vstack([p,p[0]]); seg=np.linalg.norm(np.diff(q,axis=0),axis=1); s=np.r_[0,np.cumsum(seg)]; per=s[-1]
    if per<12: return np.zeros((0,2))
    n=max(3,int(round(per/spacing))); t=np.linspace(0,per,n,endpoint=False); out=[]
    for x in t:
        j=min(np.searchsorted(s,x,side="right")-1,len(p)-1); f=(x-s[j])/seg[j] if seg[j]>0 else 0; out.append(q[j]+f*(q[j+1]-q[j]))
    return np.array(out)

def main():
    OUT.mkdir(parents=True,exist_ok=True); now=datetime.now(timezone.utc).isoformat(timespec="seconds")
    t3=np.load(T3/"t3_triangle_projection.npz",allow_pickle=False); al=np.load(BASE/"t3_reference_alignment.npz",allow_pickle=False)
    t3xy=np.stack([t3["vertices_px"],t3["vertices_py"]],axis=1).astype(np.float64); warp=al["t3_vertices_ref_tps"].astype(np.float64); pred=al["pred_mask_tps"].astype(np.uint8); H,W=pred.shape
    agg=json.loads((ROOT/"docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json").read_text(encoding="utf-8")); e=next(x for x in agg["entries"] if x["label"]==REF_PANEL)
    ref=np.load(ROOT/e["npz"],allow_pickle=False); rv=ref["vertices_xy"].astype(np.float64); rids=ref["vertex_ids"]; be=ref["boundary_edges"].astype(np.int32); bvidx=np.unique(be.ravel()); bpts=rv[bvidx]; btree=cKDTree(bpts)
    contours,_=cv2.findContours(pred,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); samples=[]
    for ci,c in enumerate(sorted(contours,key=cv2.contourArea,reverse=True)):
        if cv2.contourArea(c)<20: continue
        pts=sample_closed_contour(c,SPACING_PX)
        for p in pts: samples.append({"contour_component":ci,"warped_ref_x_px":float(p[0]),"warped_ref_y_px":float(p[1])})
    xy=np.array([[s["warped_ref_x_px"],s["warped_ref_y_px"]] for s in samples])
    ttree=cKDTree(warp); near_t3=ttree.query(xy)[1]; unique_ti=np.unique(near_t3)
    # Un landmark por vértice T3 real de frontera: el muestreo de contorno sólo identifica qué vértices son de borde.
    uniq=[]
    for ti in unique_ti:
        p=warp[int(ti)]; d,bi=btree.query(p); uniq.append((int(ti),float(d),int(bi),int((near_t3==ti).sum())))
    uniq.sort(key=lambda z:z[1]); used_ref=set(); candidates=[]; accepted=0; norm=len(max(contours,key=cv2.contourArea)); del norm
    for rank,(ti,dist,bi,n_samp) in enumerate(uniq):
        ri=int(bvidx[bi]); rid=str(rids[ri]); tid=str(t3["vertex_ids"][ti]); region='torso_upper' if rv[ri,1]<500 else ('abdomen_pelvis' if rv[ri,1]<650 else 'legs_feet')
        key={'candidate_id':f'CC{rank+1:04d}','t3_vertex_index':ti,'t3_vertex_id':tid,'t3_original_x_px':round(float(t3xy[ti,0]),4),'t3_original_y_px':round(float(t3xy[ti,1]),4),'warped_ref_x_px':round(float(warp[ti,0]),4),'warped_ref_y_px':round(float(warp[ti,1]),4),'contour_samples_near_this_t3_vertex':n_samp,'ref_boundary_vertex_index':ri,'ref_boundary_vertex_id':rid,'ref_boundary_x_px':round(float(rv[ri,0]),4),'ref_boundary_y_px':round(float(rv[ri,1]),4),'distance_px':round(dist,4),'accepted':False,'reject_reason':''}
        if dist>MAX_DIST_PX: key['reject_reason']='distance_gt_threshold'
        elif ri in used_ref: key['reject_reason']='ref_vertex_already_used'
        else:
            used_ref.add(ri); accepted+=1; key['accepted']=True; key['landmark_id']=f'CL{accepted:05d}'; key['confidence']='high' if dist<=4 else ('medium' if dist<=7 else 'low'); key['region_ref']=region
        candidates.append(key)
        if False: pass
    accepted_rows=[c for c in candidates if c['accepted']]
    # guardar CSV candidatos y aceptados
    candcols=['candidate_id','warped_ref_x_px','warped_ref_y_px','t3_vertex_index','t3_vertex_id','t3_original_x_px','t3_original_y_px','contour_samples_near_this_t3_vertex','ref_boundary_vertex_index','ref_boundary_vertex_id','ref_boundary_x_px','ref_boundary_y_px','distance_px','accepted','reject_reason']
    with (OUT/'contour_landmark_candidates.csv').open('w',newline='',encoding='utf-8') as f:
        wr=csv.DictWriter(f,fieldnames=candcols,extrasaction='ignore'); wr.writeheader(); wr.writerows(candidates)
    acccols=['landmark_id','candidate_id','t3_vertex_id','t3_original_x_px','t3_original_y_px','warped_ref_x_px','warped_ref_y_px','ref_boundary_vertex_id','ref_boundary_x_px','ref_boundary_y_px','distance_px','confidence','region_ref']
    with (OUT/'contour_landmarks_registered.csv').open('w',newline='',encoding='utf-8') as f:
        wr=csv.DictWriter(f,fieldnames=acccols,extrasaction='ignore'); wr.writeheader(); wr.writerows(accepted_rows)
    # landmarks internos T3-only (areolas) no se emparejan con la referencia vestida
    r6=json.loads((ROOT/"build/sculpt_sessions/s01/checkpoint_008_r6.json").read_text(encoding='utf-8')); ac=r6.get('areola_centers_px') or r6.get('areola_centers')
    ints=[]
    if ac:
        for nm,p in zip(['areola_izquierda','areola_derecha'],ac): ints.append({'landmark_id':f'TI{len(ints)+1:03d}','name':nm,'t3_render_x_px':p[0],'t3_render_y_px':p[1],'status':'T3_ONLY_NO_EMPAREJADO','reason':'Referencia frontal vestida no muestra areolas de forma verificable; no se inventa homólogo interno.'})
    ints.append({'landmark_id':'TI003','name':'ombigo/anatomical_internal_pending','t3_render_x_px':None,'t3_render_y_px':None,'status':'PENDIENTE','reason':'No hay correspondencias internas del torso/mama derivadas de la malla2D; requiere puntos visibles/validación.'})
    with (OUT/'internal_landmarks_t3_only.csv').open('w',newline='',encoding='utf-8') as f:
        wr=csv.DictWriter(f,fieldnames=list(ints[0])); wr.writeheader(); wr.writerows(ints)
    # overlay de pares aceptados y rechazados
    refpath=ROOT/e["image"]; img=np.array(Image.open(refpath).convert('RGB').resize((W,H))); img=cv2.cvtColor(img,cv2.COLOR_RGB2BGR)
    for c in candidates:
        if c['accepted']:
            p1=(int(round(c['warped_ref_x_px'])),int(round(c['warped_ref_y_px']))); p2=(int(round(c['ref_boundary_x_px'])),int(round(c['ref_boundary_y_px']))); cv2.line(img,p1,p2,(0,255,0),1,cv2.LINE_AA); cv2.circle(img,p2,2,(0,255,0),-1,cv2.LINE_AA)
        elif c['distance_px']<=MAX_DIST_PX:
            p1=(int(round(c['warped_ref_x_px'])),int(round(c['warped_ref_y_px']))); cv2.circle(img,p1,1,(0,120,255),-1)
    cv2.putText(img,f"T3 contour -> ref boundary: {accepted} accepted <= {MAX_DIST_PX}px (green) / conflicts orange",(8,20),cv2.FONT_HERSHEY_SIMPLEX,.42,(0,255,0),1,cv2.LINE_AA)
    cv2.imwrite(str(OUT/'contour_landmarks_overlay.png'),img)
    ds=np.array([c['distance_px'] for c in accepted_rows]) if accepted_rows else np.array([0.0]); reg={}
    for c in accepted_rows: reg[c['region_ref']]=reg.get(c['region_ref'],0)+1
    summary={'schema':'trazo.dense_contour_landmarks/1','generated_at':now,'status':'LANDMARKS_CONTORNO_REGISTRADOS / INTERNOS_SOLO_T3_PENDIENTES','panel':REF_PANEL,'coordinate_space':'IMAGE_2D_PIXEL_REF_287x1024 / T3_ORIGINAL_900x1200','method':{'t3_contour':'máscara pred_mask_tps de la proyección T3 (front-facing warped TPS §67.5), 287×1024','sampling':'contornos externos por longitud de arco, spacing=%.1fpx; se colapsa a un landmark por vértice T3 real de borde'%SPACING_PX,'reference_landmarks':'vértices de borde únicos de la malla2D anotada giro p1 (boundary_edges del NPZ)','match':'KDTree vecino más cercano + asignación greedy uno-a-uno en T3 vertex y reference boundary vertex','max_distance_px':MAX_DIST_PX,'distance_is':'píxeles de imagen de referencia, no mm ni 3D','not_semantic_anatomical_points':True},'counts':{'candidate_unique_t3_boundary_vertices':len(candidates),'raw_contour_samples':len(samples),'accepted_unique':len(accepted_rows),'rejected':len(candidates)-len(accepted_rows),'rejected_breakdown':{r:sum(1 for c in candidates if c['reject_reason']==r) for r in sorted(set(c['reject_reason'] for c in candidates))},'accepted_by_region':reg,'seed_rtmw_pairs_existing':23,'new_total_if_combined':len(accepted_rows)+23},'accepted_distance_px':{'mean':float(ds.mean()),'median':float(np.median(ds)),'p95':float(np.percentile(ds,95)),'max':float(ds.max())},'sources':{'alignment_npz':str((BASE/'t3_reference_alignment.npz').relative_to(ROOT)).replace('\\','/'),'alignment_npz_sha256':sha(BASE/'t3_reference_alignment.npz'),'ref_mesh_npz':str((ROOT/e['npz']).relative_to(ROOT)).replace('\\','/'),'ref_mesh_npz_sha256':sha(ROOT/e['npz'])},'limits':['Son landmarks de CONTORNO 2D, no puntos anatómicos internos ni landmarks3D.','La referencia viste ropa/pelo/tacones; la silueta incluye esos elementos y T3 no. Distancias grandes o puntos dudosos deben filtrarse en el solver.','La confianza es heurística basada solo en distancia (high<=4px,medium<=7px,low<=10px).','No se ha reajustado el TPS ni se ha modificado la malla3D.','Los puntos internos del torso/mama siguen pendientes: areolas T3-only no tienen homólogo verificado en la referencia vestida.'],'files':{'registered':'docs/references/reference_adaptation/giro_front_t3_v01/dense_contour/contour_landmarks_registered.csv','candidates':'docs/references/reference_adaptation/giro_front_t3_v01/dense_contour/contour_landmark_candidates.csv','internal_t3_only':'docs/references/reference_adaptation/giro_front_t3_v01/dense_contour/internal_landmarks_t3_only.csv','overlay':'docs/references/reference_adaptation/giro_front_t3_v01/dense_contour/contour_landmarks_overlay.png'},'geometry_changed':False,'r6_validated':False,'r7_applied':0,'measurement_fit':False,'checkpoint008_sha256':sha(ROOT/'build/sculpt_sessions/s01/checkpoint_008.blend')}
    (OUT/'contour_landmarks_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8'); print('DENSE_CONTOUR_LANDMARKS_OK',json.dumps({'candidates':len(candidates),'accepted':len(accepted_rows),'rejected':len(candidates)-len(accepted_rows),'by_region':reg,'distance_px':summary['accepted_distance_px'],'breakdown':{r:sum(1 for c in candidates if c['reject_reason']==r) for r in sorted(set(c['reject_reason'] for c in candidates))}},ensure_ascii=False))

if __name__=='__main__': main()
