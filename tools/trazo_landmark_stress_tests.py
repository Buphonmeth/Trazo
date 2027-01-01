#!/usr/bin/env python
"""Banco de pruebas de landmarks en las 8 poses sin ropa.
Pruebas de ESTABILIDAD geométrica (flip horizontal, rotación+escala) + controles básicos.
No es verdad anatomical ground-truth. Registra PASS/FAIL/UNAVAILABLE por landmark/panel,
errores y propuesta de corrección por consenso (medoide) cuando >=2 observaciones coinciden.
Uso: python tools/trazo_landmark_stress_tests.py
"""
from pathlib import Path
import sys, json, csv, hashlib
from datetime import datetime, timezone
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'tools'))
import trazo_fit
OUT=ROOT/'docs/references/landmark_tests/nude_poses_v01'; TMP=ROOT/'build/landmark_tests/nude_poses_v01'
POSES=['01_sentada_pierna_arriba','02_arrodillada_frontal','03_sentada_ventana','04_sentada_frontal_brazos_abajo','05_sentada_noche','06_sentada_espejo','07_arrodillada_lago','08_cuclillas_guantes']
SCORE_MIN=0.55; ANGLE=2.5; SCALE=0.94

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()

def pred_dict(det):
    return {int(p['index']):p for p in det.get('points',[])}

def valid_test(p,tol=0): return bool(p and p.get('in_frame',False) and float(p.get('score',0))>=SCORE_MIN)

