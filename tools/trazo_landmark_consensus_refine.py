#!/usr/bin/env python
"""Mejora landmarks RTMW de las 8 poses sin ropa: consenso original/espejo/afín (§67.7),
validación con DOS transformaciones holdout nuevas, y registro de 16 areolas existentes.
No es ground truth anatómica; las propuestas no se aplican a la malla.
Uso: python tools/trazo_landmark_consensus_refine.py
"""
from pathlib import Path
import sys,json,csv,hashlib
from datetime import datetime,timezone
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'tools')); import trazo_fit
SRC=ROOT/'docs/references/landmark_tests/nude_poses_v01'; OUT=ROOT/'docs/references/landmark_tests/nude_poses_v01_refined'; TMP=ROOT/'build/landmark_tests/holdout_v01'; SCORE_MIN=.55
SWAP={0:0, **{k:(k+1 if k%2 else k-1) for k in range(1,23)}}

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()
def pd(det): return {int(p['index']):p for p in det.get('points',[])}
def valid(p): return bool(p and p.get('in_frame',False) and float(p.get('score',0))>=SCORE_MIN)
def main():
 OUT.mkdir(parents=True,exist_ok=True); TMP.mkdir(parents=True,exist_ok=True); now=datetime.now(timezone.utc).isoformat(timespec='seconds')
 summ=json.loads((SRC/'landmark_tests_summary.json').read_text(encoding='utf-8')); raw=json.loads((SRC/'raw_predictions.json').read_text(encoding='utf-8')); rows=list(csv.DictReader((SRC/'landmark_panel_tests.csv').open(encoding='utf-8'))); tol={p['pose']:p['tol_px'] for p in summ['by_panel']}; dims={p['pose']:(p['W'],p['H']) for p in summ['by_panel']}
 base={}
 for r in rows:
  if r['baseline_valid']=='True': base[(r['pose'],int(r['landmark_index']))]=(float(r['baseline_x_px']),float(r['baseline_y_px']))
 agg=json.loads((ROOT/'docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json').read_text(encoding='utf-8')); bylabel={e['label']:e for e in agg['entries']}; poses=list(raw['predictions'].keys()); refined=[]; holdraw={}
 for pose in poses:
  tr=raw['predictions'][pose]; W,H=dims[pose]; T=tol[pose]
  fl=pd(tr['flip_raw_indices']); af=pd(tr['affine'])
  # la matriz estaba en transformed_info, no en predictions
  M=np.array(raw['transformed_info'][pose]['M_affine'],dtype=np.float64); Minv=cv2.invertAffineTransform(M)
  # holdouts nuevos
  e=next(v for k,v in bylabel.items() if k.startswith(pose+'.')); img=cv2.imread(str(ROOT/e['image'])); W0,H0=img.shape[1],img.shape[0]
  MA=cv2.getRotationMatrix2D((W0/2,H0/2),-2.0,0.90); imgA=cv2.warpAffine(img,MA,(W0,H0),borderMode=cv2.BORDER_REPLICATE); pa_file=TMP/f'{pose}_holdoutA.png'; cv2.imwrite(str(pa_file),imgA); dA=trazo_fit.detect_landmarks(pa_file); pA=pd(dA); MinvA=cv2.invertAffineTransform(MA)
  flip=cv2.flip(img,1); MB=cv2.getRotationMatrix2D((W0/2,H0/2),3.0,1.03); imgB=cv2.warpAffine(flip,MB,(W0,H0),borderMode=cv2.BORDER_REPLICATE); pb_file=TMP/f'{pose}_holdoutB.png'; cv2.imwrite(str(pb_file),imgB); dB=trazo_fit.detect_landmarks(pb_file); pB=pd(dB); MinvB=cv2.invertAffineTransform(MB)
  holdraw[pose]={'holdoutA':'rot -2.0 deg scale .90','holdoutB':'hflip + rot +3.0 deg scale 1.03','predA':dA,'predB':dB}
  for i in range(23):
   obs=[]
   if (pose,i) in base: obs.append(('baseline',*base[(pose,i)]))
   fp=fl.get(SWAP[i]);
   if valid(fp):
    fx=W0-1-float(fp['x']); fy=float(fp['y']); obs.append(('flip_ensemble',fx,fy))
   ap=af.get(i)
   if valid(ap):
    q=Minv@np.array([float(ap['x']),float(ap['y']),1.0]); obs.append(('affine_ensemble',float(q[0]),float(q[1])))
   bx,by=base.get((pose,i),(None,None)); bv=(pose,i) in base; pts=np.array([[o[1],o[2]] for o in obs]) if obs else np.zeros((0,2)); status='UNAVAILABLE'; fx=fy=None; inliers=[]
   if len(pts)>=2:
    D=np.linalg.norm(pts[:,None,:]-pts[None,:,:],axis=2); med=int(np.argmin(D.sum(axis=1))); inl=np.where(D[med]<=T)[0]
    if len(inl)>=2:
     fx=float(pts[inl,0].mean()); fy=float(pts[inl,1].mean()); status='CONSENSO' if bv else 'RECUPERADO_PROPUESTO'; inliers=[obs[k][0] for k in inl]
   if status=='UNAVAILABLE' and bv: fx,fy=bx,by; status='SIN_CONSENSO_MANTIENE_BASELINE'
   # holdout mapping
   ha=None; hb=None; ha_valid=hb_valid=False; ea=eb=None
   if valid(pA.get(i)):
    q=MinvA@np.array([float(pA[i]['x']),float(pA[i]['y']),1.0]); ha=(float(q[0]),float(q[1])); ha_valid=True
   if valid(pB.get(SWAP[i])):
    q=MinvB@np.array([float(pB[SWAP[i]]['x']),float(pB[SWAP[i]]['y']),1.0]); hb=(W0-1-float(q[0]),float(q[1])); hb_valid=True
   def hpass(x,y):
    if x is None or not ha_valid or not hb_valid: return False,None,None
    d1=float(np.hypot(ha[0]-x,ha[1]-y)); d2=float(np.hypot(hb[0]-x,hb[1]-y)); return d1<=T and d2<=T,d1,d2
   bpass,bea,beb=hpass(bx,by) if bv else (False,None,None); rpass,rea,reb=hpass(fx,fy) if fx is not None else (False,None,None)
   refined.append({'pose':pose,'landmark_index':i,'name':rows[next(k for k,r in enumerate(rows) if r['pose']==pose and int(r['landmark_index'])==i)]['name'],'tol_px':T,'baseline_valid':bv,'baseline_x_px':bx,'baseline_y_px':by,'consensus_status':status,'inlier_methods':'|'.join(inliers),'n_ensemble_observations':len(obs),'refined_x_px':fx,'refined_y_px':fy,'refined_minus_baseline_px':None if (bx is None or fx is None) else round(float(np.hypot(fx-bx,fy-by)),4),'baseline_holdout_A_error_px':None if bea is None else round(bea,4),'baseline_holdout_B_error_px':None if beb is None else round(beb,4),'baseline_holdout_pass':bpass,'refined_holdout_A_error_px':None if rea is None else round(rea,4),'refined_holdout_B_error_px':None if reb is None else round(reb,4),'refined_holdout_pass':rpass,'holdoutA_valid':ha_valid,'holdoutB_valid':hb_valid})
 cols=list(refined[0]); cols.remove('name'); cols.insert(2,'name');
 with (OUT/'landmark_refined_registry.csv').open('w',newline='',encoding='utf-8') as f:
  wr=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore'); wr.writeheader(); wr.writerows(refined)
 # areolas existentes
 bm=json.loads((ROOT/'docs/references/breast_separation_reference_metrics.json').read_text(encoding='utf-8')); ar=[]
 for pose in poses:
  v=bm['poses'][pose]; cs=v['areola_centers_px']
  for j,p in enumerate(sorted(cs,key=lambda q:q[0])):
   ar.append({'landmark_id':f'AR{len(ar)+1:03d}','pose':pose,'name':'areola_A_menor_x' if j==0 else 'areola_B_mayor_x','x_px':p[0],'y_px':p[1],'source':'docs/references/breast_separation_reference_metrics.json','method':'pink/red Lab a* peaks within chest ROI; approximate areola/nipple centers','confidence':v.get('confidence'),'center_separation_px':v.get('center_separation_px'),'shoulder_joint_px':v.get('shoulder_joint_px'),'status':'REGISTRADO_ANATOMICO_APROXIMADO / NO_TEST_HOLDOUT_RTMW / TARGET_ANATOMICO'})
 with (OUT/'areola_landmarks.csv').open('w',newline='',encoding='utf-8') as f:
  wr=csv.DictWriter(f,fieldnames=list(ar[0])); wr.writeheader(); wr.writerows(ar)
 bvalid=[r for r in refined if r['baseline_valid']]; avail=[r for r in refined if r['refined_x_px'] is not None]; rec=[r for r in refined if r['consensus_status']=='RECUPERADO_PROPUESTO']; cons=[r for r in refined if r['consensus_status']=='CONSENSO']; nocon=[r for r in refined if r['consensus_status']=='SIN_CONSENSO_MANTIENE_BASELINE']; unav=[r for r in refined if r['consensus_status']=='UNAVAILABLE']; hs={}
 for label,group in [('baseline_original',bvalid),('refined_all_available',avail),('refined_consensus_only',cons),('refined_recovered_new',rec),('refined_maintained_sin_consenso',nocon)]:
  fld='baseline_holdout_pass' if label=='baseline_original' else 'refined_holdout_pass'; hp=sum(bool(r[fld]) for r in group); hs[label]={'n':len(group),'holdout_pass':hp,'pass_rate':round(hp/len(group),4) if group else None}
 obpass=sum(bool(r['baseline_holdout_pass']) for r in bvalid); allpass=sum(bool(r['refined_holdout_pass']) for r in avail); base_rate=obpass/len(bvalid); new_rate=allpass/len(avail) if avail else 0
 summary={'schema':'trazo.landmark_consensus_refined/1','generated_at':now,'status':'PROPUESTA_REFINADA / CONSENSO_3_OBSERVACIONES / HOLDOUT_2_NUEVAS / NO_APLICADA_A_MALLA / NO_VERDAD_ANATOMICA','poses':poses,'ensemble':'baseline §67.7 + flip mapped SWAP + affine +2.5deg scale.94; cluster inliers within tol; proposed coordinate=mean inlier cluster; baseline kept if no agreement','holdout_new':'A=rot -2.0deg scale .90; B=hflip + rot +3deg scale1.03; never used for consensus','thresholds':{'score_min':SCORE_MIN,'tol_px_by_pose':tol},'counts':{'total_rtmw_slots':len(refined),'baseline_valid':len(bvalid),'consensus_proposed':len(cons),'recovered_proposed_new':len(rec),'refined_available_total':len(avail),'maintained_sin_consenso':len(nocon),'still_unavailable':len(unav),'areola_landmarks_added':len(ar),'total_landmarks_after_expansion':len(avail)+len(ar)},'holdout_validation':{'baseline_original_on_new_holdouts':{'n':len(bvalid),'pass':obpass,'pass_rate':round(base_rate,4)},'refined_all_available_on_new_holdouts':{'n':len(avail),'pass':allpass,'pass_rate':round(new_rate,4)},'delta_pass_rate_refined_minus_baseline':round(new_rate-base_rate,4),'by_set':hs},'accepted_for_application':False,'decision':'Se reportan tasas reales de holdout. El set refinado solo se aplica a malla si mejora de forma verificable y pasa revisión anatómica; estas propuestas no son verdad anatómica.','limits':['Holdout evalúa ESTABILIDAD geométrica del detector, no exactitud anatómica ground-truth.','Los16 centros de areola son mediciones existentes aproximadas (picos de color) y no se han probado con transformaciones RTMW; no equivalen a landmarks RTMW.','Las observaciones de consenso son las mismas del banco §67.7; el holdout usa2 transforms nuevas para evitar optimismo in-sample.','geometry_changed=false; checkpoint008 intacto; R6/R7 no validados; R7 0/368233; measurement_fit=false.'],'files':{'refined_registry':'docs/references/landmark_tests/nude_poses_v01_refined/landmark_refined_registry.csv','areola_landmarks':'docs/references/landmark_tests/nude_poses_v01_refined/areola_landmarks.csv','holdout_raw_predictions':'docs/references/landmark_tests/nude_poses_v01_refined/holdout_raw_predictions.json','overlay':'docs/references/landmark_tests/nude_poses_v01_refined/landmarks_refined_holdout_overlay.png'},'geometry_changed':False,'r6_validated':False,'r7_applied':0,'measurement_fit':False,'sources_sha256':{'previous_summary':sha(SRC/'landmark_tests_summary.json'),'raw_predictions':sha(SRC/'raw_predictions.json'),'breast_metrics':sha(ROOT/'docs/references/breast_separation_reference_metrics.json')}}
 (OUT/'landmark_refinement_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8'); (OUT/'holdout_raw_predictions.json').write_text(json.dumps(holdraw,ensure_ascii=False),encoding='utf-8')
 # overlay
 tw,th=300,510; sheet=Image.new('RGB',(tw*4,th*2),(20,22,28)); dr=ImageDraw.Draw(sheet); font=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',12)
 for k,pose in enumerate(poses):
  e=next(v for k2,v in bylabel.items() if k2.startswith(pose+'.')); im=Image.open(ROOT/e['image']).convert('RGB'); W0,H0=im.size; im=im.resize((tw,int(H0*tw/W0))); ox=(k%4)*tw; oy=(k//4)*th; sheet.paste(im,(ox,oy+20)); sc=im.height/H0; rr=[r for r in refined if r['pose']==pose]; bp=sum(bool(r['baseline_holdout_pass']) for r in rr); rp=sum(bool(r['refined_holdout_pass']) for r in rr); dr.text((ox+4,oy+3),f'{pose[:2]} base {bp}/{sum(r["baseline_valid"] for r in rr)} ref {rp}/{sum(r["refined_x_px"] is not None for r in rr)}',fill=(230,230,230),font=font)
  for r in rr:
   if r['refined_x_px'] is None: continue
   x=ox+float(r['refined_x_px'])*sc; y=oy+20+float(r['refined_y_px'])*sc; col=(0,220,80) if r['refined_holdout_pass'] else (255,70,70); dr.ellipse((x-2,y-2,x+2,y+2),fill=col)
  dr.text((ox+4,oy+th-14),'verde refinado pasa holdout · rojo no',fill=(190,200,210),font=font)
 sheet.save(OUT/'landmarks_refined_holdout_overlay.png'); print('LANDMARK_CONSENSUS_REFINE_OK',json.dumps(summary['counts'],ensure_ascii=False),json.dumps(summary['holdout_validation'],ensure_ascii=False))
if __name__=='__main__': main()
