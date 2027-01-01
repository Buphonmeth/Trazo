#!/usr/bin/env python
"""Carving 3D por interseccion de consenso frontal/lateral/espalda normalizados. Sin malla."""
from pathlib import Path
import json,cv2,numpy as np
from scipy import ndimage
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/'docs/references/pose_carving'; OUT=SRC/'carving_norm_v01'; OUT.mkdir(parents=True,exist_ok=True)
def load(p): return cv2.imread(str(p),cv2.IMREAD_GRAYSCALE)>127
F=load(SRC/'pose_normalized_mask_consensus.png'); S=load(SRC/'sideback/lateral_mask_consensus.png'); B=load(SRC/'sideback/espalda_mask_consensus.png'); H,W=F.shape; step=2; xs=np.arange(-220,221,step); ys=xs.copy(); cx=W//2; xp=np.clip(cx+xs,0,W-1); xbp=np.clip(cx-xs,0,W-1); yp=np.clip(cx+ys,0,W-1); occ=F[:,xp][:,None,:]&B[:,xbp][:,None,:]&S[:,yp][:,:,None]; lab,n=ndimage.label(occ); sizes=np.bincount(lab.ravel()); sizes[0]=0; keep=int(sizes.argmax()) if n>0 else 0; occ=lab==keep if keep else occ; zz,ii,jj=np.nonzero(occ); cnt=int(occ.sum());
def iou(a,b):
 inter=int((a&b).sum()); uni=int((a|b).sum()); return inter/uni if uni else 0.0
fp=np.zeros((H,W),bool); bp=np.zeros((H,W),bool); sp=np.zeros((H,W),bool)
if cnt:
 xs_i=xs[jj]; ys_i=ys[ii]
 # per-row projection
 for k,z in enumerate(np.unique(zz)):
  sel=zz==z; xv=xs_i[sel]; yv=ys_i[sel]
  fp[z,max(0,int(cx+xv.min())):min(W-1,int(cx+xv.max()))+1]=True
  bv=np.sort(cx-xv); bp[z,max(0,int(bv.min())):min(W-1,int(bv.max()))+1]=True
  sp[z,max(0,int(cx+yv.min())):min(W-1,int(cx+yv.max()))+1]=True
summary={'schema':'trazo.normalized_carving_grid/1','status':'REJILLA_VOXEL_NORMALIZADA / VOLUMEN_CRUDO / SIN_MALLA_FINAL','inputs':{'front_consensus_pixels':int(F.sum()),'lateral_consensus_pixels':int(S.sum()),'back_consensus_pixels':int(B.sum())},'grid':{'z_rows':H,'x_px':xs.tolist(),'y_depth_px':ys.tolist(),'step_px':step,'shape':list(occ.shape),'occupied_voxels':cnt},'bbox_px':{'x':[int(xs[jj].min()),int(xs[jj].max())] if cnt else None,'depth':[int(ys[ii].min()),int(ys[ii].max())] if cnt else None,'z_rows':[int(zz.min()),int(zz.max())] if cnt else None},'reprojection_iou':{'front':iou(fp,F),'lateral':iou(sp,S),'back':iou(bp,B)},'limits':['Siluetas consenso de frames validos: frontal60,lateral34,espalda35; frames no usables excluidos.','Carving de silueta normalizada de tronco; no articula extremidades ni detalla concavidades; no es malla ni base aprobada.','Sin marching cubes disponible en este Python; volumen binario crudo guardado para extraccion posterior.'],'geometry_changed':False,'r6_validated':False,'r7_applied':0,'measurement_fit':False}
(OUT/'normalized_voxel_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8'); np.savez_compressed(OUT/'normalized_voxel_grid.npz',occ=occ,x_px=xs.astype(np.int16),depth_px=ys.astype(np.int16)); cv2.imwrite(str(OUT/'reproj_front.png'),fp.astype(np.uint8)*255); cv2.imwrite(str(OUT/'reproj_lateral.png'),sp.astype(np.uint8)*255); cv2.imwrite(str(OUT/'reproj_back.png'),bp.astype(np.uint8)*255); print('NORMALIZED_CARVING_OK',json.dumps({'occupied':cnt,'bbox':summary['bbox_px'],'iou':summary['reprojection_iou']}))
