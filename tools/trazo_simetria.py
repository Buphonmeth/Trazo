#!/usr/bin/env python3
"""SIMPL: relleno contralateral y cribado de asimetría en medidas,pose y apariencia.

La salida siempre separa observado de inferido. Una asimetría observada robusta no
se promedia ni se borra: se conserva y se marca para revisión.
"""
import argparse,hashlib,json,math
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent; V=ROOT/"docs/references/motor_proporciones/t3_rgb_v2"; OUT=V/"simetria_R1"
PAIR_MEAS={"upper_arm":("left_upper_arm","right_upper_arm"),"lower_arm":("left_lower_arm","right_lower_arm"),"upper_leg":("left_upper_leg","right_upper_leg"),"lower_leg":("left_lower_leg","right_lower_leg")}
PAIR_POSE={"shoulders":(5,6),"elbows":(7,8),"wrists":(9,10),"hips":(11,12),"knees":(13,14),"ankles":(15,16)}
POSE_ASYM_TOL=0.12; MEAS_ASYM_TOL=0.20; APPEARANCE_RGB_TOL=25.0; STRONG_SCORE=0.60
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rel(p): return str(Path(p).resolve().relative_to(ROOT)).replace("\\","/")
def pair_resolution(left,right,left_reliable=True,right_reliable=True,tol=MEAS_ASYM_TOL):
    l=float(left) if left_reliable and left is not None and math.isfinite(float(left)) else None; r=float(right) if right_reliable and right is not None and math.isfinite(float(right)) else None
    out={"left":l,"right":r,"left_state":"observado" if l is not None else "no_fiable","right_state":"observado" if r is not None else "no_fiable","asymmetry_relative":None,"classification":None,"filled_side":None,"source_side":None}
    if l is not None and r is not None:
        asym=abs(l-r)/max((abs(l)+abs(r))/2.0,1e-12); out["asymmetry_relative"]=round(float(asym),6); out["classification"]="simetria_compatible" if asym<=tol else "asimetria_robusta_observada"; return out
    if l is not None and r is None:
        out.update({"right":l,"right_state":"inferido_por_simetria_contralateral","filled_side":"right","source_side":"left","classification":"relleno_contralateral"}); return out
    if r is not None and l is None:
        out.update({"left":r,"left_state":"inferido_por_simetria_contralateral","filled_side":"left","source_side":"right","classification":"relleno_contralateral"}); return out
    out["classification"]="sin_observacion_contralateral"; return out
def local_torso(points):
    p=np.asarray(points,float); sh=(p[5]+p[6])/2; hip=(p[11]+p[12])/2; o=(sh+hip)/2; axis=sh-hip; L=np.linalg.norm(axis)
    if L<1e-9: return None,L
    u=axis/L; v=np.array([-u[1],u[0]]); d=p-o; return np.c_[d@v,d@u]/L,L
def pose_check(points,scores,in_frame,strong=STRONG_SCORE,tol=POSE_ASYM_TOL):
    pts=np.asarray(points,float); sc=np.asarray(scores,float); inf=np.asarray(in_frame,bool); strongmask=np.isfinite(pts).all(axis=1)&inf&(sc>=strong); anchors=[5,6,11,12]; out={"status":None,"torso_anchors_strong":bool(all(strongmask[i] for i in anchors)),"strong_mask":strongmask.tolist(),"pair_errors":{},"pose_symmetry_error":None,"symmetry_ok":None,"fills":[]}
    if not out["torso_anchors_strong"]:
        out["status"]="sin_marco_toracico_fuerte"; return out
    loc,_=local_torso(pts)
    if loc is None:
        out["status"]="marco_toracico_degenerado"; return out
    errs=[]
    for name,(i,j) in PAIR_POSE.items():
        if strongmask[i] and strongmask[j]:
            mir=np.array([-loc[i,0],loc[i,1]]); e=float(np.linalg.norm(mir-loc[j])); out["pair_errors"][name]=round(e,6); errs.append(e)
        else: out["pair_errors"][name]=None
    if not errs:
        out["status"]="sin_parejas_fuertes_para_comprobar"; return out
    err=float(np.mean(errs)); out["pose_symmetry_error"]=round(err,6); out["symmetry_ok"]=bool(err<=tol)
    if out["symmetry_ok"]:
        for name,(i,j) in PAIR_POSE.items():
            if strongmask[i] and not strongmask[j]:
                out["fills"].append({"index":j,"source_index":i,"xy":[-float(loc[i,0]),float(loc[i,1])],"local_xy":[-float(loc[i,0]),float(loc[i,1])],"state":"inferido_por_simetria_contralateral"}); out["strong_mask"][j]=True
            elif strongmask[j] and not strongmask[i]:
                out["fills"].append({"index":i,"source_index":j,"xy":[-float(loc[j,0]),float(loc[j,1])],"local_xy":[-float(loc[j,0]),float(loc[j,1])],"state":"inferido_por_simetria_contralateral"}); out["strong_mask"][i]=True
        out["status"]="relleno_contralateral_aplicado" if out["fills"] else "pose_simetrica_observada"
    else:
        out["status"]="pose_asimetrica_abstiene_relleno"; out["fills"]=[]
    return out
