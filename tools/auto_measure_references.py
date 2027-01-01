"""Automatic dense measurements from reference images.

Inputs produced in build/ on 2026-12-21:
  mask_birefnet_<id>.png    BiRefNet person mask
  sam_<id>.npz              SAM2 clothing/hair masks
  pose_<id>.npz             rtmlib Wholebody 133 keypoints + scores
  depth_<id>.npy            Depth Anything V2 Small relative depth (resized)
Outputs:
  docs/references/auto_<id>.json
  docs/media/3d/auto_<id>_overlay.png
"""
import json, numpy as np, cv2
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; BUILD=ROOT/'build'; OUT=ROOT/'docs/media/3d'; REF=ROOT/'docs/references'
IDS={'azul':{'sam_file':'sam_blue.npz','size':(376,815),'image':'docs/references/referencia_azul_vestido.jpg','sam_keys':['dress','hair'],'key_rows':[300,320,345,360,375,398,412,435,460,500,520,540,560,590,630,670,710,750,790]},
     'rosa':{'sam_file':'sam_pink.npz','size':(612,1103),'image':'docs/references/referencia_rosa_combate.jpg','sam_keys':['top','bottoms_harness','boots','boots_right','sleeve_left','sleeve_right','hair'],'key_rows':[250,275,300,313,330,350,370,390,410,430,450,470,490,510,530,560,600,620,660,682,700,728,750]}}

def runs(row):
    out=[]; s=None
    for x,v in enumerate(row):
        if v and s is None: s=x
        if s is not None and (not v or x==len(row)-1):
            e=x-1 if not v else x
            if e-s>=1: out.append((int(s),int(e)))
            s=None
    return out

