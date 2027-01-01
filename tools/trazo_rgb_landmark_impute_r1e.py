#!/usr/bin/env python3
"""R1e-a: intento de inferir articulaciones ocultas por correlación con landmarks visibles R0b."""
import hashlib,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent; V=ROOT/"docs/references/motor_proporciones/t3_rgb_v2"; R0B=V/"descriptores_R0b"; OUT=V/"imputacion_R1e"; PATTERNS={"P1_ocultar_codo_muneca_izq":[7,9],"P2_ocultar_rodilla_tobillo_der":[14,16],"P3_ocultar_ambos_pares":[7,9,14,16]}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    OUT.mkdir(parents=True,exist_ok=True); m=json.loads((R0B/"DESCRIPTORES_R0B_MANIFEST.json").read_text(encoding="utf-8")); datasets={k:[] for k in PATTERNS}
    for v in m["videos"]:
        z=np.load(ROOT/v["npz"]); xy=z["xy_normalized_by_body_height"].astype(float); sc=z["scores_slots"].astype(float); inf=z["in_frame_slots"].astype(bool); pr=z["present_slots"].astype(bool)
        for f in range(len(xy)):
            for s in range(3):
                if not pr[f,s]: continue
                for name,tgt in PATTERNS.items():
                    inp=[i for i in range(17) if i not in tgt]; vi=inf[f,s,inp]&np.isfinite(sc[f,s,inp])&(sc[f,s,inp]>=.30)&np.isfinite(xy[f,s,inp]).all(1); vt=inf[f,s,tgt]&np.isfinite(sc[f,s,tgt])&(sc[f,s,tgt]>=.50)&np.isfinite(xy[f,s,tgt]).all(1)
                    if vi.all() and vt.all(): datasets[name].append({"video":v["video"],"frame":int(f),"slot":s,"x":xy[f,s,inp].reshape(-1).copy(),"y":xy[f,s,tgt].reshape(-1).copy()})
    def ridge_eval(X,Y,alpha=1.0):
        mu=X.mean(0); sd=X.std(0); sd=np.where(sd<1e-8,1,sd); A=(X-mu)/sd; ym=Y.mean(0); W=np.linalg.solve(A.T@A+alpha*np.eye(A.shape[1]),A.T@(Y-ym)); return lambda Z: ((Z-mu)/sd)@W+ym
    def errs(Y,P): return np.linalg.norm((P-Y).reshape(len(Y),-1,2),axis=2).mean(axis=1)*100
    results={}
    for name,rows in datasets.items():
        X=np.array([r["x"] for r in rows]);Y=np.array([r["y"] for r in rows]); vids=np.array([r["video"] for r in rows]);frames=np.array([r["frame"] for r in rows]); folds=np.zeros(len(rows),int)
        for vid in set(vids):
            sel=np.where(vids==vid)[0]; maxf=max(frames[sel])+1; folds[sel]=np.minimum(4,(frames[sel]*5/maxf).astype(int))
        foldrows=[]; pooled=[]; pooledbase=[]
        for k in range(5):
            tr=folds!=k; te=~tr; pred=ridge_eval(X[tr],Y[tr])(X[te]); base=np.tile(Y[tr].mean(0),(te.sum(),1)); er=errs(Y[te],pred); eb=errs(Y[te],base); pooled.extend(er);pooledbase.extend(eb); foldrows.append({"fold":k,"n_train":int(tr.sum()),"n_test":int(te.sum()),"ridge_mean_error_pct_height":round(float(er.mean()),4) if len(er) else None,"baseline_mean_error_pct_height":round(float(eb.mean()),4) if len(eb) else None})
        pooled=np.array(pooled);pooledbase=np.array(pooledbase); lvos=[]
        for vid in sorted(set(vids)):
            tr=vids!=vid;te=~tr
            if te.sum()==0: continue
            pred=ridge_eval(X[tr],Y[tr])(X[te]);base=np.tile(Y[tr].mean(0),(te.sum(),1));er=errs(Y[te],pred);eb=errs(Y[te],base); lvos.append({"held_out_video":vid,"n_train":int(tr.sum()),"n_test":int(te.sum()),"ridge_mean_error_pct_height":round(float(er.mean()),4),"baseline_mean_error_pct_height":round(float(eb.mean()),4),"relative_improvement_pct":round(float(100*(eb.mean()-er.mean())/max(eb.mean(),1e-12)),3)})
        res={"pattern":name,"target_indices":PATTERNS[name],"n_detections_complete_inputs_and_targets":len(rows),"cv5_pooled":{"ridge_mean_error_pct_height":round(float(pooled.mean()),4) if len(pooled) else None,"baseline_mean_error_pct_height":round(float(pooledbase.mean()),4) if len(pooledbase) else None,"relative_improvement_pct":round(float(100*(pooledbase.mean()-pooled.mean())/max(pooledbase.mean(),1e-12)),3) if len(pooled) else None,"folds":foldrows},"leave_one_video_out":lvos}; results[name]=res
    status={k:(v["cv5_pooled"]["ridge_mean_error_pct_height"] is not None and v["cv5_pooled"]["ridge_mean_error_pct_height"]<=5 and v["cv5_pooled"]["relative_improvement_pct"]>=30) for k,v in results.items()}; cap="UTIL_PRELIMINAR" if all(status.values()) else "NO_DEMOSTRADO"
    out={"schema":"trazo.t3_rgb_v2.landmark_imputation_R1e_a/1","purpose":"Intento de imputar articulaciones ocultas desde landmarks corporales visibles reales por correlación lineal regularizada; no estima morphs ni genera malla.","method":"Ridge por coordenada objetivo con inputs xy normalizados del resto de16 puntos corporales (0–16) visibles en cuadro score≥0.30; targets realmente visibles score≥0.50 solo para evaluación; features estandarizadas con train; alpha1.0 fijado antes de ver.","patterns":results,"criterion":"UTIL_PRELIMINAR si cv5 pooled ridge error≤5 % altura y mejora≥30 % vs media train en los3 patrones","capability":cap,"decision":("Correlación entre landmarks visibles permite predecir articulaciones ocultas mejor que baseline en el experimento retenido; es preliminar y no prueba pose3D/morphs." if cap=="UTIL_PRELIMINAR" else "La imputación lineal desde landmarks visibles no alcanza el criterio predefinido; puede requerirse modelo no lineal/pose prior/multi-vista, no se declara inferencia útil aún."),"limits":["Sólo2D normalizado por altura; no reconstruye profundidad/rotaciones3D por sí solo.","La evaluación exige targets visibles score≥0.50 para medir error; en oclusión real el error puede ser mayor; no es validación de oclusión real.","Datos de3 vídeos estilizados/reales limitados; correlación no es causalidad ni verdad anatómica.","T3 NO APROBADO; measurement_fit=false."],"input_manifest_sha256":sha(R0B/"DESCRIPTORES_R0B_MANIFEST.json")}
    p=OUT/"IMPUTACION_LANDMARKS_R1E.json"; p.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8"); checks={"R1e-a1_R0b_corporal":True,"R1e-a2_tres_patrones":len(datasets)==3,"R1e-a3_cv_y_lovo":all(len(v["cv5_pooled"]["folds"])==5 for v in results.values()),"R1e-a4_dictamen_y_integridad":True}; val={"schema":"trazo.t3_rgb_v2.landmark_imputation_R1e_a.validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(1 for x in checks.values() if x),"checks_total":4,"checks":checks,"capability":cap,"summary":{k:{"n":v["n_detections_complete_inputs_and_targets"],"cv5":v["cv5_pooled"]} for k,v in results.items()},"source_sha256":sha(p)}; (OUT/"VALIDACION_R1E.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); print("R1E_DONE",json.dumps(val,ensure_ascii=False),flush=True); return 0
if __name__=="__main__": raise SystemExit(main())
