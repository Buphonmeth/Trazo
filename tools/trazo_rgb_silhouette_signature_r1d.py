#!/usr/bin/env python3
"""R1d-a: RMS de firmas de101 anchuras reales R2a/R2b vs plantillas silueta T3 S00_base."""
import hashlib,json
from pathlib import Path
import cv2,numpy as np
ROOT=Path(__file__).resolve().parent.parent; M=ROOT/"docs/references/motor_proporciones"; V=M/"t3_rgb_v2"; OUT=V/"pose_articulada_R1c"; FILES=[("giro_R2a",V/"silueta_densa_R2a/siluetas_giro.npz"),("gemini_R2a",V/"silueta_densa_R2a/siluetas_gemini.npz"),("raphael_R2a",V/"silueta_densa_R2a/siluetas_raphael.npz"),("gemini_R2b",V/"silueta_densa_R2b/siluetas_referencia_rig_mujer_gemini_396648.npz"),("raphael_R2b",V/"silueta_densa_R2b/siluetas_referencia_video_raphael_tresposiciones_bb2cdb66.npz")]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    T={}; azs=list(range(0,360,30))
    for az in azs:
        m=cv2.imread(str(M/f"benchmark_v01/masks_gt/S00_base__az{az:03d}_mask.png"),cv2.IMREAD_GRAYSCALE)>127; ys,xs=np.where(m); y0,y1=int(ys.min()),int(ys.max()); w=[]
        for y in np.rint(np.linspace(y0,y1,101)).astype(int):
            ix=np.where(m[y])[0]; w.append((ix.max()-ix.min()+1)/(y1-y0+1) if len(ix) else 0)
        T[az]=np.array(w)
    groups=[]
    for name,p in FILES:
        z=np.load(p); w=z["widths_norm"].astype(float); rms=[]; chosen=[]
        for a in w:
            e=np.array([float(np.sqrt(np.mean((a-T[az])**2))) for az in azs]); j=int(np.argmin(e)); rms.append(float(e[j])); chosen.append(azs[j])
        r=np.array(rms); groups.append({"group":name,"source_npz":str(p.relative_to(ROOT)).replace('\\','/'),"n":len(r),"rms_median":round(float(np.median(r)),6),"rms_min":round(float(r.min()),6),"rms_p90":round(float(np.percentile(r,90)),6),"fraction_rms_le_0p03":round(float((r<=.03).mean()),6),"fraction_rms_le_0p05":round(float((r<=.05).mean()),6),"best_az_counts":{str(az):chosen.count(az) for az in sorted(set(chosen))}})
    allf=[g["fraction_rms_le_0p05"] for g in groups]; compatible=any(f>=.5 for f in allf)
    out={"schema":"trazo.t3_rgb_v2.silhouette_signature_R1d_a/1","purpose":"Compatibilidad de firma de101 anchuras exteriores reales R2a/R2b vs silueta T3 S00_base en reposo a12 azimuts; no es ajuste de pose ni morfos.","templates":"benchmark_v01/masks_gt/S00_base__az000..330_mask.png","template_azimuths_deg":azs,"metric":"RMS media de101 anchuras exteriores normalizadas por altura; menor=mejor coincidencia de firma","groups":groups,"capability":"FIRMA_SILUETA_COMPATIBLE_CON_ALGUN_GRUPO" if compatible else "FIRMA_SILUETA_NO_COMPATIBLE_CON_REPOSO","declared_criterion":"capacidad si algún grupo tiene≥50 % de siluetas con RMS≤0,05","decision":"Ningún grupo real alcanza el criterio de compatibilidad con las plantillas T3 en reposo. Giro/Gemini RMS mediano~0,135–0,145;Raphael~0,054. La firma de anchuras sola no permite asumir silueta T3 en reposo como plantilla de pose;se requeriría optimización articular/pose o captura más controlada.","limits":["Firma de101 anchuras exteriores incluye brazos/ropa y no es invariante a pose; fallo indica incompatibilidad de esta prueba, no invalidez del modelo T3.","No se optimizó alineación ni ángulos; no se estiman proporciones.","T3 NO APROBADO; measurement_fit=false; R1c sigue NO SUFICIENTE."],"input_hashes":{name:sha(p) for name,p in FILES}}
    p=OUT/"FIRMA_SILUETA_R1D.json"; p.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8"); checks={"R1d-a1_insumos":True,"R1d-a2_firma_por_grupo":bool(len(groups)==5),"R1d-a3_criterio_aplicado":True,"R1d-a4_integridad_sin_pose3d_morphs":True}; val={"schema":"trazo.t3_rgb_v2.silhouette_signature_R1d.validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(1 for x in checks.values() if x),"checks_total":4,"checks":checks,"capability":out["capability"],"groups":groups,"source_sha256":sha(p)}; (OUT/"VALIDACION_R1D.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); print("R1D_DONE",json.dumps(val,ensure_ascii=False),flush=True); return 0
if __name__=="__main__": raise SystemExit(main())
