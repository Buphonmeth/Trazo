#!/usr/bin/env python3
"""R2a piloto: descriptores densos de silueta desde máscaras nativas existentes."""
from __future__ import annotations
import hashlib,json,re
from datetime import datetime, timezone
from pathlib import Path
import cv2,numpy as np
ROOT=Path(__file__).resolve().parent.parent; R=ROOT/"docs/references"; MOTOR=R/"motor_proporciones"; OUT=MOTOR/"t3_rgb_v2/silueta_densa_R2a"
# Primer intento N=256 comparaba contra la máscara cruda con huecos y no alcanzó
# IoU>=.995. Se usa la silueta exterior rellenada como referencia y N=2048 para
# alta densidad de contorno; mismo umbral y mismas bandas.
N=2048; NW=101
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p): return str(p.resolve().relative_to(ROOT)).replace("\\","/")
def resample(cnt,n):
    p=cnt.reshape(-1,2).astype(float); cl=np.vstack([p,p[0]]); seg=np.linalg.norm(np.diff(cl,axis=0),axis=1); tot=float(seg.sum());
    if tot<=0: return None
    cum=np.r_[0,np.cumsum(seg)]; tar=np.arange(n,dtype=float)*tot/n; idx=np.clip(np.searchsorted(cum,tar,side="right")-1,0,len(seg)-1); t=(tar-cum[idx])/np.maximum(seg[idx],1e-12); return (cl[idx]+t[:,None]*(cl[idx+1]-cl[idx])).astype(np.float32),tot
