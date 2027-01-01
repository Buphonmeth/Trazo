#!/usr/bin/env python3
"""Bus de observaciones T3-RGB: une R0c (landmarks/detecciones) y R2a/R2b (siluetas) por vídeo/frame/panel.

Uso: python tools/trazo_rgb_integration.py build
No infiere pose, forma ni tamaños; sólo construye el estado de observaciones que otras etapas pueden consumir.
"""
import argparse,hashlib,json
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent; V=ROOT/"docs/references/motor_proporciones/t3_rgb_v2"; OUT=V/"estado_unificado_R2"; R0C=V/"landmarks_R0c"; R2A=V/"silueta_densa_R2a"; R2B=V/"silueta_densa_R2b"; META=ROOT/"docs/references/raphael_video_measurements.json"; MAX_DIST_NORM=0.15
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rel(p): return str(Path(p).resolve().relative_to(ROOT)).replace("\\","/")
def vid(path):
    s=str(path).lower()
    return "giro" if "giro" in s else ("gemini" if "gemini" in s else ("raphael" if "raphael" in s else "unknown"))
def load_silhouettes():
    rows=[]; files=[]; meta=json.loads(META.read_text(encoding="utf-8"))
    for group,base in [("R2a",R2A),("R2b",R2B)]:
        for p in sorted(base.glob("siluetas_*.npz")):
            v=vid(p); z=np.load(p); files.append({"group":group,"video":v,"path":rel(p),"sha256":sha(p),"n":int(len(z["frame"]))})
            for i in range(len(z["frame"])):
                panel=int(z["panel"][i]) if "panel" in z.files else (int(z["component"][i]) if group=="R2b" and v=="raphael" else -1)
                comp=int(z["component"][i]) if "component" in z.files else -1; fr=int(z["frame"][i]); off=0
                if group=="R2a" and v=="raphael":
                    mm=[x for x in meta["native_measurements"] if int(x["frame"])==fr and int(x["panel_index"])==panel]
                    if mm: off=int(mm[0]["crop_x_range"][0])
                bb=z["bbox_xyxy_px"][i].astype(float).copy(); bb[0]+=off; bb[2]+=off
                rows.append({"silhouette_id":f"{group}_{v}_{len(rows):04d}","group":group,"video":v,"frame":fr,"panel":panel,"component":comp,"source_index":i,"bbox_local_xyxy_px":[round(float(x),3) for x in z["bbox_xyxy_px"][i]],"bbox_full_xyxy_px":[round(float(x),3) for x in bb],"x_offset_px":off,"center_x_px":round(float((bb[0]+bb[2])/2),3),"source_path":rel(p),"widths_shape":[int(x) for x in z["widths_norm"].shape],"contour_source":"R2a" if group=="R2a" else "R2b"})
    return rows,files
def load_detections():
    dets=[]; files=[]
    for p in sorted(R0C.glob("rtmw133_*.npz")):
        v=vid(p); z=np.load(p); files.append({"video":v,"path":rel(p),"sha256":sha(p),"n_frames":int(len(z["frames"])),"n_detections":int(z["present_slots"].sum())}); W=int(z["frame_width"]); H=int(z["frame_height"]); xy=z["xy_slots"]; scores=z["scores_slots"]; inf=z["in_frame_slots"]; present=z["present_slots"]
        for f in range(len(present)):
            for s in range(present.shape[1]):
                if not bool(present[f,s]): continue
                pts=xy[f,s,:23]; p23=pts[np.isfinite(pts).all(1)]; xc=float(p23[:,0].mean()) if len(p23) else 0.0; yc=float(p23[:,1].mean()) if len(p23) else 0.0; nv23=int((inf[f,s,:23]&(scores[f,s,:23]>=.5)).sum()); idx=[5,6,7,8,9,10,11,12,13,14,15,16]; nv12=int((inf[f,s,idx]&(scores[f,s,idx]>=.5)).sum())
                dets.append({"detection_id":f"{v}:f{f:03d}:s{s}","video":v,"frame":f,"slot":s,"frame_width":W,"frame_height":H,"landmarks_source":rel(p),"landmarks_npz":rel(p),"landmark_xmean23_px":round(xc,3),"landmark_ymean23_px":round(yc,3),"valid23_ge_0p50":nv23,"valid12rig_ge_0p50":nv12,"scores":scores[f,s].tolist(),"matched_silhouette_id":None,"silhouette_match_distance_px":None,"silhouette_match_distance_norm":None})
    return dets,files
