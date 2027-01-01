"""Automatic dense measurements for a multi-pose nude reference set."""
from pathlib import Path
import json, time
import numpy as np, cv2
from PIL import Image
from rembg import remove, new_session
from rtmlib import Wholebody
import torch
from transformers import AutoImageProcessor, AutoModelForDepthEstimation

ROOT=Path(__file__).resolve().parents[1]; REF=ROOT/'docs/references/elfa_poses'; OUT=ROOT/'docs/media/3d'; BUILD=ROOT/'build'
files=sorted(REF.glob('*.jpg'))
sess=new_session('birefnet-general-lite',providers=['CPUExecutionProvider'])
wb=Wholebody(to_openpose=False,mode='balanced',backend='onnxruntime',device='cpu')
pname='depth-anything/Depth-Anything-V2-Small-hf'; proc=AutoImageProcessor.from_pretrained(pname); dm=AutoModelForDepthEstimation.from_pretrained(pname); dm.eval()
def runs(row):
    out=[]; s=None
    for x,v in enumerate(row):
        if v and s is None:s=x
        if s is not None and (not v or x==len(row)-1):
            e=x-1 if not v else x
            if e-s>=1:out.append((int(s),int(e)))
            s=None
    return out
allout={}
for f in files:
    rid=f.stem; im=Image.open(f).convert('RGB'); W,H=im.size; t=time.time(); mask=np.asarray(remove(im,session=sess,only_mask=True))>128; tm=time.time()-t
    t=time.time(); kp,sc=wb(cv2.imread(str(f))); kp=kp[0]; sc=sc[0]; tp=time.time()-t
    T=torch.no_grad(); inp=proc(images=im,return_tensors='pt'); t=time.time()
    with torch.no_grad(): dep=dm(**inp).predicted_depth.squeeze().cpu().numpy()
    dep=cv2.resize(dep,(W,H),interpolation=cv2.INTER_CUBIC); td=time.time()-t
    v=dep[mask]; lo,hi=np.percentile(v,[5,95]); dn=np.clip((dep-lo)/(hi-lo+1e-9),0,1)
    curves=[]
    for y in range(H):
        rr=runs(mask[y]);
        if rr:curves.append([y,min(a for a,b in rr),max(b for a,b in rr)])
    pts=[]; 
    for i in range(0,23):
        x,y=float(kp[i,0]),float(kp[i,1]); pts.append({'i':i,'x':round(x,1),'y':round(y,1),'score':round(float(sc[i]),3),'in_frame':bool(0<=x<W and 0<=y<H)})
    def bon(i,j):
        ok=pts[i]['in_frame'] and pts[j]['in_frame'] and pts[i]['score']>.3 and pts[j]['score']>.3
        return {'px':round(float(np.linalg.norm(kp[i]-kp[j])),1) if ok else None,'valid':bool(ok)}
    bones={'shoulders':bon(5,6),'hips':bon(11,12),'upper_arm_L':bon(5,7),'upper_arm_R':bon(6,8),'forearm_L':bon(7,9),'forearm_R':bon(8,10),'thigh_L':bon(11,13),'thigh_R':bon(12,14),'shin_L':bon(13,15),'shin_R':bon(14,16),'torso_L':bon(5,11),'torso_R':bon(6,12)}
    # overlay: dim original, cyan contour, keypoints dots
    arr=cv2.imread(str(f)); ov=(arr*0.55).astype(np.uint8); tint=np.zeros_like(arr); tint[mask]=(60,60,60); ov=cv2.addWeighted(ov,.6,tint,.4,0)
    for y in range(0,H,2):
        rr=runs(mask[y]);
        if rr:
            cv2.circle(ov,(rr[0][0],y),1,(255,255,0),-1); cv2.circle(ov,(rr[-1][1],y),1,(255,255,0),-1)
    for p in pts:
        if p['in_frame'] and p['score']>.3:
            cv2.circle(ov,(int(p['x']),int(p['y'])),5,(255,255,255),-1); cv2.circle(ov,(int(p['x']),int(p['y'])),5,(0,0,255),1)
    cv2.imwrite(str(OUT/f'elfa_auto_{rid}.jpg'),ov)
    data={'id':rid,'image':str(f.relative_to(ROOT)).replace('\\','/'),'size':[W,H],'foreground_px':int(mask.sum()),'mask_bbox':[int(np.where(mask)[1].min()),int(np.where(mask)[0].min()),int(np.where(mask)[1].max()),int(np.where(mask)[0].max())],'curves_person':curves,'pose_points_0_22':pts,'bones':bones,'depth':{'mean_on_person':round(float(dn[mask].mean()),3),'p95_on_person':round(float(np.percentile(dn[mask],95)),3)},'timing_s':{'mask':round(tm,1),'pose':round(tp,1),'depth':round(td,1)}}
    allout[rid]=data; print('DONE',rid,'mask',round(tm,1),'pose',round(tp,1),'depth',round(td,1),'fg',int(mask.sum()),'shoulders',bones['shoulders'],'hips',bones['hips'],flush=True)
    (ROOT/'docs/references/elfa_poses_auto.json').write_text(json.dumps(allout,ensure_ascii=False,indent=2),encoding='utf-8')
