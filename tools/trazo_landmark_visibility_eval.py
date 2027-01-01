#!/usr/bin/env python
"""Reevaluación visibility-aware de landmarks en las 8 poses sin ropa.
Un punto baseline válido que bajo la transformación cae fuera de imagen o máscara
NO se exige al detector: se marca NOT_EVALUABLE_ENCUADRE y no cuenta como FAIL.
Lee raw predictions guardados; no ejecuta RTMW de nuevo. No es ground truth anatómica.
Uso: python tools/trazo_landmark_visibility_eval.py
"""
from pathlib import Path
import json,csv
from datetime import datetime,timezone
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/'docs/references/landmark_tests/nude_poses_v01'; REF=ROOT/'docs/references/landmark_tests/nude_poses_v01_refined'; OUT=ROOT/'docs/references/landmark_tests/nude_poses_v01_visibility_v02'; SCORE_MIN=.55
SWAP={0:0, **{k:(k+1 if k%2 else k-1) for k in range(1,23)}}

def pd(det): return {int(p['index']):p for p in det.get('points',[])}
def pred_valid(p): return bool(p and p.get('in_frame',False) and float(p.get('score',0))>=SCORE_MIN)
def inside_mask(mask,x,y):
 if mask is None: return True
 xi=int(round(x)); yi=int(round(y)); return 0<=xi<mask.shape[1] and 0<=yi<mask.shape[0] and bool(mask[yi,xi])
def xform(M,p):
 q=M@np.array([float(p[0]),float(p[1]),1.0]); return (float(q[0]),float(q[1]))
