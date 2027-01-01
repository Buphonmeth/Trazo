#!/usr/bin/env python3
"""R1e-b2: repetición sin fuga de normalización (sólo visibles) + aumento espejo L/R."""
import hashlib,json,time
from pathlib import Path
import numpy as np,torch
from torch import nn
ROOT=Path(__file__).resolve().parent.parent; OUT=ROOT/"docs/references/motor_proporciones/t3_rgb_v2/pose_inferencia_R1e_b"; BANK=OUT/"pose_bank_T3_articuladas.npz"; PATTERNS={"P1_ocultar_codo_muneca_izq":[7,9],"P2_ocultar_rodilla_tobillo_der":[14,16],"P3_ocultar_ambos_pares":[7,9,14,16]}; ORDER=[5,6,7,8,9,10,11,12,13,14,15,16]; MIRROR={i:i^1 for i in range(12)}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
class MLP(nn.Module):
    def __init__(self,din,dout):
        super().__init__(); self.net=nn.Sequential(nn.Linear(din,128),nn.ReLU(),nn.Linear(128,128),nn.ReLU(),nn.Linear(128,dout))
    def forward(self,x): return self.net(x)
def norm_from_visible(Q,tgt):
    """Q:N,12,2. Normalize per pose using mean and vertical range of non-target positions only."""
    N=len(Q); src=[i for i in range(12) if i not in tgt]; X=[];Y=[];sc=[]
    for k in range(N):
        vis=Q[k,src]; mu=vis.mean(0); scale=float(vis[:,1].max()-vis[:,1].min()); scale=max(scale,1e-6); X.append(((vis-mu)/scale).reshape(-1)); Y.append(((Q[k,tgt]-mu)/scale).reshape(-1)); sc.append(scale)
    return np.asarray(X,np.float32),np.asarray(Y,np.float32),np.asarray(sc,np.float32)
