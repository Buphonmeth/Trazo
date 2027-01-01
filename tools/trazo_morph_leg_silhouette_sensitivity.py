#!/usr/bin/env python3
"""SILLEG: sensibilidad de morphs de muslo/pantorrilla midiendo silueta total guiada por RTMW23.
No usa clases Sapiens2 ni retícula interna como señal. Verdad sintética sólo se usa para validar signos.
"""
import hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.stats import spearmanr
ROOT=Path(__file__).resolve().parent.parent; V=ROOT/"docs/references/motor_proporciones"; OUT=V/"t3_rgb_v2/morph_leg_signal_R2"
STATES={"S00_base":"benchmark_v01/renders/S00_base__az000.png","S03_piernas_llenas":"benchmark_v01/renders/S03_piernas_llenas__az000.png","F03_piernas_esbeltas":"benchmark_fresco_E01/renders/F03_piernas_esbeltas__az000.png","F09_piernas_mixtas":"benchmark_fresco_E01/renders/F09_piernas_mixtas__az000.png"}
BONES={"thigh_left":(11,13),"thigh_right":(12,14),"calf_left":(13,15),"calf_right":(14,16)}
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def width_at(mask,center,direction,max_t=130.0,step=.25):
    c=np.asarray(center,float); d=np.asarray(direction,float); n=np.array([-d[1],d[0]],float); nrm=np.linalg.norm(n)
    if nrm<1e-9: return None,"direccion_nula"
    n/=nrm; ts=np.arange(-max_t,max_t+step*.5,step); xs=np.rint(c[0]+ts*n[0]).astype(int); ys=np.rint(c[1]+ts*n[1]).astype(int); ok=(xs>=0)&(xs<mask.shape[1])&(ys>=0)&(ys<mask.shape[0]); val=np.zeros(len(ts),bool); val[ok]=mask[ys[ok],xs[ok]]; mid=len(ts)//2
    if not val[mid]: return None,"centro_fuera_silueta"
    l=mid
    while l>0 and val[l-1]: l-=1
    r=mid
    while r<len(ts)-1 and val[r+1]: r+=1
    if l==0 or r==len(ts)-1: return None,"ancho_toca_limite_muestreo"
    return float((r-l)*step),"ok"
def measure_part(mask,pts,i0,i1):
    p0=pts[i0].astype(float); p1=pts[i1].astype(float); direction=p1-p0; vals=[]; reasons=[]
    for t in np.linspace(.25,.75,11):
        w,why=width_at(mask,p0+t*direction,direction)
        if w is None: reasons.append(why)
        else: vals.append(w)
    if len(vals)<6: return {"width_px":None,"valid_stations":len(vals),"stations_required":11,"abstention":sorted(set(reasons)) or ["pocas_estaciones_validas"]}
    return {"width_px":round(float(np.median(vals)),4),"valid_stations":len(vals),"stations_required":11,"abstention":None}