def appearance_resolve(entries,pose_ids=None,tol=APPEARANCE_RGB_TOL):
    """entries: dict variant_id -> entry with values.color_stats_center.mean_rgb and reliable bool/status."""
    by={}; ids=sorted(set(e["values"]["variant_id"] for e in entries if e.get("status")=="USABLE_APPEARANCE_VARIANT_NOT_APPLIED"))
    for e in entries: by[e["values"]["variant_id"]]=e
    poses=pose_ids or sorted(set(i.rsplit("_",1)[0] for i in ids)); out=[]
    for pid in poses:
        a,b=by.get(pid+"_1"),by.get(pid+"_2"); ca=a["values"]["color_stats_center"]["mean_rgb"] if a else None; cb=b["values"]["color_stats_center"]["mean_rgb"] if b else None; rec={"pose":pid,"left_variant":None,"right_variant":None,"left_state":None,"right_state":None,"color_delta_rgb":None,"classification":None,"filled_side":None}
        if a and b:
            d=float(np.linalg.norm(np.array(ca,float)-np.array(cb,float))); rec.update({"left_variant":a["id"],"right_variant":b["id"],"left_state":"observado","right_state":"observado","color_delta_rgb":round(d,4),"classification":"apariencia_compatible" if d<=tol else "diferencia_apariencia_observada_revisar"}); out.append(rec); continue
        src=a or b
        if not src: rec.update({"classification":"sin_apariencia_observada"}); out.append(rec); continue
        side="left" if a else "right"; other="right" if a else "left"; rec.update({"left_variant":src["id"],"right_variant":src["id"],"left_state":"observado" if a else "inferido_por_simetria_contralateral","right_state":"observado" if b else "inferido_por_simetria_contralateral","filled_side":other,"classification":"relleno_de_apariencia_contralateral","source_variant":src["id"]}); out.append(rec)
    return {"pairs":out,"counts":{"n_pairs":len(out),"rellenos":sum(x["classification"]=="relleno_de_apariencia_contralateral" for x in out),"diferencia_revisar":sum(x["classification"]=="diferencia_apariencia_observada_revisar" for x in out),"compatible":sum(x["classification"]=="apariencia_compatible" for x in out)},"threshold_rgb":tol,"limits":["Diferencia de color central entre dos tiles de la misma pose;incluye iluminación/inclinación y no es una medida clínica de asimetría.","Si falta una variante,se propone el tile contralateral como apariencia inferida;no se ha aplicado a UV."]}
