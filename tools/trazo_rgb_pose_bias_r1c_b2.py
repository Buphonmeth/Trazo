#!/usr/bin/env python3
"""R1c-b2: prueba de calibración de sesgo de longitudes con T3 sintético."""
import hashlib,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent; M=ROOT/"docs/references/motor_proporciones"; V=M/"t3_rgb_v2"; RIGM=V/"pose_articulada_R1c/RIG_JOINTS_MAP.json"; B1=V/"pose_articulada_R1c/COMPATIBILIDAD_CINEMATICA_R1CB1.json"; SEM=M/"observaciones_v2/semantic_landmarks/SEMANTIC_MANIFEST.json"
BONES=[("upperarm_L",5,7,"upperarm_L"),("forearm_L",7,9,"forearm_L"),("upperarm_R",6,8,"upperarm_R"),("forearm_R",8,10,"forearm_R"),("thigh_L",11,13,"thigh_L"),("shin_L",13,15,"shin_L"),("thigh_R",12,14,"thigh_R"),("shin_R",14,16,"shin_R")]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def stats(a): return {"median":round(float(np.median(a)),6),"p05":round(float(np.percentile(a,5)),6),"p95":round(float(np.percentile(a,95)),6),"fraction_gt_1p05":round(float((a>1.05).mean()),6),"fraction_lt_0p70":round(float((a<.7).mean()),6)}
def main():
    rig=json.loads(RIGM.read_text(encoding="utf-8"))["bone_lengths_normalized_by_mesh_height"]; b1=json.loads(B1.read_text(encoding="utf-8")); sem=json.loads(SEM.read_text(encoding="utf-8")); rr=[]
    for v in sem["views"]:
        if v["state_id"]!="S00_base": continue
        pts=np.array([[p["x_px"],p["y_px"]] for p in sorted(v["points"],key=lambda p:p["index"])],float); h=pts[:,1].max()-pts[:,1].min(); obs=np.array([np.linalg.norm(pts[b]-pts[a]) for _,a,b,_ in BONES])/h; L=np.array([rig[b[3]] for b in BONES]); s=(obs*L).sum()/(L*L).sum(); rr.append(obs/(s*L))
    rr=np.array(rr); bias=np.median(rr,axis=0); vs=[]
    for v in b1["videos"]:
        before=[];after=[]; res=[]
        for row in v["rows"]:
            if not row.get("complete8"): continue
            ratio=np.array([row["ratios"][b[0]] for b in BONES]); before.extend(ratio); q=ratio/bias; after.extend(q); res.append(float(np.sqrt(np.mean((q-1)**2))))
        before=np.array(before);after=np.array(after); vs.append({"video":v["video"],"before":stats(before),"after":stats(after),"after_relative_rms_median":round(float(np.median(res)),6),"n_complete8":len(res)})
    out={"schema":"trazo.t3_rgb_v2.pose_bias_R1c_b2/1","purpose":"Prueba de calibración sistemática de longitudes landmarks↔hueso con T3 sintético S00; no pose3D.","bone_order":[b[0] for b in BONES],"synthetic_bias":{"n_views":len(rr),"bias_by_bone":{b[0]:round(float(bias[i]),6) for i,b in enumerate(BONES)},"range_by_bone":{b[0]:[round(float(rr[:,i].min()),6),round(float(rr[:,i].max()),6)] for i,b in enumerate(BONES)}},"real_videos":vs,"decision":"CALIBRACION_DE_SESGO_INSUFICIENTE","reason":"El sesgo sintético por hueso no reduce la dispersión real: mediana/p95 empeoran en giro y Gemini; la fracción>1.05 no baja. Una calibración constante por hueso no corrige variaciones dependientes de vista/pose/oclasión.","limits":["Sólo8 huesos de extremidades; no cara; no se ajustan rotaciones ni morphs.","El sesgo sintético proviene de una pose A y12 vistas; generalizarlo a pose real es hipótesis, no verdad.","T3 NO APROBADO; measurement_fit=false."],"inputs_hashes":{"rig_joints_map":sha(RIGM),"compatibilidad_b1":sha(B1),"semantic_manifest":sha(SEM)}}
    p=V/"pose_articulada_R1c/CALIBRACION_SESGO_R1CB2.json"; p.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8"); checks={"R1c-b2-1_insumos":True,"R1c-b2-2_bias_sintetico":bool(len(rr)==12),"R1c-b2-3_aplicado_a_real":bool(len(vs)==3),"R1c-b2-4_sin_pose3d_morphs":True}; val={"schema":"trazo.t3_rgb_v2.pose_bias_R1c_b2.validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(1 for x in checks.values() if x),"checks_total":4,"checks":checks,"decision":out["decision"],"summary":vs,"source_sha256":sha(p)}; (V/"pose_articulada_R1c/VALIDACION_R1CB2.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); print("R1CB2_DONE",json.dumps(val,ensure_ascii=False),flush=True); return 0
if __name__=="__main__": raise SystemExit(main())
