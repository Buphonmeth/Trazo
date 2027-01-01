#!/usr/bin/env python
"""Carving por fotograma: interseccion de mascaras frontal/lateral/espalda normalizadas de la MISMA pose; acumula votos."""
from pathlib import Path
import json,cv2,numpy as np
from scipy import ndimage
ROOT=Path(__file__).resolve().parents[1]; S=ROOT/'docs/references/pose_carving'; OUT=S/'carving_sync_v02'; OUT.mkdir(parents=True,exist_ok=True); W,H=1280,720
fr={m['frame']:m for m in json.loads((S/'pose_canonicalizer_matrices.json').read_text())}; la={m['frame']:m for m in json.loads((S/'sideback/lateral_matrices.json').read_text())}; ba={m['frame']:m for m in json.loads((S/'sideback/espalda_matrices.json').read_text())}; common=sorted(set(fr)&set(la)&set(ba)); step=4; xs=np.arange(-220,221,step); ys=xs.copy(); cx=W//2; xp=np.clip(cx+xs,0,W-1); xbp=np.clip(cx-xs,0,W-1); yp=np.clip(cx+ys,0,W-1); votes=np.zeros((H,len(ys),len(xs)),np.uint16); used=0; rows=[]
for fi in common:
 p=ROOT/f'build/video_mask_{fi:03d}.npy';
 if not p.exists(): continue
 m=np.load(p,allow_pickle=False).astype(np.uint8); n,lab,st,ce=cv2.connectedComponentsWithStats(m,8); ids=sorted(range(1,n),key=lambda j:st[j,cv2.CC_STAT_AREA],reverse=True)[:3]; ids=sorted(ids,key=lambda j:ce[j][0]);
 if len(ids)<3: continue
 masks={}
 for k,M in [(0,fr[fi]['matrix2x3']),(1,la[fi]['matrix2x3']),(2,ba[fi]['matrix2x3'])]:
  comp=(lab==ids[k]).astype(np.uint8); masks[k]=cv2.warpAffine(comp,np.array(M,float),(W,H),flags=cv2.INTER_NEAREST,borderValue=0).astype(bool)
 F=masks[0]; Sd=masks[1]; B=masks[2]; occ=F[:,xp][:,None,:]&B[:,xbp][:,None,:]&Sd[:,yp][:,:,None]; votes+=occ.astype(np.uint16); used+=1; rows.append({'frame':fi,'occupied_voxels':int(occ.sum()),'front_px':int(F.sum()),'lateral_px':int(Sd.sum()),'back_px':int(B.sum())})
if used==0: raise SystemExit('SIN_FOTOGRAMAS_CON_TRES_VISTAS')
occ=votes>=max(1,int(np.ceil(used*0.5))); lab,n=ndimage.label(occ); sz=np.bincount(lab.ravel()); sz[0]=0; occ=lab==int(sz.argmax()) if n else occ; zz,yy,xx=np.nonzero(occ); cnt=int(occ.sum()); xs_i=xs[xx]; ys_i=ys[yy]; fp=np.zeros((H,W),bool); bp=np.zeros((H,W),bool); sp=np.zeros((H,W),bool)
for z in np.unique(zz):
 sel=zz==z; xv=xs[xx[sel]]; yv=ys[yy[sel]]
 fp[z,max(0,int(cx+xv.min())):min(W-1,int(cx+xv.max()))+1]=True
 bv=np.sort(cx-xv); bp[z,max(0,int(bv.min())):min(W-1,int(bv.max()))+1]=True
 sp[z,max(0,int(cx+yv.min())):min(W-1,int(cx+yv.max()))+1]=True
def load(p): return cv2.imread(str(p),0)>127
Fc=load(S/'pose_normalized_mask_consensus.png'); Sc=load(S/'sideback/lateral_mask_consensus.png'); Bc=load(S/'sideback/espalda_mask_consensus.png')
def iou(a,b): return round(float((a&b).sum())/max(1,int((a|b).sum())),4)
summary={'schema':'trazo.sync_carving/1','status':'CARVING_POR_TRIPLE_MISMO_FRAME / CRUDO / SIN_MALLA','frames_used':used,'frames_common_matrices':len(common),'vote_threshold_fraction':.5,'occupied_voxels':cnt,'bbox_px':{'x':[int(xs_i.min()),int(xs_i.max())],'depth':[int(ys_i.min()),int(ys_i.max())],'z_rows':[int(zz.min()),int(zz.max())]} if cnt else None,'reprojection_iou_vs_consensus':{'front':iou(fp,Fc),'lateral':iou(sp,Sc),'back':iou(bp,Bc)},'limits':['Usa solo fotogramas con matrices validas en las tres vistas y ocupa voxeles votados>=50% de frames.','No elimina incoherencias de pose de extremidades ni produce malla limpia.','Resultado crudo, no base aprobada; no toca T3 ni R1–R7.'],'geometry_changed':False,'measurement_fit':False}; (OUT/'sync_normalized_carving_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8'); np.savez_compressed(OUT/'sync_normalized_voxel_grid.npz',occ=occ,x_px=xs.astype(np.int16),depth_px=ys.astype(np.int16)); (OUT/'per_frame_voxels.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf-8'); print('SYNC_CARVING_OK',json.dumps(summary,ensure_ascii=False))
