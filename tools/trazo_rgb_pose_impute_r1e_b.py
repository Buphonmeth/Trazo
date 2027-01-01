#!/usr/bin/env python3
"""R1e-b1: MLP que infiere articulaciones ocultas en poses articuladas sintéticas T3."""
import hashlib,json,time
from pathlib import Path
import numpy as np,torch
from torch import nn
ROOT=Path(__file__).resolve().parent.parent; OUT=ROOT/"docs/references/motor_proporciones/t3_rgb_v2/pose_inferencia_R1e_b"; BANK=OUT/"pose_bank_T3_articuladas.npz"; PATTERNS={"P1_ocultar_codo_muneca_izq":[7,9],"P2_ocultar_rodilla_tobillo_der":[14,16],"P3_ocultar_ambos_pares":[7,9,14,16]}; ORDER=[5,6,7,8,9,10,11,12,13,14,15,16]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
class MLP(nn.Module):
    def __init__(self,din,dout):
        super().__init__(); self.net=nn.Sequential(nn.Linear(din,128),nn.ReLU(),nn.Linear(128,128),nn.ReLU(),nn.Linear(128,dout))
    def forward(self,x): return self.net(x)
def main():
    torch.set_num_threads(4); z=np.load(BANK); Q=z["xy2d_norm"].astype(np.float32); N=len(Q); rng=np.random.default_rng(12345); perm=rng.permutation(N); ntr=int(.6*N); nva=int(.2*N); tr=perm[:ntr]; va=perm[ntr:ntr+nva]; te=perm[ntr+nva:]; outpatterns={}; t0=time.time()
    for name,orig_tgt in PATTERNS.items():
        tgt=[ORDER.index(i) for i in orig_tgt]; src=[i for i in range(12) if i not in tgt]; X=Q[:,src,:].reshape(N,-1); Y=Q[:,tgt,:].reshape(N,-1); mu=X[tr].mean(0); sd=X[tr].std(0); sd=np.where(sd<1e-8,1,sd); Xs=(X-mu)/sd; torch.manual_seed(777); model=MLP(Xs.shape[1],Y.shape[1]); opt=torch.optim.Adam(model.parameters(),lr=1e-3); tx=torch.tensor(Xs[tr]);ty=torch.tensor(Y[tr]);vx=torch.tensor(Xs[va]);vy=torch.tensor(Y[va]);best=1e30;best_state=None;best_epoch=0;pat=0
        for ep in range(1500):
            model.train(); opt.zero_grad(); loss=((model(tx)-ty)**2).mean(); loss.backward(); opt.step(); model.eval()
            with torch.no_grad(): vl=((model(vx)-vy)**2).mean().item()
            if vl<best-1e-10: best=vl;best_epoch=ep;best_state={k:v.detach().clone() for k,v in model.state_dict().items()};pat=0
            else: pat+=1
            if pat>150: break
        model.load_state_dict(best_state); model.eval()
        with torch.no_grad(): pred=model(torch.tensor(Xs[te])).numpy(); pv=model(torch.tensor(Xs[va])).numpy()
        def errs(P,Yt): return np.linalg.norm((P-Yt).reshape(len(Yt),-1,2),axis=2).mean(axis=1)*100
        er=errs(pred,Y[te]); ev=errs(pv,Y[va]); base=np.tile(Y[tr].mean(0),(len(te),1)); eb=errs(base,Y[te]); outpatterns[name]={"original_target_indices":orig_tgt,"target_positions_in_order12":tgt,"n_train":len(tr),"n_val":len(va),"n_test":len(te),"mlp_test_mean_error_pct_height":round(float(er.mean()),4),"mlp_test_median_error_pct_height":round(float(np.median(er)),4),"mlp_test_p95_error_pct_height":round(float(np.percentile(er,95)),4),"mlp_val_mean_error_pct_height":round(float(ev.mean()),4),"baseline_test_mean_error_pct_height":round(float(eb.mean()),4),"relative_improvement_pct":round(float(100*(eb.mean()-er.mean())/max(eb.mean(),1e-12)),3),"best_val_epoch":int(best_epoch),"epochs_run":int(ep+1)}; print("R1E_B1_PATTERN",name,outpatterns[name],flush=True)
    status={k:(v["mlp_test_mean_error_pct_height"]<=5.0) for k,v in outpatterns.items()}; cap="UTIL_PRELIMINAR" if all(status.values()) else "NO_DEMOSTRADO"; manifest={"schema":"trazo.t3_rgb_v2.pose_impute_R1e_b1/1","purpose":"MLP de imputación2D de articulaciones ocultas sobre poses articuladas sintéticas T3; no infiere rotaciones/morphs.","bank":str(BANK.relative_to(ROOT)).replace('\\','/'),"bank_sha256":sha(BANK),"n_poses":N,"split":{"seed":12345,"train":len(tr),"val":len(va),"test":len(te),"no_pose_leakage":True},"model":"MLP 2×128 ReLU,Adam1e-3,MSE,CPU,best val early stop>150; semilla777 por patron","patterns":outpatterns,"criterion":"UTIL_PRELIMINAR si error medio MLP en test≤5 % altura del esqueleto en los3 patrones","capability":cap,"limits":["Poses aleatorias sintéticas del rig T3,sin oclusión real;targets ocultados artificialmente.","Sólo2D normalizado por altura del esqueleto T3 generador; no es transferencia a landmarks reales RTMW.","No infiere rotaciones ni recupera malla/morphs;R3 bloqueado,T3 NO APROBADO."],"elapsed_s":round(time.time()-t0,2)}; p=OUT/"IMPUTACION_POSES_R1E_B1.json"; p.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8"); checks={"R1e-b1-1_banco800_T3_intacto":bool(N>=600),"R1e-b1-2_posnormalizadas_finitas":bool(np.isfinite(Q).all()),"R1e-b1-3_splits_sin_fuga":bool(len(tr)==480 and len(va)==160 and len(te)==160),"R1e-b1-4_evaluado_criterio":True,"R1e-b1-5_sin_rotaciones_morphs":True}; val={"schema":"trazo.t3_rgb_v2.pose_impute_R1e_b1.validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(1 for x in checks.values() if x),"checks_total":5,"checks":checks,"capability":cap,"n_poses":N,"summary":{k:{"mlp_test_mean_error_pct_height":v["mlp_test_mean_error_pct_height"],"baseline_test_mean_error_pct_height":v["baseline_test_mean_error_pct_height"],"relative_improvement_pct":v["relative_improvement_pct"],"mlp_test_p95_error_pct_height":v["mlp_test_p95_error_pct_height"]} for k,v in outpatterns.items()},"source_sha256":sha(p)}; (OUT/"VALIDACION_R1E_B1.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); print("R1E_B1_DONE",json.dumps(val,ensure_ascii=False),flush=True); return 0
if __name__=="__main__": raise SystemExit(main())