for rid,cfg in IDS.items():
    W,H=cfg['size']; person=(np.asarray(__import__('PIL.Image').Image.open(BUILD/f'mask_birefnet_{rid}.png').convert('L'))>128)
    sam=np.load(BUILD/cfg['sam_file']); cloth=np.zeros((H,W),bool)
    for k in cfg['sam_keys']: cloth |= sam[k].astype(bool)
    skin=person & ~cloth
    # clean tiny isolated pixels of skin
    n,lab,stats,_=cv2.connectedComponentsWithStats(skin.astype(np.uint8),8)
    keep=np.zeros_like(skin)
    for ci in range(1,n):
        if stats[ci,cv2.CC_STAT_AREA]>=20: keep |= lab==ci
    skin=keep
    # dense silhouette curves: person and skin
    curves_person=[]; curves_skin=[]
    for y in range(H):
        rp=runs(person[y]);
        if rp: curves_person.append([y,int(min(a for a,b in rp)),int(max(b for a,b in rp))])
        rs=runs(skin[y]);
        if rs: curves_skin.append([y,int(min(a for a,b in rs)),int(max(b for a,b in rs))])
    # key row widths (all runs + widest skin run)
    rows=[]
    for y in cfg['key_rows']:
        rp=runs(person[y]); rs=runs(skin[y]);
        rows.append({'y':y,'person_runs':rp,'skin_runs':rs,'person_outer_width':(rp[-1][1]-rp[0][0]+1) if rp else 0,'skin_total_width':sum(b-a+1 for a,b in rs)})
    # pose
    pose=np.load(BUILD/f'pose_{rid}.npz'); kp=pose['keypoints'][0]; sc=pose['scores'][0]
    pose_points=[{'i':int(i),'x':round(float(kp[i,0]),1),'y':round(float(kp[i,1]),1),'score':round(float(sc[i]),3),'in_frame':bool(0<=kp[i,0]<W and 0<=kp[i,1]<H)} for i in range(0,23)]
    def dist(i,j):
        return float(np.linalg.norm(kp[i]-kp[j])) if i<len(kp) and j<len(kp) else None
    pose_lengths={'shoulder_LR_px':dist(5,6),'hip_LR_px':dist(11,12),'upper_arm_L_px':dist(5,7),'upper_arm_R_px':dist(6,8),'forearm_L_px':dist(7,9),'forearm_R_px':dist(8,10),'torso_shoulder_to_hip_L_px':dist(5,11),'torso_shoulder_to_hip_R_px':dist(6,12),'thigh_L_px':dist(11,13),'thigh_R_px':dist(12,14),'shin_L_px':dist(13,15),'shin_R_px':dist(14,16)}
    # depth: higher=closer in our visualization assumption; normalise within person
    dep=np.load(BUILD/f'depth_{rid}.npy'); dep=cv2.resize(dep,(W,H),interpolation=cv2.INTER_CUBIC)
    vals=dep[person]; lo,hi=np.percentile(vals,[5,95]); dn=np.clip((dep-lo)/(hi-lo+1e-9),0,1)
    # region depth summaries from SAM masks: skin minus clothes gives exposed tissue; also deepest person by region rows
    def dstats(mask):
        v=dn[mask]
        return {'mean':round(float(v.mean()),3),'median':round(float(np.median(v)),3),'p95':round(float(np.percentile(v,95)),3)} if len(v) else None
    depth_regions={k:dstats(sam[k].astype(bool)) for k in cfg['sam_keys']}
    depth_regions['skin']=dstats(skin); depth_regions['person']=dstats(person)
    # visualize
    im=cv2.imread(str(ROOT/cfg['image'])); ov=im.copy(); tint=np.zeros_like(ov); tint[person]=(180,180,180); tint[cloth]=(255,120,40); tint[skin]=(80,200,80); ov=cv2.addWeighted(ov,0.55,tint,0.45,0)
    for y in range(H):
        for (a,b) in runs(skin[y]):
            if b-a>2: cv2.circle(ov,(a,y),1,(255,255,0),-1); cv2.circle(ov,(b,y),1,(255,255,0),-1)
    for pt in pose_points:
        if pt['in_frame']:
            cv2.circle(ov,(int(pt['x']),int(pt['y'])),4,(255,255,255),-1); cv2.circle(ov,(int(pt['x']),int(pt['y'])),4,(0,0,255),1)
    cv2.imwrite(str(OUT/f'auto_{rid}_overlay.png'),ov)
    np.save(BUILD/f'skin_{rid}.npy',skin)
    data={'id':rid,'source':cfg['image'],'size':[W,H],'models':{'person':'BiRefNet general-lite (rembg, CPU)','regions':'SAM 2.1 b (Ultralytics) prompt boxes','pose':'rtmlib RTMW/Wholebody (rtmlib 0.0.16)','depth':'Depth Anything V2 Small (transformers, CPU)'},
      'mask_stats':{'person_px':int(person.sum()),'cloth_hair_px':int((cloth&person).sum()),'skin_px':int(skin.sum()),'skin_fraction_of_person':round(float(skin.sum()/max(1,person.sum())),3)},
      'key_rows':rows,'pose_points_0_22':pose_points,'pose_lengths_px':pose_lengths,
      'depth_note':'Depths relativas del modelo; escala interna 5-95 percentil dentro de person = 0..1. No son milimetros. Mayor valor = mas cercano a camara segun el modelo.',
      'depth_regions_mean':depth_regions,'curves_person':curves_person,'curves_skin':curves_skin}
    (REF/f'auto_{rid}.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
    print('AUTO',rid,'person',int(person.sum()),'skin',int(skin.sum()),'frac',data['mask_stats']['skin_fraction_of_person'],'rows',len(rows),'pose shoulders',round(pose_lengths['shoulder_LR_px'],1),'hips',round(pose_lengths['hip_LR_px'],1))
    for r in rows:
        if r['y'] in (300,313,360,390,412,450,500,538,600,660,728,800): print(' ROW',r['y'],'person',r['person_runs'],'skin',r['skin_runs'])