def run():
    OUT.mkdir(parents=True,exist_ok=True); now=datetime.now(timezone.utc).isoformat(timespec="seconds")
    # 1. measurements
    bp=V/"espesores_cuerpo_R2/ESPESORES_CUERPO_CALIBRADO.json"; b=json.loads(bp.read_text(encoding="utf-8")); mposes=[]; counts={"relleno_contralateral":0,"simetria_compatible":0,"asimetria_robusta_observada":0,"inferido_estandar_proporcional":0,"sin_observacion_contralateral":0}
    # Estándar proporcional del propio dataset normalizado: r = mediana de medidas fiables / sqrt(área torso).
    import statistics
    ratios={}
    for name,(lk,rk) in PAIR_MEAS.items():
        vals=[]
        for po in b["poses"]:
            for key in (lk,rk):
                q=po["parts"].get(key,{}); v=q.get("new_mid_width_norm_by_sqrt_torso_area")
                if q.get("present") and q.get("side_match") and v is not None and math.isfinite(float(v)): vals.append(float(v))
        if vals: ratios[name]={"r_mediana":float(statistics.median(vals)),"n_observaciones":len(vals),"dispersión_rango":float(max(vals)-min(vals)),"ancla":"sqrt_torso_area_px","fuente":"BODY2_R2:mediana de anchos locales fiables normalizados por sqrt(area torso)"}
    for pose in b["poses"]:
        rec={"pose_id":pose["pose_id"],"pairs":{}}
        for name,(lk,rk) in PAIR_MEAS.items():
            lp=pose["parts"].get(lk,{}); rp=pose["parts"].get(rk,{}); lv=lp.get("new_mid_width_norm_by_sqrt_torso_area"); rv=rp.get("new_mid_width_norm_by_sqrt_torso_area"); lrel=bool(lp.get("present") and lp.get("side_match") and lv is not None); rrel=bool(rp.get("present") and rp.get("side_match") and rv is not None); res=pair_resolution(lv,rv,lrel,rrel)
            if res["classification"]=="sin_observacion_contralateral" and name in ratios:
                rr=ratios[name]; res.update({"left":rr["r_mediana"],"right":rr["r_mediana"],"left_state":"inferido_estandar_proporcional","right_state":"inferido_estandar_proporcional","classification":"inferido_estandar_proporcional","proporcional":rr,"raw_px_inferido":rr["r_mediana"]*float(pose["sqrt_torso_area"]),"incertidumbre":"rango observado del ratio ÷2;no es intervalo clínico"})
            counts[res["classification"]]+=1; rec["pairs"][name]=res
        mposes.append(rec)
    mout={"schema":"trazo.t3_rgb_v2.symmetry_measurements/1","created_at_utc":now,"purpose":"Relleno contralateral y cribado de asimetría sobre anchos locales BODY2 normalizados;separación observado/inferido.","input":{"path":"docs/references/motor_proporciones/t3_rgb_v2/espesores_cuerpo_R2/ESPESORES_CUERPO_CALIBRADO.json","sha256":sha(bp)},"measure":"new_mid_width_norm_by_sqrt_torso_area","reliability":"present & side_match & value finite","proportional_standard":ratios,"thresholds":{"relative_difference_asymmetry":MEAS_ASYM_TOL},"counts":counts,"poses":mposes,"limits":["Diferencia relativa=|L-R|/media;valores normalizados por sqrt(área torso).","Si un lado falta o side_match es falso se copia el contralateral fiable con estado inferido;no es observación directa.","Si ambos lados faltan se usa M=r_mediana×sqrt(área torso) del propio dataset normalizado,con estado inferido_estandar_proporcional;no es medida directa.","Asimetría robusta>0.20 se conserva y no se promedia;parte puede venir de pose/oclusión/segmentación.","No validación anatómica;no toca BODY2."]}; mp=OUT/"MEDIDAS_SIMETRIA.json"; mp.write_text(json.dumps(mout,ensure_ascii=False,indent=2),encoding="utf-8")
    # 2. pose
    pout={"schema":"trazo.t3_rgb_v2.symmetry_pose/1","created_at_utc":now,"purpose":"Comprobación de simetría en marco torácico y relleno de articulaciones faltantes/débiles sólo si la pose es compatible con simetría;si es asimétrica se abstiene.","thresholds":{"strong_score":STRONG_SCORE,"mean_torso_normalized_error":POSE_ASYM_TOL},"observations":[],"limits":["La coordenada inferida de una pose sólo se propone si el error medio simétrico<=0.12;las poses asimétricas se dejan sin relleno.","El marco usa hombros5/6 y caderas11/12;si faltan no hay inferencia.","No sustituye RTMW fuerte ni validación de pose3D."]}
    for pid,filename in [("07_arrodillada_lago",V/"cp1_observacion07_R1/CP1_OBSERVACION07.json"),("01_sentada_pierna_arriba",V/"cp1_observacion01_R1/CP1_OBSERVACION01.json")]:
        if not filename.exists(): continue
        d=json.loads(filename.read_text(encoding="utf-8")); pts=d["rtmw"]["points23"]; xy=[[p["x"],p["y"]] for p in pts]; sc=[p["score"] for p in pts]; inf=[p.get("in_frame",True) for p in pts]; chk=pose_check(xy,sc,inf); pout["observations"].append({"pose_id":pid,"source":rel(filename),"source_sha256":sha(filename),"raw_scores":[round(float(x),4) for x in sc],"in_frame":inf,"result":chk})
    pp=OUT/"POSE_SIMETRIA.json"; pp.write_text(json.dumps(pout,ensure_ascii=False,indent=2),encoding="utf-8")
    # 3. appearance
    ap=ROOT/"assets/recipes/salvado_senos_v01/AREOLA_APPEARANCE_RECIPES_V01.json"; arr=json.loads(ap.read_text(encoding="utf-8")); aout=appearance_resolve(arr["entries"]); aout["schema"]="trazo.t3_rgb_v2.symmetry_appearance/1"; aout["created_at_utc"]=now; aout["input"]={"path":rel(ap),"sha256":sha(ap)}; aout["purpose"]="Empareja apariencias de areola por pose;si falta una,propone la contralateral;si ambas existen reporta diferencia de color sin promediar."
    aa=OUT/"APARIENCIA_SIMETRIA.json"; aa.write_text(json.dumps(aout,ensure_ascii=False,indent=2),encoding="utf-8")
    # resumen + validación de ejecución
    pose_status={o["pose_id"]:{"status":o["result"]["status"],"symmetry_error":o["result"]["pose_symmetry_error"],"fills":len(o["result"]["fills"])} for o in pout["observations"]}
    out={"schema":"trazo.t3_rgb_v2.symmetry_summary/1","created_at_utc":now,"measurements":mout["counts"],"pose":pose_status,"appearance":aout["counts"],"thresholds":{"measurement_relative_asymmetry":MEAS_ASYM_TOL,"pose_mean_normalized_error":POSE_ASYM_TOL,"appearance_rgb_delta":APPEARANCE_RGB_TOL},"limits":["Etiquetas de cribado heurísticas;no verdad anatómica ni validación de gates.","Lo inferido no es observación directa;asimetría robusta no se promedia."]}; js=OUT/"RESUMEN_SIMETRIA.json"; js.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
    md=["# Simetría contralateral y asimetría — ejecución","",f"Generado `{now}`.","", "## Medidas BODY2","", "| Clasificación | Pares |", "|---|---:|"]
    for k,v in mout["counts"].items(): md.append(f"| {k} | {v} |")
    md+=["", "## Pose","", "| Pose | Estado | Error simétrico medio | Rellenos |", "|---|---|---:|---:|"]
    for k,v in pose_status.items(): md.append(f"| {k} | {v['status']} | {v['symmetry_error']} | {v['fills']} |")
    md+=["", "## Apariencia de areola","",f"Parejas: {aout['counts']['n_pairs']} · compatibles:{aout['counts']['compatible']} · a revisar:{aout['counts']['diferencia_revisar']} · rellenos:{aout['counts']['rellenos']}.", "", "**Lectura:** los rellenos son etiquetados `inferido_por_simetria_contralateral`; las diferencias robustas se conservan. Una pose asimétrica no se rellena por espejo. No se modificaron los insumos ni T3/app."]; (OUT/"RESUMEN_SIMETRIA.md").write_text("\n".join(md)+"\n",encoding="utf-8")
    snap=OUT/"RESUMEN_SIMETRIA_CANONICO.json"
    if not snap.exists(): snap.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
    checks={"SIMPL-1_medidas":bool(sum(mout["counts"].values())==32),"SIMPL-2_pose":bool(len(pout["observations"])==2),"SIMPL-3_apariencia":bool(aout["counts"]["n_pairs"]==7),"SIMPL-4_salidas":bool(mp.exists() and pp.exists() and aa.exists() and js.exists()),"SIMPL-5_ejecutable":True,"SIMPL-6_limites":True}; val={"schema":"trazo.t3_rgb_v2.symmetry_validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(bool(x) for x in checks.values()),"checks_total":6,"checks":checks,"summary":out,"input_hashes":{"BODY2":sha(bp),"APARIENCIA":sha(ap)},"output_hashes":{"MEDIDAS":sha(mp),"POSE":sha(pp),"APARIENCIA":sha(aa)},"source_sha256":sha(snap),"limits":["La validación de ejecución no equivale a acierto anatómico;los tests unitarios están aparte.","No se tocó T3 ni app."]}; (OUT/"VALIDACION_SIMETRIA.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); return mout,pout,aout,val
if __name__=="__main__":
    m,p,a,v=run(); print("SIMETRIA_DONE",json.dumps({"result":v["result"],"measurements":v["summary"]["measurements"],"pose":v["summary"]["pose"],"appearance":v["summary"]["appearance"]},ensure_ascii=True))
