#!/usr/bin/env python
"""Normalizador pose-consciente para carving multi-vista del video. SOLO 2D: transforma
landmarks torso a pose canonica y registra validez; NO afirma reconstruccion3D ni modifica mallas.
Uso: python tools/trazo_pose_normalize.py"""
from pathlib import Path
import json,csv,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; Z=np.load(ROOT/'docs/references/pose_gait_metrics/pose_landmarks.npz',allow_pickle=True); OUT=ROOT/'docs/references/pose_carving'; OUT.mkdir(parents=True,exist_ok=True)
xy=Z['xy_px'].astype(float); sc=Z['scores'].astype(float); W,H=float(Z['frame_width'][0]),float(Z['frame_height'][0]); frames=Z['frames']; ok=lambda i:bool(np.isfinite(xy[i,[5,6,11,12]]).all() and (sc[i,[5,6,11,12]]>=.10).all())
mid=[]; lens=[]
for i in range(len(frames)):
 if ok(i): mid.append((xy[i,[5,6]].mean(0)+xy[i,[11,12]].mean(0))/2); lens.append(float(np.linalg.norm(xy[i,[11,12]].mean(0)-xy[i,[5,6]].mean(0))))
medlen=float(np.median(lens)) if lens else 1.0; c1=np.array([W/2,0.30*H]); c2=np.array([W/2,0.30*H+0.40*H]); rows=[]; mats=[]
for i in range(len(frames)):
 if ok(i):
  p0=xy[i,[5,6]].mean(0); p1=xy[i,[11,12]].mean(0); v=p1-p0; L=float(np.linalg.norm(v)); ang=float(np.degrees(np.arctan2(v[1],v[0])-np.pi/2)); sca=float((c2-c1)[1]/L) if L>1e-6 else 0.0; # similarity p' = sR p + t via anchor pairs; canonical down direction
  th=np.radians(ang); Rm=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]]); # rotate v toward down
  s=float((c2-c1)[1]/L); A=s*Rm; t=c1-A@p0; # c1 corresponds p0
  status='VALIDO_POSE_TORSO'; mats.append({'frame':int(frames[i]),'matrix2x3':[A[0].tolist()+[float(t[0])],A[1].tolist()+[float(t[1])]],'angle_deg':round(ang,4),'scale':round(s,6),'torso_len_px':round(L,3)})
 else: status='INSUFICIENTE_LANDMARKS_TORSO'; rows.append({'frame':int(frames[i]),'status':'INSUFICIENTE_LANDMARKS_TORSO'})
 if ok(i): rows.append({'frame':int(frames[i]),'status':'VALIDO_POSE_TORSO','torso_len_px':round(L,3),'normalized_torso_len_px':round(float((c2-c1)[1]),3),'scale':round(s,6),'angle_deg':round(ang,4)})
with (OUT/'pose_normalization_frames.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.DictWriter(f,fieldnames=['frame','status','torso_len_px','normalized_torso_len_px','scale','angle_deg']); w.writeheader(); w.writerows(rows)
reg={'schema':'trazo.pose_canonicalizer/1','status':'NORMALIZADOR_POSE_2D_IMPLEMENTADO / NO_RECONSTRUCCION_3D / NO_APLICADO_A_CARVING','method':'RTMW2D hombros5/6 y caderas11/12 por frame; similitud rotacion+escala+traslacion a torso canonico vertical; sin articulacion por extremidades','source':'docs/references/pose_gait_metrics/pose_landmarks.npz','source_sha256':hashlib.sha256((ROOT/'docs/references/pose_gait_metrics/pose_landmarks.npz').read_bytes()).hexdigest(),'frames_total':len(frames),'normalized_valid_frames':sum(r['status']=='VALIDO_POSE_TORSO' for r in rows),'insufficient_frames':sum(r['status']!='VALIDO_POSE_TORSO' for r in rows),'median_torso_len_px':round(medlen,3),'canonical_shoulder_mid_px':c1.tolist(),'canonical_hip_mid_px':c2.tolist(),'limitations':['Solo normaliza troncoposicion rotacion escala; NO articulacion de brazos/piernas, oclusion, textura ni reconstruccion3D.','No es verdad ground-truth; pendiente validar similitud sobre siluetas tras front/side/back y ejecutar carving normalizado.','no modifica mallas ni R1-R7; geometry_changed=false.'],'geometry_changed':False,'r6_validated':False,'r7_applied':0,'measurement_fit':False}
(OUT/'pose_canonicalizer_registry.json').write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8'); (OUT/'pose_canonicalizer_matrices.json').write_text(json.dumps(mats),encoding='utf-8'); print('POSE_CANONICALIZER_OK',reg['normalized_valid_frames'],reg['insufficient_frames'])
