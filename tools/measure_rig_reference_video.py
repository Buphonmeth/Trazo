"""Medición temporal del video de rig/wireframe femenino aportado por Gemini.
Recorre TODOS los fotogramas, clasifica vestido/wireframe, extrae silueta ciano
(perfil 101 bandas, longitud de runs) y guarda contacto/medidas. No modifica el original."""
import cv2, numpy as np, json, hashlib
from pathlib import Path
R=Path(__file__).resolve().parent.parent
VID=R/'docs/references/imagenes/referencia_rig_mujer_gemini_396648.mp4'
OUT=R/'docs/references'; MEDIA=R/'docs/media/3d/rig_ref_gemini'; MEDIA.mkdir(parents=True,exist_ok=True)
cap=cv2.VideoCapture(str(VID)); n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); fps=cap.get(cv2.CAP_PROP_FPS); W=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
frames=[]; profiles=np.zeros((n,101,4),dtype=np.int16); keys={96:'frontal',128:'tres_cuartos',144:'tres_cuartos_2',152:'perfil',168:'espalda_tres_cuartos',184:'espalda'}
thumbs=[]; keyframes=[]
for f in range(n):
 ok,im=cap.read()
 if not ok: break
 b,g,r=[im[:,:,i].astype(np.int16) for i in range(3)]; cyan=((g-r)>35)&((b-r)>35)&(g>80)
 ys,xs=np.where(cyan); cls='wireframe' if f>=61 else 'vestido'; area=int(len(xs))
 rec={'frame':f,'class':cls,'cyan_px':area}
 if f>=61 and len(xs):
  x0,x1,y0,y1=int(xs.min()),int(xs.max()),int(ys.min()),int(ys.max()); rec.update({'bbox':[x0,y0,x1,y1],'visible_height_px':y1-y0+1,'max_width_px':x1-x0+1})
  for k in range(101):
   y=int(round(y0+(y1-y0)*k/100)); row=np.where(cyan[y])[0]
   if len(row)==0: continue
   # intervalos contiguos -> ancho total y run central/longest
   runs=[]; st=int(row[0]); pr=st
   for xx in row[1:]:
    xx=int(xx)
    if xx>pr+1: runs.append((st,pr)); st=xx
    pr=xx
   runs.append((st,pr)); profiles[f,k]=[row.min(),row.max(),row.max()-row.min()+1,len(runs)]
 if f in keys: cv2.imwrite(str(MEDIA/f'key_{f:03d}_{keys[f]}.png'),im); keyframes.append({'frame':f,'view':keys[f],'path':str((MEDIA/f'key_{f:03d}_{keys[f]}.png').relative_to(R)).replace('\\','/')})
 if f%8==0 or f==191:
  t=cv2.resize(im,(320,180)); cv2.putText(t,str(f),(6,24),cv2.FONT_HERSHEY_SIMPLEX,.7,(0,0,255),2); thumbs.append(t)
 frames.append(rec)
cap.release(); cv2.imwrite(str(MEDIA/'contacto_denso_25frames.png'),np.vstack([np.hstack(thumbs[i:i+5]) for i in range(0,len(thumbs),5)])); np.savez_compressed(OUT/'rig_video_wireframe_profiles.npz',frames=np.array([r['frame'] for r in frames]),bands=profiles,channel_names=np.array(['x_min','x_max','width_total','n_runs']))
summary={'source':str(VID.relative_to(R)).replace('\\','/'),'source_sha256':hashlib.sha256(VID.read_bytes()).hexdigest(),'frames':n,'fps':fps,'width':W,'height':H,'duration_s':n/fps,'sampling':'every frame for classification; 101 bandas a lo alto visible para cada frame wireframe; contacto cada 8 + 191','section_transition_frame':61,'sections':{'vestido_triptych':[0,60],'wireframe':[61,191]},'crop_note':'Wireframe visible desde cabeza hasta media pierna/muslos; borde inferior corta piernas. No pies, pantorrillas ni huesos de rig visibles.','keyframes':keyframes,'wireframe_frames':len([r for r in frames if r['class']=='wireframe' and r['cyan_px']>0]),'measures':{'per_frame':'bbox, visible_height, max_width, cyan_px','bands_101':'x_min,x_max,ancho total (extremos) y numero de intervalos cian en 101 alturas normalizadas del bbox visible; los huecos del wireframe hacen que n_runs no sea semantico','not_claimed':['volumen real','peso','glúteos en perfil','piernas inferiores/pies','medidas de rig/huesos','ancho de torso separado de brazos en todos los frames (solo vistas clave con mascara nativa)']},'frames_data':[r for r in frames if r['class']=='wireframe' and r['cyan_px']>0],'read_at':'2026-12-21'}
(OUT/'rig_video_wireframe_measurements.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8'); print('RIG_MEASURED',summary['wireframe_frames'],'wireframe frames; keys',[(k['frame'],k['view']) for k in keyframes]); print('profile shape',profiles.shape)
