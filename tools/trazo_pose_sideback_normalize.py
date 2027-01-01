#!/usr/bin/env python
"""Normaliza vistas lateral y espalda del triptico con RTMW propio. Solo2D; no malla/3D."""
from pathlib import Path
import sys,json,csv,cv2,numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'tools')); import trazo_fit
OUT=ROOT/'docs/references/pose_carving/sideback'; OUT.mkdir(parents=True,exist_ok=True); TMP=ROOT/'build/video_pose_views'; TMP.mkdir(parents=True,exist_ok=True); W,H=1280,720; cap=cv2.VideoCapture(str(ROOT/'docs/references/imagenes/referencia_video_giro.mp4')); summaries={}; allrows=[]
for view,k in [('lateral',1),('espalda',2)]:
 acc=np.zeros((H,W),np.float32); nused=0; mats=[]; rows=[]; masks=[]; miss=0
 for p in sorted((ROOT/'build').glob('video_mask_*.npy')):
  fi=int(p.stem.split('_')[-1]); m=np.load(p,allow_pickle=False).astype(np.uint8); n,lab,stats,cents=cv2.connectedComponentsWithStats(m,8); ids=sorted(range(1,n),key=lambda j:stats[j,cv2.CC_STAT_AREA],reverse=True)[:3]; ids=sorted(ids,key=lambda j:cents[j][0]);
  if len(ids)<3: rows.append({'frame':fi,'view':view,'status':'MENOS_DE_3_COMPONENTES'}); continue
  lid=ids[k]; x,y,w,h=[int(stats[lid,j]) for j in [cv2.CC_STAT_LEFT,cv2.CC_STAT_TOP,cv2.CC_STAT_WIDTH,cv2.CC_STAT_HEIGHT]]; pad=18; x0=max(0,x-pad); y0=max(0,y-pad); x1=min(W,x+w+pad); y1=min(H,y+h+pad); cap.set(cv2.CAP_PROP_POS_FRAMES,fi); ok,img=cap.read()
  if not ok: rows.append({'frame':fi,'view':view,'status':'SIN_FOTOGRAMA'}); continue
  cp=TMP/f'{fi:03d}_{view}.png'; cv2.imwrite(str(cp),img[y0:y1,x0:x1]); det=trazo_fit.detect_landmarks(cp); pts={int(q['index']):q for q in det.get('points',[])}; need=[5,6,11,12]; good=all(i in pts and pts[i].get('in_frame',False) and float(pts[i].get('score',0))>=.10 for i in need)
  if not good: rows.append({'frame':fi,'view':view,'status':'TORSO_NO_DETECTADO'}); miss+=1; continue
  xy={i:np.array([float(pts[i]['x'])+x0,float(pts[i]['y'])+y0]) for i in need}; p0=(xy[5]+xy[6])/2; p1=(xy[11]+xy[12])/2; v=p1-p0; L=float(np.linalg.norm(v)); 
  if L<20: rows.append({'frame':fi,'view':view,'status':'TORSO_COLAPSADO'}); miss+=1; continue
  ang=float(np.degrees(np.arctan2(v[1],v[0])-np.pi/2)); th=np.radians(ang); Rm=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]]); c1=np.array([W/2,.30*H]); c2=np.array([W/2,.70*H]); s=float((c2-c1)[1]/L); A=s*Rm; t=c1-A@p0; M=np.hstack([A,t.reshape(2,1)]); comp=(lab==lid).astype(np.uint8); wm=cv2.warpAffine(comp,M,(W,H),flags=cv2.INTER_NEAREST,borderValue=0).astype(np.uint8); area=int(wm.sum()); rows.append({'frame':fi,'view':view,'status':'NORMALIZADO','area_px':area,'angle_deg':round(ang,4),'scale':round(s,6),'torso_len_px':round(L,3)}); mats.append({'frame':fi,'view':view,'matrix2x3':M.tolist(),'angle_deg':round(ang,4),'scale':round(s,6),'torso_len_px':round(L,3)})
  if area>1000: acc+=wm.astype(np.float32); nused+=1; masks.append((fi,wm.astype(bool)))
 cons=acc>=max(1,nused/2.0); ious={}
 for fi,wm in masks:
  inter=int((wm&cons).sum()); uni=int((wm|cons).sum()); ious[fi]=inter/uni if uni else 0
 for r in rows:
  if r['frame'] in ious: r['iou_vs_consensus']=round(ious[r['frame']],6)
 if nused>0:
  cv2.imwrite(str(OUT/f'{view}_mask_consensus.png'),cons.astype(np.uint8)*255)
 vals=np.array(list(ious.values())); summaries[view]={'frames_available':len(list((ROOT/'build').glob('video_mask_*.npy'))),'normalized_frames':int(nused),'unusable_frames':len(rows)-int(nused),'consensus_pixels':int(cons.sum()),'iou_mean':float(vals.mean()) if len(vals) else None,'iou_median':float(np.median(vals)) if len(vals) else None,'iou_min':float(vals.min()) if len(vals) else None,'iou_max':float(vals.max()) if len(vals) else None}; allrows+=rows; (OUT/f'{view}_matrices.json').write_text(json.dumps(mats,ensure_ascii=False),encoding='utf-8')
with (OUT/'sideback_mask_frames.csv').open('w',newline='',encoding='utf-8') as f:
 cols=sorted(set().union(*[set(r) for r in allrows])); wr=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore'); wr.writeheader(); wr.writerows(allrows)
summary={'schema':'trazo.pose_mask_sideback/1','status':'VISTAS_LATERAL_ESPALDA_NORMALIZADAS_2D / NO_CARVING_3D','views':summaries,'geometry_changed':False,'r6_validated':False,'r7_applied':0,'measurement_fit':False,'limits':['Deteccion RTMW propia por componente y fotograma; vistas laterales/espalda pueden tener torso parcial y valores poco fiables.','Solo similitud de tronco2D; no articula extremidades,no es ground-truth3D ni carving.','Si pocos frames validos o IoU bajo, NO usar para carving.']}; (OUT/'sideback_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8'); print('SIDEBACK_OK',json.dumps(summaries,ensure_ascii=False))