def main():
 OUT.mkdir(parents=True,exist_ok=True); now=datetime.now(timezone.utc).isoformat(timespec='seconds')
 summ=json.loads((SRC/'landmark_tests_summary.json').read_text(encoding='utf-8')); raw=json.loads((SRC/'raw_predictions.json').read_text(encoding='utf-8')); oldrows=list(csv.DictReader((SRC/'landmark_panel_tests.csv').open(encoding='utf-8'))); old={(r['pose'],int(r['landmark_index'])):r for r in oldrows}; tol={p['pose']:p['tol_px'] for p in summ['by_panel']}; dims={p['pose']:(p['W'],p['H']) for p in summ['by_panel']}
 refined={}
 for r in csv.DictReader((REF/'landmark_refined_registry.csv').open(encoding='utf-8')): refined[(r['pose'],int(r['landmark_index']))]=r
 hold=json.loads((REF/'holdout_raw_predictions.json').read_text(encoding='utf-8')); agg=json.loads((ROOT/'docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json').read_text(encoding='utf-8')); bylabel={e['label']:e for e in agg['entries']}
 poses=sorted(set(r['pose'] for r in oldrows)); stress=[]; hold_rows=[]; panel_stats=[]; sums={'old':{'PASS':0,'FAIL':0,'UNAVAILABLE':0},'new':{'PASS':0,'FAIL':0,'UNAVAILABLE':0,'NOT_EVALUABLE_ENCUADRE':0}}
 for pose in poses:
  e=next(v for k,v in bylabel.items() if k.startswith(pose+'.')); sj=json.loads((ROOT/e['sparse_json']).read_text(encoding='utf-8')); mask=cv2.imread(str(ROOT/sj['mask']),cv2.IMREAD_GRAYSCALE)>127 if sj.get('mask') and (ROOT/sj['mask']).is_file() else None; W,H=dims[pose]; T=tol[pose]
  Mflip=np.array([[-1,0,W-1],[0,1,0]],float); Maff=np.array(raw['transformed_info'][pose]['M_affine'],float); Minv=cv2.invertAffineTransform(Maff); flmask=cv2.flip(mask.astype(np.uint8),1)>0 if mask is not None else None; affmask=cv2.warpAffine(mask.astype(np.uint8),Maff,(W,H),flags=cv2.INTER_NEAREST)>0 if mask is not None else None
  MA=cv2.getRotationMatrix2D((W/2.0,H/2.0),-2.0,.90); MB=cv2.getRotationMatrix2D((W/2.0,H/2.0),3.0,1.03); MinvA=cv2.invertAffineTransform(MA); MinvB=cv2.invertAffineTransform(MB)
  if mask is not None:
   maskA=cv2.warpAffine(cv2.flip(mask.astype(np.uint8),0)*0+mask.astype(np.uint8),MA,(W,H),flags=cv2.INTER_NEAREST)>0; maskB=cv2.warpAffine(cv2.flip(mask.astype(np.uint8),1),MB,(W,H),flags=cv2.INTER_NEAREST)>0
  else: maskA=maskB=None
  pf=pd(raw['predictions'][pose]['flip_raw_indices']); paf=pd(raw['predictions'][pose]['affine']); pA=pd(hold[pose]['predA']); pB=pd(hold[pose]['predB']); pcount={}
  for i in range(23):
   key=(pose,i); r=old[key]; bv=r['baseline_valid']=='True'; bx=float(r['baseline_x_px']) if bv else None; byv=float(r['baseline_y_px']) if bv else None; refr=refined.get(key,{})
   # --- tests originales: flip + affine ---
   tests={}
   if bv:
    # flip expected: original point maps to mirrored image
    fpos=(W-1-bx,byv); fapp=inside_mask(flmask,*fpos); pred=pf.get(SWAP[i]); fv=pred_valid(pred); fm=(W-1-float(pred['x']),float(pred['y'])) if fv else None; ferr=float(np.hypot(fm[0]-bx,fm[1]-byv)) if fm else None
    if not fapp: fst='NOT_EVALUABLE_ENCUADRE'
    elif not fv: fst='FAIL_SIN_PREDICCION'
    elif ferr>T: fst='FAIL_ERROR'
    else: fst='PASS'
    apos=xform(Maff,(bx,byv)); aapp=inside_mask(affmask,*apos); pred=paf.get(i); av=pred_valid(pred); am=xform(Minv,(pred['x'],pred['y'])) if av else None; aerr=float(np.hypot(am[0]-bx,am[1]-byv)) if am else None
    if not aapp: ast='NOT_EVALUABLE_ENCUADRE'
    elif not av: ast='FAIL_SIN_PREDICCION'
    elif aerr>T: ast='FAIL_ERROR'
    else: ast='PASS'
    vals=[fst,ast]; applicable=[v for v in vals if v!='NOT_EVALUABLE_ENCUADRE']; newst='PASS' if applicable and all(v=='PASS' for v in applicable) else ('FAIL' if applicable else 'NOT_EVALUABLE_ENCUADRE')
   else: fapp=aapp=False; fst=ast=''; fv=av=False; ferr=aerr=None; newst='UNAVAILABLE'
   sums['old'][r['status']]+=1; sums['new'][newst]+=1
   stress.append({'pose':pose,'landmark_index':i,'name':r['name'],'baseline_valid':bv,'old_status':r['status'],'new_status':newst,'baseline_x_px':bx,'baseline_y_px':byv,'tol_px':T,'flip_expected_visible':bool(fapp),'flip_status':fst,'flip_error_px':None if ferr is None else round(ferr,4),'affine_expected_visible':bool(aapp),'affine_status':ast,'affine_error_px':None if aerr is None else round(aerr,4)})
   # --- holdout A/B ---
   hres={'pose':pose,'landmark_index':i,'name':r['name'],'consensus_status':refr.get('consensus_status',''),'baseline_valid':bv,'baseline_x_px':bx,'baseline_y_px':byv,'refined_x_px':None,'refined_y_px':None}
   if bv:
    Apos=xform(MA,(bx,byv)); Bpos=xform(MB,(W-1-bx,byv)); Aapp=inside_mask(maskA,*Apos); Bapp=inside_mask(maskB,*Bpos)
    def eval_at(qx,qy):
     out={}
     # A
     pred=pA.get(i); v=pred_valid(pred); m=xform(MinvA,(pred['x'],pred['y'])) if v else None; err=float(np.hypot(m[0]-qx,m[1]-qy)) if m else None
     out['A_status']='NOT_EVALUABLE_ENCUADRE' if not Aapp else ('FAIL_SIN_PREDICCION' if not v else ('FAIL_ERROR' if err>T else 'PASS')); out['A_error_px']=err
     pred=pB.get(SWAP[i]); v=pred_valid(pred); q=xform(MinvB,(pred['x'],pred['y'])) if v else None; m=(W-1-q[0],q[1]) if q else None; err=float(np.hypot(m[0]-qx,m[1]-qy)) if m else None
     out['B_status']='NOT_EVALUABLE_ENCUADRE' if not Bapp else ('FAIL_SIN_PREDICCION' if not v else ('FAIL_ERROR' if err>T else 'PASS')); out['B_error_px']=err
     ap=[out['A_status'],out['B_status']]; appl=[z for z in ap if z!='NOT_EVALUABLE_ENCUADRE']; st='PASS' if appl and all(z=='PASS' for z in appl) else ('FAIL' if appl else 'NOT_EVALUABLE_ENCUADRE'); return st,out
    bst,bo=eval_at(bx,byv); hres.update({'baseline_A_expected_visible':bool(Aapp),'baseline_B_expected_visible':bool(Bapp),'baseline_A_status':bo['A_status'],'baseline_A_error_px':None if bo['A_error_px'] is None else round(bo['A_error_px'],4),'baseline_B_status':bo['B_status'],'baseline_B_error_px':None if bo['B_error_px'] is None else round(bo['B_error_px'],4),'baseline_vis_status':bst})
    rv=refr.get('refined_x_px','');
    if rv not in ('',None):
     rx=float(refr['refined_x_px']); ry=float(refr['refined_y_px']); rst,ro=eval_at(rx,ry); hres.update({'refined_x_px':rx,'refined_y_px':ry,'refined_A_status':ro['A_status'],'refined_A_error_px':None if ro['A_error_px'] is None else round(ro['A_error_px'],4),'refined_B_status':ro['B_status'],'refined_B_error_px':None if ro['B_error_px'] is None else round(ro['B_error_px'],4),'refined_vis_status':rst})
    else: hres.update({'baseline_vis_status':'UNAVAILABLE','refined_vis_status':'UNAVAILABLE'})
   else: hres.update({'baseline_vis_status':'UNAVAILABLE','refined_vis_status':'UNAVAILABLE'})
   hold_rows.append(hres)
  bal=[x for x in stress if x['pose']==pose and x['baseline_valid']]; hp=[x for x in hold_rows if x['pose']==pose and x['baseline_valid']]; panel_stats.append({'pose':pose,'tol_px':T,'baseline_valid':len(bal),'old_PASS':sum(x['old_status']=='PASS' for x in bal),'old_FAIL':sum(x['old_status']=='FAIL' for x in bal),'new_PASS':sum(x['new_status']=='PASS' for x in bal),'new_FAIL':sum(x['new_status']=='FAIL' for x in bal),'new_NOT_EVALUABLE':sum(x['new_status']=='NOT_EVALUABLE_ENCUADRE' for x in bal),'holdout_baseline_PASS':sum(x.get('baseline_vis_status')=='PASS' for x in hp),'holdout_refined_PASS':sum(x.get('refined_vis_status')=='PASS' for x in hp),'holdout_baseline_FAIL':sum(x.get('baseline_vis_status')=='FAIL' for x in hp),'holdout_refined_FAIL':sum(x.get('refined_vis_status')=='FAIL' for x in hp),'holdout_NOT_EVALUABLE':sum(x.get('baseline_vis_status')=='NOT_EVALUABLE_ENCUADRE' for x in hp)})
 # specs csv
 with (OUT/'landmark_visibility_stress.csv').open('w',newline='',encoding='utf-8') as f:
  wr=csv.DictWriter(f,fieldnames=list(stress[0])); wr.writeheader(); wr.writerows(stress)
 with (OUT/'landmark_visibility_holdout.csv').open('w',newline='',encoding='utf-8') as f:
  cols=sorted(set().union(*[set(r.keys()) for r in hold_rows])); wr=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore'); wr.writeheader(); wr.writerows(hold_rows)
 b=[x for x in stress if x['baseline_valid']]; hb=[x for x in hold_rows if x['baseline_valid']]; evaluable=[x for x in hb if x.get('baseline_vis_status') in ('PASS','FAIL')]
 old_pass=sum(x['old_status']=='PASS' for x in b); new_pass=sum(x['new_status']=='PASS' for x in b); base_hpass=sum(x.get('baseline_vis_status')=='PASS' for x in evaluable); ref_hpass=sum(x.get('refined_vis_status')=='PASS' for x in evaluable)
 summary={'schema':'trazo.landmark_visibility_eval/1','generated_at':now,'status':'REEVALUADO_VISIBILITY_AWARE / ENCUADRE_NO_ES_FALLO_DEL_DETECTOR / NO_VERDAD_ANATOMICA','rule':'Un landmark baseline válido cuya posición transformada cae fuera de imagen o máscara es NOT_EVALUABLE_ENCUADRE: no se exige predicción y no cuenta como FAIL. Los FAIL solo se asignan a tests aplicables. Holdout con cuerpo incompleto usa la misma regla.','original_bank':{'baseline_valid':len(b),'old_status_counts':sums['old'],'old_PASS':old_pass,'old_pass_rate':round(old_pass/len(b),4),'new_status_counts':sums['new'],'new_PASS':new_pass,'new_FAIL':sums['new']['FAIL'],'new_NOT_EVALUABLE_ENCUADRE':sums['new']['NOT_EVALUABLE_ENCUADRE'],'new_pass_rate':round(new_pass/len(b),4),'delta_new_minus_old_pass':new_pass-old_pass,'flip_not_evaluable':sum(x['flip_status']=='NOT_EVALUABLE_ENCUADRE' for x in b),'affine_not_evaluable':sum(x['affine_status']=='NOT_EVALUABLE_ENCUADRE' for x in b)},'holdout_new':{'baseline_valid':len(hb),'evaluable_with_both_or_one_visible':len(evaluable),'not_evaluable_by_framing':sum(x.get('baseline_vis_status')=='NOT_EVALUABLE_ENCUADRE' for x in hb),'baseline_PASS':base_hpass,'baseline_evaluable_pass_rate':round(base_hpass/len(evaluable),4) if evaluable else None,'refined_PASS':ref_hpass,'refined_evaluable_pass_rate':round(ref_hpass/len(evaluable),4) if evaluable else None,'delta_refined_minus_baseline_pp':round(100*(ref_hpass-base_hpass)/len(evaluable),2) if evaluable else None,'refined_FAIL':sum(x.get('refined_vis_status')=='FAIL' for x in evaluable),'baseline_FAIL':sum(x.get('baseline_vis_status')=='FAIL' for x in evaluable),'refined_NOT_EVALUABLE':sum(x.get('refined_vis_status')=='NOT_EVALUABLE_ENCUADRE' for x in hb)},'by_panel':panel_stats,'method_limits':['Reevalúa las detecciones ya guardadas; no se ejecutó RTMW nuevo.','La aplicabilidad usa posición baseline transformada y máscara transformada; no modela autooclusión interna ni cambios de apariencia.','Body-incomplete/out-of-frame no penaliza; ocultación fisiológica no detectada por máscara puede seguir dando FAIL_SIN_PREDICCION.','Sigue siendo estabilidad geométrica, no verdad anatómica; no se aplica a malla T3.'],'accepted_for_application':False,'geometry_changed':False,'r6_validated':False,'r7_applied':0,'measurement_fit':False,'files':{'stress':'docs/references/landmark_tests/nude_poses_v01_visibility_v02/landmark_visibility_stress.csv','holdout':'docs/references/landmark_tests/nude_poses_v01_visibility_v02/landmark_visibility_holdout.csv'}}
 (OUT/'visibility_aware_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
 # overlay simple de estados nuevos (PASS verde, FAIL rojo, NO_EVALUABLE gris, UNAVAILABLE gris oscuro)
 tw,th=300,510; sheet=Image.new('RGB',(tw*4,th*2),(20,22,28)); dr=ImageDraw.Draw(sheet); font=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',12)
 for k,pose in enumerate(poses):
  e=next(v for k2,v in bylabel.items() if k2.startswith(pose+'.')); im=Image.open(ROOT/e['image']).convert('RGB'); W0,H0=im.size; im=im.resize((tw,int(H0*tw/W0))); ox=(k%4)*tw; oy=(k//4)*th; sheet.paste(im,(ox,oy+20)); sc=im.height/H0; rr=[x for x in stress if x['pose']==pose]; ps=next(x for x in panel_stats if x['pose']==pose); dr.text((ox+4,oy+3),f"{pose[:2]} new {ps['new_PASS']}p/{ps['new_FAIL']}f/{ps['new_NOT_EVALUABLE']}n | hold {ps['holdout_baseline_PASS']}→{ps['holdout_refined_PASS']}",fill=(230,230,230),font=font)
  for x in rr:
   if not x['baseline_valid']: continue
   xx=ox+float(x['baseline_x_px'])*sc; yy=oy+20+float(x['baseline_y_px'])*sc; col=(0,220,80) if x['new_status']=='PASS' else ((255,70,70) if x['new_status']=='FAIL' else (150,160,170)); dr.ellipse((xx-2,yy-2,xx+2,yy+2),fill=col)
  dr.text((ox+4,oy+th-14),'verde PASS · rojo FAIL aplicable · gris no evaluable por encuadre',fill=(190,200,210),font=font)
 sheet.save(OUT/'visibility_aware_overlay.png'); print('LANDMARK_VISIBILITY_EVAL_OK',json.dumps({'original':summary['original_bank'],'holdout':summary['holdout_new']},ensure_ascii=False))
if __name__=='__main__': main()