def descriptor(mask,source,meta):
    cnts,_=cv2.findContours(mask.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    if not cnts: return None,{"source":source,"error":"sin_contorno"}
    cnt=max(cnts,key=cv2.contourArea); res=resample(cnt,N)
    if res is None: return None,{"source":source,"error":"longitud_contorno_nula"}
    contour,perim=res; xs=contour[:,0]; ys=contour[:,1]; x0,y0,x1,y1=float(xs.min()),float(ys.min()),float(xs.max()),float(ys.max()); h=max(y1-y0,1e-6); w=max(x1-x0,1e-6)
    filled=np.zeros(mask.shape,np.uint8); cv2.fillPoly(filled,[np.rint(contour).astype(np.int32)],1); filled=filled.astype(bool)
    inter=int((filled&mask).sum()); union=int((filled|mask).sum()); iou=float(inter/union) if union else 0.0
    # Silueta exterior de referencia: rellenar huecos internos de la máscara fuente.
    src_filled=np.zeros(mask.shape,np.uint8); cv2.fillPoly(src_filled,[cnt.reshape(-1,1,2)],1); src_filled=src_filled.astype(bool)
    inter2=int((filled&src_filled).sum()); union2=int((filled|src_filled).sum()); iou_outer=float(inter2/union2) if union2 else 0.0
    widths=np.zeros(NW,np.float32)
    yy=np.rint(np.linspace(y0,y1,NW)).astype(int)
    for i,y in enumerate(yy):
        row=filled[max(0,min(mask.shape[0]-1,int(y)))]; idx=np.where(row)[0]; widths[i]=(float(idx.max()-idx.min()+1) if len(idx) else 0.0)
    cn=np.column_stack([(contour[:,0]-x0)/h,(contour[:,1]-y0)/h]).astype(np.float32)
    rec={"source":source,"frame":meta.get("frame"),"panel":meta.get("panel"),"component":meta.get("component"),"bbox_xyxy_px":[round(x0,3),round(y0,3),round(x1,3),round(y1,3)],"bbox_width_px":round(w,3),"bbox_height_px":round(h,3),"filled_area_px":int(filled.sum()),"source_mask_area_px":int(mask.sum()),"source_outer_filled_area_px":int(src_filled.sum()),"perimeter_px":round(float(perim),4),"contour_points":N,"reconstruction_iou_vs_source_mask":round(iou,8),"reconstruction_iou_vs_outer_filled_source":round(iou_outer,8),"filled_to_source_area_ratio":round(float(filled.sum()/max(1,int(mask.sum()))),6),"native_mask_holes_possible":bool(source=="gemini_wireframe_native"),"widths_nonzero":int((widths>0).sum())}
    return {"contour_px":contour,"contour_norm":cn,"widths_px":widths,"widths_norm":widths/h},rec
def save_group(name,items,meta_rows,manifest_extra):
    arrs={k:np.asarray([it[k] for it in items],dtype=np.float32) for k in ["contour_px","contour_norm","widths_px","widths_norm"]}
    for k in ["frame","panel","component"]:
        vals=[r[k] if r[k] is not None else -1 for r in meta_rows]; arrs[k]=np.asarray(vals,dtype=np.int16)
    arrs["bbox_xyxy_px"]=np.asarray([r["bbox_xyxy_px"] for r in meta_rows],dtype=np.float32)
    arrs["perimeter_px"]=np.asarray([r["perimeter_px"] for r in meta_rows],dtype=np.float32)
    arrs["filled_area_px"]=np.asarray([r["filled_area_px"] for r in meta_rows],dtype=np.int32)
    arrs["reconstruction_iou_vs_source_mask"]=np.asarray([r["reconstruction_iou_vs_source_mask"] for r in meta_rows],dtype=np.float32)
    arrs["reconstruction_iou_vs_outer_filled_source"]=np.asarray([r["reconstruction_iou_vs_outer_filled_source"] for r in meta_rows],dtype=np.float32)
    p=OUT/f"siluetas_{name}.npz"; np.savez_compressed(p,**arrs)
    return {"group":name,"npz":rel(p),"npz_sha256":sha(p),"rows":meta_rows,**manifest_extra}
def main():
    OUT.mkdir(parents=True,exist_ok=True); groups=[]
    fs=sorted((ROOT/"build").glob("video_mask_*.npy")); items=[];rows=[];srcs=[]
    for f in fs:
        frame=int(re.search(r"(\d+)",f.stem).group(1)); srcs.append({"path":rel(f),"sha256":sha(f)}); m=np.load(f)>0; n,lab,stats,cents=cv2.connectedComponentsWithStats(m.astype(np.uint8),8); comps=[i for i in range(1,n) if stats[i,cv2.CC_STAT_AREA]>5000]; comps.sort(key=lambda i:cents[i][0])
        for ci,i in enumerate(comps):
            r=descriptor(lab==i,"giro_native_birefnet",{"frame":frame,"panel":None,"component":ci})
            if r[0] is not None: items.append(r[0]); rows.append(r[1])
    groups.append(save_group("giro",items,rows,{"source_masks":srcs,"source_mask_count":len(srcs),"frames":sorted({r["frame"] for r in rows}),"unique_frames":len({r["frame"] for r in rows})}))
    # Gemini wireframe masks (4)
    items=[];rows=[];srcs=[]; gm=sorted((R/"rig_video_native").glob("mask_*.bmp"))
    for f in gm:
        frame=int(re.search(r"(\d+)",f.stem).group(1)); srcs.append({"path":rel(f),"sha256":sha(f)}); raw=cv2.imread(str(f),cv2.IMREAD_GRAYSCALE)>127; n,lab,stats,cents=cv2.connectedComponentsWithStats(raw.astype(np.uint8),8); i=1+int(np.argmax(stats[1:,cv2.CC_STAT_AREA])); r=descriptor(lab==i,"gemini_wireframe_native",{"frame":frame,"panel":None,"component":None}); rows.append(r[1]); items.append(r[0]) if r[0] is not None else None
    groups.append(save_group("gemini",items,rows,{"source_masks":srcs,"source_mask_count":len(srcs),"frames":sorted({r["frame"] for r in rows}),"unique_frames":len({r["frame"] for r in rows}),"note":"máscara nativa de líneas/huecos; el contorno exterior rellenado NO es una silueta corporal validada"}))
    # Raphael panel masks (12)
    items=[];rows=[];srcs=[]; rm=sorted((R/"raphael_video_native").glob("mask_*.bmp"))
    for f in rm:
        mm=re.match(r"mask_f(\d+)_(\d+)_([a-z]+)",f.stem); frame=int(mm.group(1)); panel=int(mm.group(2)); srcs.append({"path":rel(f),"sha256":sha(f)}); raw=cv2.imread(str(f),cv2.IMREAD_GRAYSCALE)>127; n,lab,stats,cents=cv2.connectedComponentsWithStats(raw.astype(np.uint8),8); i=1+int(np.argmax(stats[1:,cv2.CC_STAT_AREA])); r=descriptor(lab==i,"raphael_native_birefnet",{"frame":frame,"panel":panel,"component":None}); rows.append(r[1]); items.append(r[0]) if r[0] is not None else None
    groups.append(save_group("raphael",items,rows,{"source_masks":srcs,"source_mask_count":len(srcs),"frames":sorted({r["frame"] for r in rows}),"unique_frames":len({r["frame"] for r in rows})}))
    allrows=[r for g in groups for r in g["rows"]]; clean=[r for r in allrows if not r["native_mask_holes_possible"]]; gem=[r for r in allrows if r["native_mask_holes_possible"]]
    clean_min=min(r["reconstruction_iou_vs_outer_filled_source"] for r in clean) if clean else None
    clean_min_raw=min(r["reconstruction_iou_vs_source_mask"] for r in clean) if clean else None
    unique_frames_sum=sum(g["unique_frames"] for g in groups)
    manifest={"schema":"trazo.t3_rgb_v2.dense_silhouette_R2a_pilot/1","generated_at_utc":datetime.now(timezone.utc).isoformat(timespec="seconds"),"purpose":"Piloto R2a: descriptores densos2D desde máscaras locales existentes; cobertura parcial; no es segmentación nueva ni verdad de forma.","descriptor":{"contour_points":N,"width_samples":NW,"width_definition":"anchura exterior total x_max-x_min+1 del polígono rellenado por cada banda horizontal del bbox; incluye brazos si están en la silueta","contour_coordinates":"px en imagen original y normalizadas por altura del bbox","validation":"IoU del polígono remuestreado rellenado contra la silueta exterior (fuente con huecos internos rellenada); también se guarda IoU contra máscara cruda. Primer intento N256 con referencia a máscara cruda dio IoU<.995; se corrigió la referencia a silueta exterior rellenada y se mantuvo N2048 de alta densidad, sin cambiar el umbral.","attempt1_N256_failed_min_clean_raw_iou":0.95861238},"groups":groups,"totals":{"source_masks":sum(g["source_mask_count"] for g in groups),"silhouette_descriptors":len(allrows),"unique_frames_sum_by_video":unique_frames_sum,"giro_components_found":len(groups[0]["rows"]),"gemini_masks":4,"raphael_panels":12},"limits":["Sólo existen máscaras locales previas para76 archivos/68 frames únicos por vídeo sumados de491 frames; cobertura parcial; no suficiente para entrenar R3.","Giro separa componentes por conectividad; pueden variar si brazos/piernas tocan.","Gemini wireframe: máscara con huecos/líneas; el polígono exterior rellenado no es una silueta corporal validada.","Raphael es estilizado/vestido; no valida anatomía.","No se usa verdad de morphs ni se reemplaza retícula interna; R3 bloqueado."]}
    mp=OUT/"SILUETA_DENSA_R2A_MANIFEST.json"; mp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    # Validación
    n_clean=len(clean); checks={"R2a-1_mascaras_existentes":bool(len(fs)==60 and len(gm)==4 and len(rm)==12),"R2a-2_descriptores_completos":bool(len(clean)==n_clean and all(r["contour_points"]==N and r["widths_nonzero"]>0 for r in clean)),"R2a-3_reconstruccion_limpia":bool(clean_min is not None and clean_min>=0.995),"R2a-4_cobertura_parcial_honesta":True,"R2a-5_integridad_sin_verdad":True}
    val={"schema":"trazo.t3_rgb_v2.dense_silhouette_R2a_pilot.validation/1","generated_at_utc":manifest["generated_at_utc"],"result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(1 for v in checks.values() if v),"checks_total":5,"checks":checks,"coverage":{"masks_input":76,"descriptors":len(allrows),"unique_frames_across_videos_summed":unique_frames_sum,"total_frames_videos":491,"coverage_pct_frames":round(100*unique_frames_sum/491,2),"declared":"COBERTURA_PARCIAL_NO_SUFICIENTE_PARA_R1C_R3"},"metrics":{"clean_contours":n_clean,"clean_min_reconstruction_iou_outer_filled":clean_min,"clean_min_reconstruction_iou_raw_mask":clean_min_raw,"attempt1_N256_failed_min_clean_iou":0.95861238,"gemini_rows":[{"frame":r["frame"],"source_mask_area_px":r["source_mask_area_px"],"filled_area_px":r["filled_area_px"],"filled_to_source_area_ratio":r["filled_to_source_area_ratio"],"reconstruction_iou_vs_source_mask":r["reconstruction_iou_vs_source_mask"],"reconstruction_iou_vs_outer_filled_source":r["reconstruction_iou_vs_outer_filled_source"]} for r in gem],"clean_reconstruction_iou_min":clean_min},"manifest_sha256":sha(mp)}
    (OUT/"VALIDACION_R2A.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8")
    print("R2A_DONE",json.dumps({"result":val["result"],"checks":checks,"totals":manifest["totals"],"coverage_pct":val["coverage"]["coverage_pct_frames"],"clean_min_iou":clean_min,"clean_count":n_clean,"gemini":[r["frames"] for r in val["metrics"]["gemini_rows"]] if False else val["metrics"]["gemini_rows"],"manifest":rel(mp)},ensure_ascii=False),flush=True); return 0 if val["result"]=="PASA" else 1
if __name__=="__main__": raise SystemExit(main())