def main():
    OUT.mkdir(parents=True,exist_ok=True); TMP.mkdir(parents=True,exist_ok=True); now=datetime.now(timezone.utc).isoformat(timespec='seconds')
    agg=json.loads((ROOT/'docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json').read_text(encoding='utf-8')); bylabel={e['label']:e for e in agg['entries']}
    rows=[]; panel_stats=[]; raw={}; transformed_info={}
    for pose in POSES:
        label=next(l for l in bylabel if l.startswith(pose+'.'))
        e=bylabel[label]; sj=json.loads((ROOT/e['sparse_json']).read_text(encoding='utf-8')); img_path=ROOT/e['image']; img=cv2.imread(str(img_path)); H,W=img.shape[:2]; tol=round(max(6.0,0.006*H),3)
        # 1) baseline existente
        base={int(l['index']):l for l in sj['landmarks']}; bb=json.loads((ROOT/e['json']).read_text(encoding='utf-8'))
        # 2) flip horizontal
        flip=cv2.flip(img,1); fp=TMP/f'{pose}_flip.png'; cv2.imwrite(str(fp),flip); df=trazo_fit.detect_landmarks(fp); pf=pred_dict(df)
        # 3) rot/escala pequeña
        M=cv2.getRotationMatrix2D((W/2.0,H/2.0),ANGLE,SCALE); Minv=cv2.invertAffineTransform(M); aff=cv2.warpAffine(img,M,(W,H),borderMode=cv2.BORDER_REPLICATE); ap=TMP/f'{pose}_rot_scale.png'; cv2.imwrite(str(ap),aff); da=trazo_fit.detect_landmarks(ap); pa=pred_dict(da)
        pf_anat={0:pf.get(0)}; pf_anat.update({k:pf.get(k+1 if k%2==1 else k-1) for k in range(1,23)}); raw[pose]={'baseline_source':e['sparse_json'],'flip_raw_indices':df,'affine':da,'flip_index_convention':'prediction at SWAP[i] compared to baseline i (left-right mirror exchange)'}; transformed_info[pose]={'W':W,'H':H,'tol_px':tol,'M_affine':M.tolist(),'angle_deg':ANGLE,'scale':SCALE,'flip_detected':df.get('available',False),'affine_detected':da.get('available',False)}
        # máscara
        mp=ROOT/sj['mask'] if sj.get('mask') else None; mask=None
        if mp and mp.is_file():
            mm=cv2.imread(str(mp),cv2.IMREAD_GRAYSCALE); mask=(mm>127) if mm is not None else None
        # controles anatómicos básicos en baseline
        def valid_base(i): return bool(base.get(i,{}).get('valid') and base.get(i,{}).get('in_frame',True))
        order_bad=[]
        for ch,top,bot in [('hombro→cadera','5','11'),('hombro→cadera','6','12'),('cadera→rodilla','11','13'),('cadera→rodilla','12','14'),('rodilla→tobillo','13','15'),('rodilla→tobillo','14','16')]:
            a,b=map(int,(top,bot));
            if valid_base(a) and valid_base(b) and not (float(base[a]['y_px'])<float(base[b]['y_px'])): order_bad.append(f'{ch}_{top}_{bot}')
        sym={}
        for nm,a,b in [('hombros',5,6),('caderas',11,12)]:
            if valid_base(a) and valid_base(b):
                sw=abs(float(base[a]['x_px'])-float(base[b]['x_px'])); sym[nm+'_dy_px']=round(abs(float(base[a]['y_px'])-float(base[b]['y_px'])),2); sym[nm+'_dy_rel']=round(sym[nm+'_dy_px']/sw,4) if sw>0 else None
        # por landmark
        for i in range(23):
            bl=base.get(i,{}); bv=valid_test({'in_frame':bl.get('in_frame',False),'score':bl.get('score',0)})
            bx=bl.get('x_px'); by=bl.get('y_px'); fx=fy=ax=ay=None; ef=ea=None
            fv=valid_test(pf_anat.get(i)); av=valid_test(pa.get(i));
            if fv:
                fx=W-1-float(pf_anat[i]['x']); fy=float(pf_anat[i]['y']); ef=float(np.hypot(fx-float(bx),fy-float(by))) if bv else None
            if av:
                p=Minv@np.array([float(pa[i]['x']),float(pa[i]['y']),1.0]); ax=float(p[0]); ay=float(p[1]); ea=float(np.hypot(ax-float(bx),ay-float(by))) if bv else None
            inside=None
            if mask is not None and bv:
                xi=int(round(float(bx))); yi=int(round(float(by))); inside=bool(0<=xi<W and 0<=yi<H and mask[yi,xi])
            if not bv: status='UNAVAILABLE'; reasons=['baseline_invalid_or_low_score']
            else:
                reasons=[]
                if not fv: reasons.append('flip_invalid')
                elif ef>tol: reasons.append(f'flip_error>{tol}')
                if not av: reasons.append('affine_invalid')
                elif ea>tol: reasons.append(f'affine_error>{tol}')
                status='PASS' if not reasons else 'FAIL'
            obs=[]
            if bv: obs.append(('baseline',float(bx),float(by)))
            if fv and ef is not None: obs.append(('flip',fx,fy))
            if av and ea is not None: obs.append(('affine',ax,ay))
            prop_x=prop_y=None; prop_status=''
            if status=='FAIL':
                pts=np.array([[o[1],o[2]] for o in obs]); n=len(pts)
                if n>=2:
                    d=np.linalg.norm(pts[:,None,:]-pts[None,:,:],axis=2); within=(d<=tol); best=max(range(n),key=lambda k:int(within[k].sum()))
                    if int(within[best].sum())>=2:
                        cluster=pts[within[best]]; prop_x=float(cluster[:,0].mean()); prop_y=float(cluster[:,1].mean()); prop_status='CORRECCION_PROPUESTA_CONSENSO_MEDOIDE'
                    else: prop_status='NO_CORREGIDO_SIN_ACUERDO'
                else: prop_status='NO_CORREGIDO_SIN_ACUERDO'
            rows.append({'pose':pose,'landmark_index':i,'name':bl.get('name',''),'status':status,'reasons':'|'.join(reasons),'baseline_valid':bv,'baseline_x_px':bx,'baseline_y_px':by,'baseline_score':bl.get('score'),'inside_mask':inside,'flip_valid':fv,'flip_error_px':None if ef is None else round(ef,4),'affine_valid':av,'affine_error_px':None if ea is None else round(ea,4),'tol_px':tol,'corrected_x_px':None if prop_x is None else round(prop_x,4),'corrected_y_px':None if prop_y is None else round(prop_y,4),'correction_status':prop_status})
        br=[r for r in rows if r['pose']==pose and r['baseline_valid']]; ps={'pose':pose,'H':H,'W':W,'tol_px':tol,'baseline_valid':len(br),'PASS':sum(r['status']=='PASS' for r in br),'FAIL':sum(r['status']=='FAIL' for r in br),'UNAVAILABLE':sum(r['status']=='UNAVAILABLE' for r in rows if r['pose']==pose),'pass_rate_of_baseline_valid':round(sum(r['status']=='PASS' for r in br)/len(br),4) if br else 0,'outside_mask_valid':sum(r['inside_mask'] is False for r in br),'anatomical_order_violations':order_bad,'symmetry':sym}
        panel_stats.append(ps)
    cols=['pose','landmark_index','name','status','reasons','baseline_valid','baseline_x_px','baseline_y_px','baseline_score','inside_mask','flip_valid','flip_error_px','affine_valid','affine_error_px','tol_px','corrected_x_px','corrected_y_px','correction_status']
    with (OUT/'landmark_panel_tests.csv').open('w',newline='',encoding='utf-8') as f:
        wr=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore'); wr.writeheader(); wr.writerows(rows)
    # propuestas de corrección
    with (OUT/'landmark_correction_proposals.csv').open('w',newline='',encoding='utf-8') as f:
        cols2=['pose','landmark_index','name','status','reasons','baseline_x_px','baseline_y_px','flip_error_px','affine_error_px','corrected_x_px','corrected_y_px','correction_status','tol_px']; wr=csv.DictWriter(f,fieldnames=cols2,extrasaction='ignore'); wr.writeheader()
        for r in rows:
            if r['status']=='FAIL': wr.writerow(r)
    # errores por landmark
    perlm=[]
    for i in range(23):
        rr=[r for r in rows if r['landmark_index']==i]; bv=[r for r in rr if r['baseline_valid']]; ef=np.array([r['flip_error_px'] for r in bv if r['flip_error_px'] is not None]); ea=np.array([r['affine_error_px'] for r in bv if r['affine_error_px'] is not None]); perlm.append({'landmark_index':i,'name':rr[0]['name'],'baseline_valid':len(bv),'PASS':sum(r['status']=='PASS' for r in bv),'FAIL':sum(r['status']=='FAIL' for r in bv),'UNAVAILABLE':sum(r['status']=='UNAVAILABLE' for r in rr),'flip_error_px':{'n':int(len(ef)),'median':float(np.median(ef)) if len(ef) else None,'p95':float(np.percentile(ef,95)) if len(ef) else None,'max':float(ef.max()) if len(ef) else None},'affine_error_px':{'n':int(len(ea)),'median':float(np.median(ea)) if len(ea) else None,'p95':float(np.percentile(ea,95)) if len(ea) else None,'max':float(ea.max()) if len(ea) else None}})
    bvalid=[r for r in rows if r['baseline_valid']]; fail=[r for r in rows if r['status']=='FAIL']; prop=[r for r in fail if r['correction_status']=='CORRECCION_PROPUESTA_CONSENSO_MEDOIDE']; unrec=[r for r in fail if r['correction_status']!='CORRECCION_PROPUESTA_CONSENSO_MEDOIDE']; ef=np.array([r['flip_error_px'] for r in bvalid if r['flip_error_px'] is not None]); ea=np.array([r['affine_error_px'] for r in bvalid if r['affine_error_px'] is not None])
    summary={'schema':'trazo.landmark_stress_tests/1','generated_at':now,'status':'BANCO_EJECUTADO / ESTABILIDAD_GEOMETRICA_Y_CONSENSO / NO_ES_VERDAD_ANATOMICA','poses':POSES,'thresholds':{'score_min':SCORE_MIN,'tol_px_formula':'max(6.0, 0.006*H_original)','tolerance_by_pose':{p['pose']:p['tol_px'] for p in panel_stats},'affine_angle_deg':ANGLE,'affine_scale':SCALE,'flip':'horizontal W-1-x; expected anatomical left-right index swap for paired landmarks (1<->2,3<->4,...,21<->22)'},'overall':{'landmark_observations_total':len(rows),'baseline_valid':len(bvalid),'PASS':sum(r['status']=='PASS' for r in bvalid),'FAIL':len(fail),'UNAVAILABLE':sum(r['status']=='UNAVAILABLE' for r in rows),'pass_rate_of_baseline_valid':round(sum(r['status']=='PASS' for r in bvalid)/len(bvalid),4) if bvalid else 0,'flip_valid':sum(r['flip_valid'] for r in bvalid),'affine_valid':sum(r['affine_valid'] for r in bvalid),'outside_mask_valid':sum(r['inside_mask'] is False for r in bvalid),'correction_proposed_consensus':len(prop),'correction_not_recovered':len(unrec),'flip_error_px':{'n':len(ef),'median':float(np.median(ef)),'p95':float(np.percentile(ef,95)),'max':float(ef.max())} if len(ef) else {},'affine_error_px':{'n':len(ea),'median':float(np.median(ea)),'p95':float(np.percentile(ea,95)),'max':float(ea.max())} if len(ea) else {}},'by_panel':panel_stats,'by_landmark':perlm,'sources':{'measurements':'docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json','measurements_sha256':sha(ROOT/'docs/references/wireframe_mesh/WIREFRAME_MESH_MEASUREMENTS.json'),'mask_files':'máscaras admitidas de local_intake por panel'},'method_limits':['Pruebas de estabilidad geométrica (flip y rotación+escala) y coherencia anatómica básica; NO comparan contra verdad anatómica manual ni ground-truth3D.','Una etiqueta PASS significa que la detección es estable dentro de tolerancia y consistente en orden/máscara, no que el punto sea anatómicamente exacto.','Corrección propuesta por consenso (medoide de observaciones válidas coincidentes<=tol); no se aplica a la malla ni se usa para adaptar T3 sin validación adicional.','Las poses sin ropa solo aportan detalles anatómicos faltantes; no son plantilla3D ni textura final.','RP7/R6 no se validan; no se modifica ninguna imagen/foto original. Las imágenes transformadas están en build/landmark_tests.'],'files':{'panel_csv':'docs/references/landmark_tests/nude_poses_v01/landmark_panel_tests.csv','correction_csv':'docs/references/landmark_tests/nude_poses_v01/landmark_correction_proposals.csv','overlay':'docs/references/landmark_tests/nude_poses_v01/nude_landmarks_validation_overlay.png'},'geometry_changed':False,'r6_validated':False,'r7_applied':0,'measurement_fit':False}
    (OUT/'landmark_tests_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8'); (OUT/'raw_predictions.json').write_text(json.dumps({'transformed_info':transformed_info,'predictions':raw},ensure_ascii=False),encoding='utf-8')
    # hoja de revisión: baseline PASS verde, FAIL rojo, UNAVAILABLE gris; propuestas azul
    tw,th=300,510; sheet=Image.new('RGB',(tw*4,th*2),(20,22,28)); d=ImageDraw.Draw(sheet)
    try: font=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',12)
    except: font=ImageFont.load_default()
    for k,pose in enumerate(POSES):
        p=next(x for x in bylabel if x.startswith(pose+'.')); img=Image.open(ROOT/bylabel[p]['image']).convert('RGB'); W0,H0=img.size; im=img.resize((tw,int(H0*tw/W0))); ox=(k%4)*tw; oy=(k//4)*th; sheet.paste(im,(ox,oy+20)); ps=next(x for x in panel_stats if x['pose']==pose)
        d.text((ox+4,oy+3),f"{pose[:2]} PASS {ps['PASS']}/{ps['baseline_valid']} FAIL {ps['FAIL']} tol {ps['tol_px']}",fill=(230,230,230),font=font)
        sc=im.height/H0
        for r in [q for q in rows if q['pose']==pose and q['baseline_valid']]:
            if r['baseline_x_px'] is None: continue
            x=ox+float(r['baseline_x_px'])*sc; y=oy+20+float(r['baseline_y_px'])*sc
            col=(0,220,80) if r['status']=='PASS' else (255,60,60)
            d.ellipse((x-2,y-2,x+2,y+2),fill=col)
            if r['correction_status']=='CORRECCION_PROPUESTA_CONSENSO_MEDOIDE' and r['corrected_x_px'] is not None:
                cx=ox+float(r['corrected_x_px'])*sc; cy=oy+20+float(r['corrected_y_px'])*sc; d.ellipse((cx-4,cy-4,cx+4,cy+4),outline=(60,180,255),width=1)
        d.text((ox+4,oy+th-14),'verde PASS · rojo FAIL · azul propuesta consenso',fill=(190,200,210),font=font)
    sheet.save(OUT/'nude_landmarks_validation_overlay.png'); print('LANDMARK_STRESS_TESTS_OK',json.dumps({'overall':summary['overall'],'panels':[{k:p[k] for k in ['pose','baseline_valid','PASS','FAIL','tol_px','pass_rate_of_baseline_valid']} for p in panel_stats]},ensure_ascii=False))

if __name__=='__main__': main()