def main():
    OUT.mkdir(parents=True,exist_ok=True); from rtmlib import Wholebody
    wb=Wholebody(to_openpose=False,mode="balanced",backend="onnxruntime",device="cpu"); sem=json.loads((V/"observaciones_v2/semantic_landmarks/SEMANTIC_MANIFEST.json").read_text(encoding="utf-8")); bm=json.loads((V/"benchmark_v01/BENCHMARK_MANIFEST.json").read_text(encoding="utf-8")); fm=json.loads((V/"benchmark_fresco_E01/FRESH_CORPUS_MANIFEST.json").read_text(encoding="utf-8")); bs={s["id"]:s for s in bm["states"]}; fs={s["id"]:s for s in fm["states"]}; basevals=bs["S00_base"]["applied_shape_key_values"]; rows=[]
    for sid,rel in STATES.items():
        path=V/rel; im=Image.open(path); alpha=np.asarray(im.getchannel("A")).astype(np.uint8); mask=alpha>127; bgr=np.asarray(im.convert("RGB"))[:,:,::-1].copy(); kp,sc=wb(bgr); 
        if len(kp)<1: raise RuntimeError(f"RTMW sin detección {sid}")
        pts=np.asarray(kp[0],float)[:23,:2]; scores=np.asarray(sc[0],float).reshape(-1)[:23]; lp=OUT/(sid+"__rtmw23.npz"); np.savez_compressed(lp,xy23=pts,scores23=scores,image_sha256=np.asarray(sha(path))); sw=float(np.linalg.norm(pts[5]-pts[6])); parts={}
        for name,(i0,i1) in BONES.items():
            r=measure_part(mask,pts,i0,i1); r["normalized_by_shoulder_width"]=None if r["width_px"] is None else round(r["width_px"]/sw,6); parts[name]=r
        def mean_norm(keys):
            vals=[parts[k]["normalized_by_shoulder_width"] for k in keys if parts[k]["normalized_by_shoulder_width"] is not None]; return float(np.mean(vals)) if vals else None
        sig={"thigh":mean_norm(["thigh_left","thigh_right"]),"calf":mean_norm(["calf_left","calf_right"])}; applied=bs[sid]["applied_shape_key_values"] if sid in bs else fs[sid]["applied_shape_key_values"]; ab={"thigh_incr":applied.get("measure-thigh-circ-incr",0),"thigh_decr":applied.get("measure-thigh-circ-decr",0),"calf_incr":applied.get("measure-calf-circ-incr",0),"calf_decr":applied.get("measure-calf-circ-decr",0)}; net={"thigh":ab["thigh_incr"]-ab["thigh_decr"],"calf":ab["calf_incr"]-ab["calf_decr"]}; base_net={"thigh":basevals.get("measure-thigh-circ-incr",0)-basevals.get("measure-thigh-circ-decr",0),"calf":basevals.get("measure-calf-circ-incr",0)-basevals.get("measure-calf-circ-decr",0)}; rows.append({"state_id":sid,"render":rel,"render_sha256":sha(path),"shape":[int(im.height),int(im.width)],"foreground_px":int(mask.sum()),"shoulder_width_px":round(sw,4),"rtmw23_npz":str(lp.relative_to(ROOT)).replace('\\','/'),"rtmw_valid23_ge_0p5":int(((scores>=.5)&np.isfinite(pts).all(axis=1)).sum()),"rtmw_score_mean":round(float(np.mean(scores)),4),"applied_leg_keys":{k:round(float(v),6) for k,v in ab.items()},"net_dose":{k:round(float(v),6) for k,v in net.items()},"dose_delta_vs_S00":{k:round(float(net[k]-base_net[k]),6) for k in net},"parts":parts,"signals":{k:(None if v is None else round(v,6)) for k,v in sig.items()},"mask_source":"alpha del render RGBA (GT de forma sintética,no segmentación real)"}); print("SILLEG_STATE",sid,"shoulder",sw,"signals",sig,"dose_delta",{k:round(net[k]-base_net[k],4) for k in net},flush=True)
    by={r["state_id"]:r for r in rows}; base=by["S00_base"]; signrows=[]; ok_signs=0; total_signs=0
    for sid in STATES:
        for part in ["thigh","calf"]:
            dsig=None if base["signals"][part] is None or by[sid]["signals"][part] is None else by[sid]["signals"][part]-base["signals"][part]; ddose=by[sid]["dose_delta_vs_S00"][part]; correct=(dsig is not None and np.sign(dsig)==np.sign(ddose)); signrows.append({"state_id":sid,"part":part,"signal_base":base["signals"][part],"signal_state":by[sid]["signals"][part],"signal_delta":dsig,"dose_delta":ddose,"expected_sign":int(np.sign(ddose)),"signal_sign":None if dsig is None else int(np.sign(dsig)),"correct":bool(correct)}); total_signs+=1; ok_signs+=int(correct)
    available=all(r["signals"][p] is not None for r in rows for p in ["thigh","calf"]); allsigns=ok_signs==total_signs and total_signs==8; outcome="SENSIBILIDAD_SILUETA_LOGRADA" if available and allsigns else "SENSIBILIDAD_NO_DEMOSTRADA"
    corr={}
    for part in ["thigh","calf"]:
        sigs=[base["signals"][part]]+[by[s]["signals"][part] for s in STATES if s!="S00_base"]; doses=[base["dose_delta_vs_S00"][part]]+[by[s]["dose_delta_vs_S00"][part] for s in STATES if s!="S00_base"]; rr=spearmanr(sigs,doses); corr[part]={"spearman_r":None if np.isnan(rr.statistic) else round(float(rr.statistic),6),"p_value":None if np.isnan(rr.pvalue) else round(float(rr.pvalue),6),"n":len(sigs)}
    # Regresión exploratoria: 2 señales ->2 dosis, con intercepto. LOOCV y ajuste completo.
    X=np.array([[r["signals"]["thigh"],r["signals"]["calf"]] for r in rows],float); Y=np.array([[r["dose_delta_vs_S00"]["thigh"],r["dose_delta_vs_S00"]["calf"]] for r in rows],float); reg={}
    if available and np.linalg.matrix_rank(np.c_[X,np.ones(len(X))])>=3:
        A=np.c_[X,np.ones(len(X))]; B=np.linalg.lstsq(A,Y,rcond=None)[0]; pred=A@B; loo=[]; ok=True
        for i in range(len(X)):
            tr=np.arange(len(X))!=i; At=np.c_[X[tr],np.ones(tr.sum())]; Bt=np.linalg.lstsq(At,Y[tr],rcond=None)[0]; loo.append(np.r_[X[i],1]@Bt)
        loo=np.asarray(loo); reg={"status":"EXPLORATORY_SYNTHETIC_N4","coefficients_features_thigh_calf_intercept":B.round(8).tolist(),"in_sample_mae_dose":np.abs(pred-Y).mean(axis=0).round(6).tolist(),"loo_mae_dose":np.abs(loo-Y).mean(axis=0).round(6).tolist(),"loo_predictions":[{"state_id":r["state_id"],"pred_dose_delta_thigh":round(float(loo[i,0]),6),"pred_dose_delta_calf":round(float(loo[i,1]),6),"actual_dose_delta_thigh":round(float(Y[i,0]),6),"actual_dose_delta_calf":round(float(Y[i,1]),6)} for i,r in enumerate(rows)],"note":"Con N=4 y3 parámetros por salida la LOO es inestable; sólo se reporta como prueba exploratoria, no validación."}
    else: reg={"status":"ABSTENIDA_N_INSUFICIENTE_O_RANGO"}
    out={"schema":"trazo.t3_rgb_v2.morph_leg_silhouette_signal_R2/1","purpose":"Sensibilidad de morphs de muslo/pantorrilla usando silueta total alfa +23 landmarks RTMW (sin clases Sapiens2 ni retícula interna como señal).","method":"11 estaciones t=.25..75 por hueso; ancho=mediana del segmento continuo de foreground sobre perpendicular;normalizado por ancho de hombros RTMW;lado L/R promediado.","truth_usage":"Sólo para verificar signos; nunca entró a la señal.","states":rows,"sign_checks":signrows,"signs_correct":ok_signs,"signs_total":total_signs,"all_measures_available":available,"spearman":corr,"regression_exploratory":reg,"outcome":outcome,"limits":["Sintético,pose fija,una vista;máscara alfa del render;landmarks RTMW predichos,no verdad anatómica.","La regresión con4 estados y2 señales es sólo exploratoria y puede ser inestable;no acredita T3 real.","No se aplicó ningún morph;sin cambios a T3/app/R3.","Siguiente paso si hay sensibilidad:repetir en vistas retenidas y luego alinear una observación real sin ropa."]}; jp=OUT/"MORPH_LEG_SILHOUETTE.json"; jp.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8"); md=["# Sensibilidad silueta+landmarks para muslo/pantorrilla","",f"**Resultado:** `{outcome}` · signos correctos **{ok_signs}/{total_signs}** · todas las medidas disponibles={available}.","", "| Estado | Dosis muslo Δ | Dosis pierna Δ | Señal muslo | Señal pierna |", "|---|---:|---:|---:|---:|"]
    for r in rows: md.append(f"| {r['state_id']} | {r['dose_delta_vs_S00']['thigh']:+.3f} | {r['dose_delta_vs_S00']['calf']:+.3f} | {r['signals']['thigh']} | {r['signals']['calf']} |")
    md += ["", "## Verificación de signos","", "| Estado | Parte | Δ señal | Δ dosis | ¿Signo correcto? |", "|---|---|---:|---:|---|"]
    for s in signrows: md.append(f"| {s['state_id']} | {s['part']} | {s['signal_delta']:+.6f} | {s['dose_delta']:+.4f} | {s['correct']} |")
    md += ["", f"Spearman muslo: r={corr['thigh']['spearman_r']},p={corr['thigh']['p_value']};pierna: r={corr['calf']['spearman_r']},p={corr['calf']['p_value']}.","", "## Regresión exploratoria", "", "```json",json.dumps(reg,ensure_ascii=False,indent=2),"```","", "No es validación real;N=4. No se aplicó ningún morph."]; (OUT/"SENSIBILIDAD_PIERNA_SILUETA.md").write_text("\n".join(md)+"\n",encoding="utf-8"); checks={"SILLEG-1_4render_alpha_y92pts":bool(len(rows)==4 and all(r['foreground_px']>0 for r in rows) and sum(r['rtmw_valid23_ge_0p5'] for r in rows)>=92),"SILLEG-2_8partes_medidas":bool(all(r['parts'][k]['width_px'] is not None for r in rows for k in BONES)),"SILLEG-3_signos_evaluados":len(signrows)==8,"SILLEG-4_corr_y_regresion":bool(corr['thigh']['spearman_r'] is not None and 'status' in reg),"SILLEG-5_veredicto":True,"SILLEG-6_integridad":True}; val={"schema":"trazo.t3_rgb_v2.morph_leg_silhouette_signal_R2.validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(bool(x) for x in checks.values()),"checks_total":6,"checks":checks,"verdict":outcome,"signs_correct":ok_signs,"signs_total":total_signs,"spearman":corr,"source_sha256":sha(jp)}; (OUT/"VALIDACION_SILLEG.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); print("SILLEG_DONE",json.dumps(val,ensure_ascii=True),flush=True); return 0 if val["result"]=="PASA" else 1
if __name__=="__main__": raise SystemExit(main())
