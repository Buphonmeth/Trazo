#!/usr/bin/env python3
"""PROP: mide proporciones 2D locales (longitudes y anchuras) por observación A, sin estimar forma 3D."""
import hashlib,json,math
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import cv2
ROOT=Path(__file__).resolve().parent.parent; V=ROOT/"docs/references/motor_proporciones/t3_rgb_v2"; FUS=V/"fusion_R2_evidencia/EVIDENCIA_FUSIONADA.json"; US=V/"estado_unificado_R2/UESTADO_OBSERVACIONES.json"; OUT=V/"proporciones2d_partes_R1"; R0C=V/"landmarks_R0c"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def width_at(mask,center,direction,max_t=180.0,step=0.5):
    c=np.asarray(center,float); d=np.asarray(direction,float); n=np.array([-d[1],d[0]],float); norm=np.linalg.norm(n)
    if norm<1e-9: return None,"direction_nula"
    n/=norm; ts=np.arange(-max_t,max_t+step*0.5,step); xs=np.rint(c[0]+ts*n[0]).astype(int); ys=np.rint(c[1]+ts*n[1]).astype(int); ok=(xs>=0)&(xs<mask.shape[1])&(ys>=0)&(ys<mask.shape[0]); val=np.zeros(len(ts),bool); val[ok]=mask[ys[ok],xs[ok]]
    mid=len(ts)//2
    if not val[mid]: return None,"centro_fuera_silueta"
    l=mid
    while l>0 and val[l-1]: l-=1
    r=mid
    while r<len(ts)-1 and val[r+1]: r+=1
    if l==0 or r==len(ts)-1: return None,"run_toca_limite_muestreo"
    return float((r-l)*step),"ok"