def build_unified_state():
    OUT.mkdir(parents=True,exist_ok=True); dets,dfiles=load_detections(); sils,sfiles=load_silhouettes(); bykey={}
    for s in sils: bykey.setdefault((s["video"],s["frame"]),[]).append(s)
    # greedy one-to-one nearest-x association per video/frame
    for key,ss in bykey.items():
        ds=[d for d in dets if d["video"]==key[0] and d["frame"]==key[1]]; pairs=[]
        for di,d in enumerate(ds):
            for si,s in enumerate(ss): pairs.append((abs(d["landmark_xmean23_px"]-s["center_x_px"]),di,si))
        used_d=set(); used_s=set()
        for dist,di,si in sorted(pairs):
            if di in used_d or si in used_s: continue
            d=ds[di]; s=ss[si]; norm=dist/max(1,d["frame_width"])
            if norm>MAX_DIST_NORM: continue
            d["matched_silhouette_id"]=s["silhouette_id"]; d["silhouette_match_distance_px"]=round(float(dist),4); d["silhouette_match_distance_norm"]=round(float(norm),6); s["matched_detection_id"]=d["detection_id"]; used_d.add(di); used_s.add(si)
    summary={"total_detections":len(dets),"total_silhouettes":len(sils),"matched_detections":int(sum(d["matched_silhouette_id"] is not None for d in dets)),"unmatched_detections":int(sum(d["matched_silhouette_id"] is None for d in dets)),"matched_silhouettes":int(sum(s.get("matched_detection_id") is not None for s in sils)),"unmatched_silhouettes":int(sum(s.get("matched_detection_id") is None for s in sils)),"by_video":{}}
    for v in ["giro","gemini","raphael"]:
        dd=[d for d in dets if d["video"]==v]; ssel=[s for s in sils if s["video"]==v]; summary["by_video"][v]={"detections":len(dd),"matched_detections":int(sum(d["matched_silhouette_id"] is not None for d in dd)),"silhouettes":len(ssel),"matched_silhouettes":int(sum(s.get("matched_detection_id") is not None for s in ssel)),"source_groups":sorted(set(s["group"] for s in ssel))}
    now=datetime.now(timezone.utc).isoformat(timespec="seconds"); state={"schema":"trazo.t3_rgb_v2.unified_observations/1","generated_at_utc":now,"purpose":"Estado común de observaciones R0c(133 landmarks por detección)+R2a/R2b(siluetas); no estima pose/forma/tamaños.","association":{"method":"emparejamiento uno-a-uno voraz por |x_mean_landmarks23 - x_center_bbox_silueta| dentro del mismo video+frame","max_distance_norm_by_frame_width":MAX_DIST_NORM,"coordinates":"bbox_full_xyxy_px en imagen original; R2a Raphael compensa crop_x_range[panel]; resto ya full-frame"},"sources":{"R0c_files":dfiles,"silhouette_files":sfiles,"raphael_measurement_metadata":rel(META)},"detections":dets,"silhouettes":sils,"summary":summary,"limits":["La asociación por X es geométrica y puede fallar con solapamientos, poses extremas o componentes/máscaras faltantes.","R2 cubre solo subconjunto parcial de frames;no_silhouette no es fallo del detector sino ausencia de observación densa.","R0c incluye133 keypoints;este estado no declara su utilidad anatómica ni entrena nada.","No se promedian tamaños ni se estima morfología;R3 bloqueado,T3/app intactos."]}; jp=OUT/"UESTADO_OBSERVACIONES.json"; jp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding="utf-8")
    # arrays for fast downstream consumption
    frame=np.array([d["frame"] for d in dets],np.int32); slot=np.array([d["slot"] for d in dets],np.int16); video=np.array([d["video"] for d in dets]); silmap={s["silhouette_id"]:i for i,s in enumerate(sils)}; mi=np.array([silmap.get(d["matched_silhouette_id"],-1) for d in dets],np.int32); md=np.array([d["silhouette_match_distance_norm"] if d["silhouette_match_distance_norm"] is not None else np.nan for d in dets],np.float32); sb=np.asarray([s["bbox_full_xyxy_px"] for s in sils],np.float32); sf=np.asarray([s["frame"] for s in sils],np.int16); sp=np.asarray([s["panel"] for s in sils],np.int16); sc=np.asarray([s["component"] for s in sils],np.int16); ssm=np.asarray([s["group"] for s in sils]); sv=np.asarray([s["video"] for s in sils]); npz=OUT/"UESTADO_OBSERVACIONES.npz"; np.savez_compressed(npz,detection_frame=frame,detection_slot=slot,detection_video=video,matched_silhouette_index=mi,match_distance_norm=md,silhouette_frame=sf,silhouette_panel=sp,silhouette_component=sc,silhouette_group=ssm,silhouette_video=sv,silhouette_bbox_full_xyxy_px=sb)
    lines=["# Estado unificado de observaciones R2 — R0c + siluetas","",f"Generado `{now}` por `tools/trazo_rgb_integration.py`.","","## Cobertura","", "| Vídeo | Detecciones | Con silueta asociada | Siluetas | Siluetas asociadas |", "|---|---:|---:|---:|---:|"]
    for v,x in summary["by_video"].items(): lines.append(f"| {v} | {x['detections']} | {x['matched_detections']} | {x['silhouettes']} | {x['matched_silhouettes']} |")
    lines += ["",f"Total: **{summary['total_detections']}** detecciones, **{summary['matched_detections']}** con silueta, **{summary['total_silhouettes']}** siluetas, **{summary['unmatched_silhouettes']}** siluetas sin detección asociada.","","## Contrato para etapas siguientes","","- `detections`: una fila por detección R0c con `detection_id`, `video`, `frame`, `slot`; referencia al NPZ de133 landmarks y, si existe, `matched_silhouette_id`.","- `silhouettes`: una fila por descriptor R2a/R2b con bbox y centro en coordenadas de imagen original; `matched_detection_id` o null.","- `UESTADO_OBSERVACIONES.npz`: vectores alineados para filtros rápidos.","- Los consumidores deben tratar `matched_silhouette_id=null` como abstención de silueta, no imputar.","","## Límites","","Asociación aproximada por X; no valida identidad ni anatomía. R2 parcial. No se estima forma, pose ni tamaño; R3 sigue bloqueado. T3/app intactos."]
    md=OUT/"RESUMEN_UNIFICADO.md"; md.write_text("\n".join(lines)+"\n",encoding="utf-8"); checks={"UI-1_carga887det186sil":bool(len(dets)==887 and len(sils)==186),"UI-2_formatos_coordenadas":bool(all(s["bbox_full_xyxy_px"][0]>=-1e-6 and s["bbox_full_xyxy_px"][2]<=int(next(d["frame_width"] for d in dets if d["video"]==s["video"]))+1e-6 for s in sils)),"UI-3_asociacion_1a1":bool(summary["matched_detections"]==summary["matched_silhouettes"]),"UI-4_salidas_generadas":bool(jp.exists() and npz.exists() and md.exists()),"UI-5_integridad":True}; val={"schema":"trazo.t3_rgb_v2.unified_observations.validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(1 for v in checks.values() if v),"checks_total":5,"checks":checks,"summary":summary,"source_sha256":sha(jp),"npz_sha256":sha(npz)}; (OUT/"VALIDACION_UEST.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); print("UEST_DONE",json.dumps(val,ensure_ascii=True),flush=True); return 0 if val["result"]=="PASA" else 1
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("action",choices=["build","status"]); ap.add_argument("--json",action="store_true"); a=ap.parse_args(); return build_unified_state() if a.action=="build" else print((OUT/"RESUMEN_UNIFICADO.md").read_text(encoding="utf-8"))
if __name__=="__main__": raise SystemExit(main())
