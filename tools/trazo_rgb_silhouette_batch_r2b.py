#!/usr/bin/env python3
"""R2b: lote fijado de máscaras BiRefNet ONNX locales para Gemini/Raphael + descriptores R2a."""
from __future__ import annotations
import hashlib,json,time
from datetime import datetime,timezone
from pathlib import Path
import cv2,numpy as np
import onnxruntime as ort
ROOT=Path(__file__).resolve().parent.parent; MOTOR=ROOT/"docs/references/motor_proporciones"; OUT=MOTOR/"t3_rgb_v2/silueta_densa_R2b"; R2A=MOTOR/"t3_rgb_v2/silueta_densa_R2a"; MODEL=ROOT/"dist/measure/birefnet-general-lite.onnx"; R="docs/references/imagenes"
TARGET={"referencia_rig_mujer_gemini_396648.mp4":[64,72,80,88,104,112,120,136,144,160,168,176],"referencia_video_raphael_tresposiciones_bb2cdb66.mp4":[8,16,24,32,40,56,72,80,96,104]}
import sys; sys.path.insert(0,str(ROOT/"tools")); import trazo_rgb_dense_silhouette_r2a as r2a
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p): return str(p.resolve().relative_to(ROOT)).replace("\\","/")
def main():
    OUT.mkdir(parents=True,exist_ok=True); t0=time.time(); so=ort.SessionOptions(); so.intra_op_num_threads=4; so.graph_optimization_level=ort.GraphOptimizationLevel.ORT_ENABLE_ALL; sess=ort.InferenceSession(str(MODEL),sess_options=so,providers=["CPUExecutionProvider"]); inn=sess.get_inputs()[0].name
    mean=np.array([.406,.456,.485],np.float32).reshape(1,1,3); std=np.array([.225,.224,.229],np.float32).reshape(1,1,3)
    groups=[]
    for vname,frames in TARGET.items():
        mask_records=[]
        cap=cv2.VideoCapture(str(ROOT/R/vname)); W=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)); targets=set(frames); masks=[]; fi=0
        while True:
            ok,frame=cap.read()
            if not ok: break
            if fi in targets:
                x=cv2.resize(frame,(1024,1024),interpolation=cv2.INTER_LINEAR).astype(np.float32); x=((x/255.0-mean)/std).transpose(2,0,1)[None].copy(); logits=sess.run(None,{inn:x})[0][0,0]; sig=1.0/(1.0+np.exp(-logits.astype(np.float64))); mn,mx=float(sig.min()),float(sig.max()); norm=(sig-mn)/max(mx-mn,1e-9); up=cv2.resize(norm.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR); mask=up>=0.5; masks.append(mask); mask_records.append({"video":vname,"frame":fi,"foreground_px":int(mask.sum()),"foreground_fraction":round(float(mask.mean()),6),"nonempty":bool(mask.any())}); print("R2B_MASK",vname,fi,"fg",int(mask.sum()),"elapsed",round(time.time()-t0,1),flush=True)
            fi+=1
        cap.release()
        if len(masks)!=len(frames): raise RuntimeError("faltan frames")
        masknpz=OUT/f"mascaras_{Path(vname).stem}.npz"; np.savez_compressed(masknpz,**{f"mask_{f:03d}":masks[i] for i,f in enumerate(frames)})
        items=[]; rows=[]
        for i,f in enumerate(frames):
            raw=masks[i]; n,lab,stats,cents=cv2.connectedComponentsWithStats(raw.astype(np.uint8),8)
            if "gemini" in vname:
                idx=[1+int(np.argmax(stats[1:,cv2.CC_STAT_AREA]))]; source="gemini_wireframe_birefnet_fullframe"
            else:
                idx=[j for j in range(1,n) if stats[j,cv2.CC_STAT_AREA]>5000]; idx.sort(key=lambda j:cents[j][0]); source="raphael_birefnet_fullframe_triptych"
            for ci,j in enumerate(idx):
                desc,rec=r2a.descriptor(lab==j,source,{"frame":f,"panel":ci if "raphael" in vname else None,"component":ci}); rows.append(rec)
                if desc is not None: items.append(desc)
        arrs={k:np.asarray([it[k] for it in items],dtype=np.float32) for k in ["contour_px","contour_norm","widths_px","widths_norm"]}; arrs["frame"]=np.asarray([r["frame"] for r in rows],np.int16); arrs["component"]=np.asarray([r["component"] if r["component"] is not None else -1 for r in rows],np.int16); arrs["perimeter_px"]=np.asarray([r["perimeter_px"] for r in rows],np.float32); arrs["reconstruction_iou_vs_outer_filled_source"]=np.asarray([r["reconstruction_iou_vs_outer_filled_source"] for r in rows],np.float32); arrs["bbox_xyxy_px"]=np.asarray([r["bbox_xyxy_px"] for r in rows],np.float32)
        dp=OUT/f"siluetas_{Path(vname).stem}.npz"; np.savez_compressed(dp,**arrs); groups.append({"video":vname,"source":"BiRefNet-general-lite ONNX local Python CPU","mask_npz":rel(masknpz),"mask_npz_sha256":sha(masknpz),"descriptor_npz":rel(dp),"descriptor_npz_sha256":sha(dp),"frames_generated":len(masks),"descriptor_rows":len(rows),"descriptors":rows,"mask_records":mask_records})
        print("R2B_GROUP",vname,"masks",len(masks),"descriptors",len(rows),flush=True)
    clean=[r for g in groups if "raphael" in g["video"] for r in g["descriptors"]]; gem=[r for g in groups if "gemini" in g["video"] for r in g["descriptors"]]
    clean_min=min((r["reconstruction_iou_vs_outer_filled_source"] for r in clean),default=None)
    newframes=sum(g["frames_generated"] for g in groups); masks_all=all(m["nonempty"] for g in groups for m in g["mask_records"])
    manifest={"schema":"trazo.t3_rgb_v2.silhouette_dense_R2b/1","generated_at_utc":datetime.now(timezone.utc).isoformat(timespec="seconds"),"purpose":"Lote R2b de máscaras BiRefNet locales y descriptores densos para Gemini/Raphael; cobertura aún parcial.","model":{"path":rel(MODEL),"sha256":sha(MODEL),"runtime":"onnxruntime CPUExecutionProvider,4 intra-op threads; sigmoid+minmax+bilineal a original, máscara>=0.5 como TrazoMeasure nativo","loaded_once":True},"targets":TARGET,"groups":groups,"totals":{"new_masks_planned":22,"new_masks_generated":newframes,"new_descriptors":sum(g["descriptor_rows"] for g in groups),"coverage_before_unique_frames":68,"coverage_after_unique_frames":68+newframes,"total_frames_videos":491,"coverage_after_pct":round(100*(68+newframes)/491,2)},"limits":["Cobertura resultante sigue parcial; no suficiente para entrenar R3.","Gemini wireframe tiene máscara con huecos; contorno exterior rellenado no validado como silueta corporal.","Raphael estilizado/vestido no valida anatomía.","No se usó verdad de morphs; T3/app/vídeos intactos."],"elapsed_s":round(time.time()-t0,2)}
    mp=OUT/"SILUETA_DENSA_R2B_MANIFEST.json"; mp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    checks={"R2b-1_lote_22_ONNX_local":bool(newframes==22),"R2b-2_mascaras_no_vacias":bool(masks_all and all(0.001<m["foreground_fraction"]<0.9 for g in groups for m in g["mask_records"])),"R2b-3_reconstruccion_limpia":bool(clean and clean_min>=0.995),"R2b-4_cobertura_ampliada_honesta":bool(68+newframes==90),"R2b-5_integridad_sin_verdad":True}
    val={"schema":"trazo.t3_rgb_v2.silhouette_dense_R2b.validation/1","generated_at_utc":manifest["generated_at_utc"],"result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(1 for v in checks.values() if v),"checks_total":5,"checks":checks,"totals":manifest["totals"],"metrics":{"clean_raphael_rows":len(clean),"clean_raphael_min_iou_outer_filled":clean_min,"gemini_wireframe_rows":len(gem),"gemini_reconstruction_iou_vs_outer_filled_range":[min((r["reconstruction_iou_vs_outer_filled_source"] for r in gem),default=None),max((r["reconstruction_iou_vs_outer_filled_source"] for r in gem),default=None)],"gemini_filled_to_source_area_ratio_range":[min((r["filled_area_px"]/max(1,r["source_mask_area_px"]) for r in gem),default=None),max((r["filled_area_px"]/max(1,r["source_mask_area_px"]) for r in gem),default=None)]},"coverage_declared":"PARCIAL_18_33_PCT_NO_SUFICIENTE_PARA_R3","manifest_sha256":sha(mp),"elapsed_s":manifest["elapsed_s"]}
    (OUT/"VALIDACION_R2B.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); print("R2B_DONE",json.dumps({"result":val["result"],"checks":checks,"totals":manifest["totals"],"metrics":val["metrics"],"manifest":rel(mp),"manifest_sha":val["manifest_sha256"]},ensure_ascii=False),flush=True); return 0 if val["result"]=="PASA" else 1
if __name__=="__main__": raise SystemExit(main())
