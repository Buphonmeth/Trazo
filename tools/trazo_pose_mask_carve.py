#!/usr/bin/env python
"""Normaliza máscaras frontales del tríptico al torso canónico §68. Solo2D; no malla/3D."""
from pathlib import Path
import json,csv,cv2,numpy as np,hashlib
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'docs/references/pose_carving'; Z=np.load(ROOT/'docs/references/pose_gait_metrics/pose_landmarks.npz',allow_pickle=True); xy=Z['xy_px'].astype(float); frames=Z['frames']; mats={m['frame']:m for m in json.loads((OUT/'pose_canonicalizer_matrices.json').read_text())}; W,H=1280,720
acc=np.zeros((H,W),np.float32); cnt=np.zeros((H,W),np.float32); nused=0; rows=[]; masks=[]
for p in sorted((ROOT/'build').glob('video_mask_*.npy')):
 fi=int(p.stem.split('_')[-1]);
 if fi not in mats: rows.append({'frame':fi,'status':'SIN_MATRIZ'}); continue
 m=np.load(p,allow_pickle=False).astype(np.uint8); n,lab,stats,cents=cv2.connectedComponentsWithStats(m,8); mid=((xy[fi,[5,6]].mean(0)+xy[fi,[11,12]].mean(0))/2); xi=int(round(mid[0])); yi=int(round(mid[1])); label=int(lab[min(max(yi,0),H-1),min(max(xi,0),W-1)]) if 0<=yi<H and 0<=xi<W else 0
 if label==0:
  best=min(range(1,n),key=lambda k:float(np.hypot(cents[k][0]-mid[0],cents[k][1]-mid[1]))) if n>1 else 0; label=best
 if label==0: rows.append({'frame':fi,'status':'SIN_COMPONENTE'}); continue
 comp=(lab==label).astype(np.uint8); M=np.array(mats[fi]['matrix2x3'],np.float64); w=cv2.warpAffine(comp,M,(W,H),flags=cv2.INTER_NEAREST,borderValue=0).astype(np.uint8); area=int(w.sum()); rows.append({'frame':fi,'status':'NORMALIZADO' if area>1000 else 'VACIO','area_px':area,'component_area_px':int(comp.sum()),'angle_deg':mats[fi]['angle_deg'],'scale':mats[fi]['scale']});
 if area>1000:
  acc+=w.astype(np.float32); cnt+=w.astype(np.float32); nused+=1; masks.append((fi,w.astype(bool)))
cons=acc>=max(1,nused/2.0); ious={};
for fi,w in masks:
 inter=int((w&cons).sum()); uni=int((w|cons).sum()); ious[fi]=inter/uni if uni else 0
for r in rows:
 if r['frame'] in ious: r['iou_vs_consensus']=round(ious[r['frame']],6)
with (OUT/'pose_normalized_mask_frames.csv').open('w',newline='',encoding='utf-8') as f:
 cols=sorted(set().union(*[set(r) for r in rows])); w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore'); w.writeheader(); w.writerows(rows)
if nused>0:
 cv2.imwrite(str(OUT/'pose_normalized_mask_consensus.png'),(cons.astype(np.uint8)*255)); cv2.imwrite(str(OUT/'pose_normalized_mask_mean.png'),np.clip(acc/max(1.0,float(nused))*255,0,255).astype(np.uint8))
vals=np.array(list(ious.values())); summary={'schema':'trazo.pose_mask_normalization/1','status':'MASCARAS_FRONTALES_NORMALIZADAS_2D / NO_RECONSTRUCCION3D / NO_CARVING_AUN','frames_masks_available':len(list((ROOT/'build').glob('video_mask_*.npy'))),'normalized_frames':int(nused),'unusable_frames':len(rows)-int(nused),'consensus_pixels':int(cons.sum()),'iou_vs_consensus':{'mean':float(vals.mean()) if len(vals) else None,'median':float(np.median(vals)) if len(vals) else None,'min':float(vals.min()) if len(vals) else None,'max':float(vals.max()) if len(vals) else None},'source_pose_matrices':'docs/references/pose_carving/pose_canonicalizer_matrices.json','limits':['Solo máscara frontal aislada por componente; el resto del tríptico se descarta.','Solo normalización de tronco2D; no articula extremidades, no es reconstrucción3D ni carving aún.','Consenso de silueta es mayoría de máscaras; IoU entre frames mide coherencia2D, no verdad anatómica.','No se modifica T3 ni R1–R7; measurement_fit=false.'],'geometry_changed':False,'r6_validated':False,'r7_applied':0,'measurement_fit':False}
(OUT/'pose_mask_normalization_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8'); print('POSE_MASK_NORMALIZATION_OK',json.dumps(summary,ensure_ascii=False))