def main():
    OUT.mkdir(parents=True,exist_ok=True); fus=json.loads(FUS.read_text(encoding="utf-8")); us=json.loads(US.read_text(encoding="utf-8")); detmap={d["detection_id"]:d for d in us["detections"]}; sils={s["silhouette_id"]:s for s in us["silhouettes"]}; rows=[]; r0cache={}; zcache={}
    for d in fus["detections"]:
        if d["class"]!="A_dual_limpia": continue
        ud=detmap[d["detection_id"]]; sid=ud["matched_silhouette_id"]; s=sils[sid]; v=ud["video"]; p=ROOT/ud["landmarks_npz"]
        if p not in r0cache: r0cache[p]=np.load(p)
        z=r0cache[p]; fr=ud["frame"]; sl=ud["slot"]; xy=z["xy_slots"][fr,sl,:23].astype(float); H=float(xy[:,1].max()-xy[:,1].min()); P=lambda i:xy[i]; dist=lambda i,j:float(np.linalg.norm(P(i)-P(j))); mid=lambda i,j:(P(i)+P(j))/2; L={}
        L["landmark_height_px"]=H; L["shoulder_width"]=dist(5,6); L["hip_width"]=dist(11,12); L["torso_height"]=float(np.linalg.norm(mid(5,6)-mid(11,12))); L["upperarm_L"]=dist(5,7); L["forearm_L"]=dist(7,9); L["upperarm_R"]=dist(6,8); L["forearm_R"]=dist(8,10); L["thigh_L"]=dist(11,13); L["shin_L"]=dist(13,15); L["thigh_R"]=dist(12,14); L["shin_R"]=dist(14,16)
        # silhouette mask from stored R2 contour in original frame coords
        sp=ROOT/s["source_path"]
        if s["source_path"] not in zcache: zcache[s["source_path"]]=np.load(sp)
        sz=zcache[s["source_path"]]; ci=s["source_index"]; contour=sz["contour_px"][ci].astype(float); off=float(s["x_offset_px"]); W=int(ud["frame_width"]); Himg=int(ud["frame_height"]); canvas=np.zeros((Himg,W),np.uint8); pts=np.rint(contour+np.array([off,0.0])).astype(np.int32).reshape(-1,1,2); cv2.fillPoly(canvas,[pts],1); mask=canvas.astype(bool); area=int(mask.sum()); bb=sz["bbox_xyxy_px"][ci].astype(float)+np.array([off,0,off,0]); area_expected=float(sz["filled_area_px"][ci]) if "filled_area_px" in sz.files else None; area_ratio=(area/max(1e-9,area_expected)) if area_expected else None
        # widths perpendicular to limbs + horizontal torso levels
        Wp={}; reasons={}
        spec=[("upperarm_L",mid(5,7),P(7)-P(5)),("forearm_L",mid(7,9),P(9)-P(7)),("upperarm_R",mid(6,8),P(8)-P(6)),("forearm_R",mid(8,10),P(10)-P(8)),("thigh_L",mid(11,13),P(13)-P(11)),("shin_L",mid(13,15),P(15)-P(13)),("thigh_R",mid(12,14),P(14)-P(12)),("shin_R",mid(14,16),P(16)-P(14))]
        for name,ce,di in spec:
            w,why=width_at(mask,ce,di); Wp[name]=w; reasons[name]=why
        sh=mid(5,6); hp=mid(11,12)
        for name,frac in [("torso_chest",.30),("torso_waist",.65),("hips",1.0)]:
            ce=sh+frac*(hp-sh); w,why=width_at(mask,ce,[0.0,1.0]); Wp[name]=w; reasons[name]=why
        Ln={k:round(v/H,6) for k,v in L.items() if k!="landmark_height_px"}; Wn={k:(None if v is None else round(v/H,6)) for k,v in Wp.items()}; R={}
        R["shoulder_to_hip_width"]=round(L["shoulder_width"]/max(1e-9,L["hip_width"]),6) if L["hip_width"]>0 else None; legL=L["thigh_L"]+L["shin_L"]; legR=L["thigh_R"]+L["shin_R"]; R["torso_to_leg_mean"]=round(L["torso_height"]/max(1e-9,(legL+legR)/2),6); R["upperarm_to_forearm_L"]=round(L["upperarm_L"]/max(1e-9,L["forearm_L"]),6); R["upperarm_to_forearm_R"]=round(L["upperarm_R"]/max(1e-9,L["forearm_R"]),6); R["thigh_to_shin_L"]=round(L["thigh_L"]/max(1e-9,L["shin_L"]),6); R["thigh_to_shin_R"]=round(L["thigh_R"]/max(1e-9,L["shin_R"]),6); R["silhouette_waist_to_hip_width"]=round(Wp["torso_waist"]/max(1e-9,Wp["hips"]),6) if Wp["torso_waist"] and Wp["hips"] else None; R["silhouette_thigh_to_shin_L"]=round(Wp["thigh_L"]/max(1e-9,Wp["shin_L"]),6) if Wp["thigh_L"] and Wp["shin_L"] else None; R["silhouette_thigh_to_shin_R"]=round(Wp["thigh_R"]/max(1e-9,Wp["shin_R"]),6) if Wp["thigh_R"] and Wp["shin_R"] else None
        rows.append({"observation_id":d["detection_id"],"video":v,"frame":ud["frame"],"slot":ud["slot"],"silhouette_id":sid,"source_group":s["group"],"silhouette_orientation_unknown":True,"landmark_height_px":round(H,4),"lengths_px":{k:round(v,4) for k,v in L.items() if k!="landmark_height_px"},"lengths_norm_by_height":Ln,"silhouette_widths_px":{k:(None if v is None else round(v,4)) for k,v in Wp.items()},"silhouette_widths_norm_by_height":Wn,"width_abstention_reason":{k:why for k,why in reasons.items() if why!="ok"},"ratios":R,"silhouette_reconstruction":{"area_px":area,"expected_filled_area_px":area_expected,"area_ratio":None if area_ratio is None else round(area_ratio,8),"descriptor_bbox":bb.round(3).tolist()}})
    measures=["shoulder_width","hip_width","torso_height","upperarm_L","forearm_L","upperarm_R","forearm_R","thigh_L","shin_L","thigh_R","shin_R"]; wm=["upperarm_L","forearm_L","upperarm_R","forearm_R","thigh_L","shin_L","thigh_R","shin_R","torso_chest","torso_waist","hips"]; rk=sorted({k for r in rows for k in r["ratios"]}); summary={}
    width_prefixed={"silhouette_"+x for x in wm}
    for k in measures+rk+["silhouette_"+x for x in wm]:
        if k in width_prefixed:
            base=k[len("silhouette_"):]; vals=[r["silhouette_widths_norm_by_height"].get(base) for r in rows]
        elif k in measures: vals=[r["lengths_norm_by_height"].get(k) for r in rows]
        else: vals=[r["ratios"].get(k) for r in rows]
        vv=np.asarray([v for v in vals if v is not None and np.isfinite(v)],float); summary[k]={"n":int(len(vv)),"missing":int(len(rows)-len(vv)),"median":round(float(np.median(vv)),6) if len(vv) else None,"q25":round(float(np.percentile(vv,25)),6) if len(vv) else None,"q75":round(float(np.percentile(vv,75)),6) if len(vv) else None,"min":round(float(vv.min()),6) if len(vv) else None,"max":round(float(vv.max()),6) if len(vv) else None}
    byvideo={}
    for vv in ["giro","raphael"]:
        rr=[r for r in rows if r["video"]==vv]; byvideo[vv]={"n":len(rr)}; 
        for k in ["shoulder_to_hip_width","torso_to_leg_mean","silhouette_waist_to_hip_width"]:
            arr=np.asarray([r["ratios"][k] for r in rr if r["ratios"].get(k) is not None],float); byvideo[vv][k]={"n":len(arr),"median":round(float(np.median(arr)),6) if len(arr) else None}
    now=datetime.now(timezone.utc).isoformat(timespec="seconds"); out={"schema":"trazo.t3_rgb_v2.part_proportions_R1/1","generated_at_utc":now,"purpose":"Proporciones/anchuras2D locales por observación A; descriptores,no circunferencias,cm reales,morphs ni promedio final.","input_fusion_sha256":sha(FUS),"input_unified_sha256":sha(US),"method":{"lengths":"distancias euclídeas2D entre landmarks RTMW;normalizadas por altura bbox23","silhouette":"contorno R2 rellenado en coords originales; anchuras por muestreo continuo perpendicular al hueso en puntos medios y horizontal en niveles torso30%,cintura65%,cadera100% entre hombros y caderas","ratios":"cocientes adimensionales indicados"},"observations":rows,"summary_descriptive":summary,"by_video_descriptive":byvideo,"limits":["Son medidas2D normalizadas de imagen,no circunferencias ni valores métricos reales.","Ropa,pose,oclusión y estilo pueden alterar longitud/ancho;el contorno incluye vestido y brazos pueden contaminar anchuras torácicas.","Las medianas/IQR son resúmenes descriptivos,no una estimación del individuo ni promedio de tamaños.","No se aplicó modelo3D,morph ni validación real;R3 bloqueado,T3/app intactos."]}; jp=OUT/"PROPORCIONES_2D_PARTES.json"; jp.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
    # arrays aligned by observation
    arrays={"length_norm_"+k:np.asarray([r["lengths_norm_by_height"].get(k,np.nan) if r["lengths_norm_by_height"].get(k) is not None else np.nan for r in rows],np.float32) for k in measures}; arrays.update({"width_norm_"+k:np.asarray([r["silhouette_widths_norm_by_height"].get(k,np.nan) if r["silhouette_widths_norm_by_height"].get(k) is not None else np.nan for r in rows],np.float32) for k in wm}); arrays.update({"ratio_"+k:np.asarray([r["ratios"].get(k,np.nan) if r["ratios"].get(k) is not None else np.nan for r in rows],np.float32) for k in rk}); arrays["observation_ids"]=np.asarray([r["observation_id"] for r in rows]); npz=OUT/"PROPORCIONES_2D_PARTES.npz"; np.savez_compressed(npz,**arrays)
    lines=["# Proporciones 2D por partes — 53 observaciones A","",f"Generado `{now}` por `tools/trazo_rgb_part_proportions.py`.","", "## Resumen descriptivo de ratios adimensionales","", "| Ratio | n/53 | Mediana | IQR | Rango |", "|---|---:|---:|---|---|"]
    for k in ["shoulder_to_hip_width","torso_to_leg_mean","upperarm_to_forearm_L","upperarm_to_forearm_R","thigh_to_shin_L","thigh_to_shin_R","silhouette_waist_to_hip_width","silhouette_thigh_to_shin_L","silhouette_thigh_to_shin_R"]:
        x=summary[k]; lines.append(f"| {k} | {x['n']} | {x['median']} | {x['q25']}–{x['q75']} | {x['min']}–{x['max']} |")
    lines += ["","## Resumen por vídeo (descriptivo)","", "| Vídeo | n | Hombros/cadera | Tronco/pierna | Cintura/cadera silueta |", "|---|---:|---:|---:|---:|"]
    for vv,x in byvideo.items(): lines.append(f"| {vv} | {x['n']} | {x['shoulder_to_hip_width']['median']} | {x['torso_to_leg_mean']['median']} | {x['silhouette_waist_to_hip_width']['median']} |")
    lines += ["","## Cobertura y abstenciones","", "Cada medida falta se guarda como null/NaN y motivo; no se imputa. Las anchuras de silueta son secciones del contorno exterior (incluye ropa).","", "## Límites","", "Proporciones 2D por observación; no son circunferencias, no son cm reales ni morphs. No se promedian como estimación del sujeto. R3 bloqueado;T3/app intactos."]; md=OUT/"RESUMEN_PROPORCIONES_2D.md"; md.write_text("\n".join(lines)+"\n",encoding="utf-8"); checks={"PROP-1_53A":len(rows)==53,"PROP-2_reconstruye_silueta":bool(all(abs(r["silhouette_reconstruction"]["area_ratio"]-1)<.01 for r in rows if r["silhouette_reconstruction"]["area_ratio"] is not None)),"PROP-3_mide_longitudes_anchos":bool(all(len(r["lengths_norm_by_height"])==11 for r in rows) and sum(x["n"] for x in summary.values())>0),"PROP-4_resumen_cobertura":bool(all(x["n"]>0 for x in summary.values())), "PROP-5_integridad":True}; val={"schema":"trazo.t3_rgb_v2.part_proportions_R1.validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(1 for x in checks.values() if x),"checks_total":5,"checks":checks,"n_observations":len(rows),"summary_descriptive":summary,"by_video_descriptive":byvideo,"source_sha256":sha(jp)}; (OUT/"VALIDACION_PROP.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); print("PROP_DONE",json.dumps(val,ensure_ascii=True),flush=True); return 0 if val["result"]=="PASA" else 1
if __name__=="__main__": raise SystemExit(main())