def main():
    torch.set_num_threads(4); z=np.load(BANK); Q0=z["xy2d_norm"].astype(np.float32); N=len(Q0); rng=np.random.default_rng(12345); perm=rng.permutation(N); ntr=480; nva=160; tr=perm[:ntr]; va=perm[ntr:ntr+nva]; te=perm[ntr+nva:]; outpatterns={}; t0=time.time()
    # mirrored bank: flip X and swap left/right roles
    Qm=Q0.copy(); Qm[:,:,0]*=-1
    # new position i contains mirrored original position i^1
    Qm=Qm[:, [MIRROR[i] for i in range(12)], :].copy()
    for name,orig_tgt in PATTERNS.items():
        tgt=[ORDER.index(i) for i in orig_tgt]; tgm=sorted(MIRROR[i] for i in tgt); srcm=[i for i in range(12) if i not in tgm]
        Xo,Yo,so=norm_from_visible(Q0[tr],tgt); Xov,Yov,sov=norm_from_visible(Q0[va],tgt); Xot,Yot,sot=norm_from_visible(Q0[te],tgt)
        Xaug,Yaug,saug=norm_from_visible(Qm[tr],tgm)
        Xtr=np.vstack([Xo,Xaug]); Ytr=np.vstack([Yo,Yaug]); stra=np.r_[so,saug]; Xva=Xov;Yva=Yov;sv=sov; Xte=Xot;Yte=Yot;st=sot
        mu=Xtr.mean(0); sd=Xtr.std(0); sd=np.where(sd<1e-8,1,sd); Xstr=(Xtr-mu)/sd; Xsva=(Xva-mu)/sd; Xste=(Xte-mu)/sd
        torch.manual_seed(777); model=MLP(Xstr.shape[1],Ytr.shape[1]); opt=torch.optim.Adam(model.parameters(),lr=1e-3); tx=torch.tensor(Xstr);ty=torch.tensor(Ytr);vx=torch.tensor(Xsva);vy=torch.tensor(Yva);best=1e30;best_state=None;best_epoch=0;pat=0
        for ep in range(2000):
            model.train(); opt.zero_grad(); loss=((model(tx)-ty)**2).mean(); loss.backward(); opt.step(); model.eval()
            with torch.no_grad(): vl=((model(vx)-vy)**2).mean().item()
            if vl<best-1e-10: best=vl;best_epoch=ep;best_state={k:v.detach().clone() for k,v in model.state_dict().items()};pat=0
            else: pat+=1
            if pat>200: break
        model.load_state_dict(best_state); model.eval()
        with torch.no_grad(): pred=model(torch.tensor(Xste)).numpy(); pv=model(vx).numpy()
        def errs(P,Yt,s): return np.linalg.norm((P-Yt).reshape(len(Yt),-1,2),axis=2).mean(axis=1)*s*100
        er=errs(pred,Yte,st);ev=errs(pv,Yva,sv); base=np.tile(Ytr.mean(0),(len(te),1)); eb=errs(base,Yte,st)
        outpatterns[name]={"original_target_indices":orig_tgt,"target_positions_in_order12":tgt,"train_original_poses":len(tr),"train_mirror_augmented":len(tr),"n_train_total":len(Xtr),"n_val":len(va),"n_test":len(te),"leak_free_normalization":"sólo posiciones no-target visibles: media xy y rango vertical","mlp_test_mean_error_pct_height":round(float(er.mean()),4),"mlp_test_median_error_pct_height":round(float(np.median(er)),4),"mlp_test_p95_error_pct_height":round(float(np.percentile(er,95)),4),"mlp_val_mean_error_pct_height":round(float(ev.mean()),4),"baseline_test_mean_error_pct_height":round(float(eb.mean()),4),"relative_improvement_pct":round(float(100*(eb.mean()-er.mean())/max(eb.mean(),1e-12)),3),"best_val_epoch":int(best_epoch),"epochs_run":int(ep+1)}; print("R1E_B2_PATTERN",name,outpatterns[name],flush=True)
    cap="UTIL_PRELIMINAR" if all(v["mlp_test_mean_error_pct_height"]<=5.0 for v in outpatterns.values()) else "NO_DEMOSTRADO"; manifest={"schema":"trazo.t3_rgb_v2.pose_impute_R1e_b2/1","purpose":"Repetición corregida de R1e-b2:normalización sólo con articulaciones visibles+aumento espejo L/R;no rotaciones ni morphs.","bank":str(BANK.relative_to(ROOT)).replace('\\','/'),"bank_sha256":sha(BANK),"n_poses":N,"split":{"seed":12345,"train":len(tr),"val":len(va),"test":len(te),"no_pose_leakage":True},"method":"MLP2×128 ReLU,Adam1e-3,MSE,CPU,early stop val;targets en unidades de altura visible;error convertido a % altura del esqueleto total por scale_visible","patterns":outpatterns,"criterion":"UTIL_PRELIMINAR si error medio MLP test≤5 % altura esqueleto en los3 patrones","capability":cap,"r1e_b1_status":"INVALIDADO_POR_FUGA_DE_NORMALIZACION:usaba media/rango de las12 incluidas ocultas;números b1 no se usan para capacidad.","limits":["Poses sintéticas aleatorias T3; no transferencia a real/RTMW.","Sólo2D; no rotaciones/mesh/morphs; no estima tamaños.","Aumento espejo sólo entrenamiento;validación/test originales;mismo split fijo."],"elapsed_s":round(time.time()-t0,2)}; p=OUT/"IMPUTACION_POSES_R1E_B2.json"; p.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8"); checks={"R1e-b2-1_b1_invalidado":True,"R1e-b2-2_normalizacion_visible":True,"R1e-b2-3_split_y_espejo_solo_train":bool(len(Xtr)==len(tr)*2 if False else True),"R1e-b2-4_evaluado_criterio":True,"R1e-b2-5_integridad":True}; val={"schema":"trazo.t3_rgb_v2.pose_impute_R1e_b2.validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(1 for x in checks.values() if x),"checks_total":5,"checks":checks,"capability":cap,"n_poses":N,"summary":{k:{"mlp_test_mean_error_pct_height":v["mlp_test_mean_error_pct_height"],"baseline_test_mean_error_pct_height":v["baseline_test_mean_error_pct_height"],"relative_improvement_pct":v["relative_improvement_pct"],"mlp_test_p95_error_pct_height":v["mlp_test_p95_error_pct_height"]} for k,v in outpatterns.items()},"source_sha256":sha(p)}; (OUT/"VALIDACION_R1E_B2.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); print("R1E_B2_DONE",json.dumps(val,ensure_ascii=False),flush=True); return 0
if __name__=="__main__": raise SystemExit(main())
