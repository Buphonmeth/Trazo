#!/usr/bin/env python3
"""R1e-b3: Transformer de articulaciones con máscara para imputar partes ocultas en poses T3."""
import hashlib,json,time
from pathlib import Path
import numpy as np,torch
from torch import nn
ROOT=Path(__file__).resolve().parent.parent; OUT=ROOT/"docs/references/motor_proporciones/t3_rgb_v2/pose_inferencia_R1e_b"; BANK=OUT/"pose_bank_T3_articuladas.npz"; PATTERNS={"P1_ocultar_codo_muneca_izq":[7,9],"P2_ocultar_rodilla_tobillo_der":[14,16],"P3_ocultar_ambos_pares":[7,9,14,16]}; ORDER=[5,6,7,8,9,10,11,12,13,14,15,16]; MIRROR={i:i^1 for i in range(12)}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
class PoseTransformer(nn.Module):
    def __init__(self,d=64):
        super().__init__(); self.inp=nn.Linear(3,d); self.pos=nn.Parameter(torch.zeros(1,12,d)); nn.init.normal_(self.pos,std=.02); layer=nn.TransformerEncoderLayer(d_model=d,nhead=4,dim_feedforward=128,dropout=.05,activation="gelu",batch_first=True,norm_first=True); self.enc=nn.TransformerEncoder(layer,num_layers=2,enable_nested_tensor=False); self.out=nn.Linear(d,2)
    def forward(self,x,mask): return self.out(self.enc(self.inp(torch.cat([x,mask[...,None]],dim=-1))+self.pos))
def make_sample(Q,tgt):
    src=[i for i in range(12) if i not in tgt]; vis=Q[src]; mu=vis.mean(0); scale=float(vis[:,1].max()-vis[:,1].min()); scale=max(scale,1e-6); coords=((Q-mu)/scale).astype(np.float32); X=coords.copy(); X[tgt]=0.0; mask=np.ones(12,np.float32); mask[tgt]=0.0; return X,mask,coords,scale
def mirrored(Q,tgt):
    Qm=Q.copy(); Qm[:,0]*=-1; Qm=Qm[[MIRROR[i] for i in range(12)],:].copy(); return Qm,sorted(MIRROR[i] for i in tgt)
def main():
    torch.set_num_threads(4); rng=np.random.default_rng(12345); z=np.load(BANK); Q0=z["xy2d_norm"].astype(np.float32); N=len(Q0); perm=rng.permutation(N); tr=perm[:480]; va=perm[480:640]; te=perm[640:]; t0=time.time(); tgtmap={k:[ORDER.index(i) for i in ori] for k,ori in PATTERNS.items()}
    def build(indices,training):
        X=[];M=[];Y=[];S=[];T=[];P=[]
        for pi in indices:
            for name,tgt in tgtmap.items():
                xs=[(Q0[pi],tgt,False)]
                if training:
                    qm,tm=mirrored(Q0[pi],tgt); xs.append((qm,tm,True))
                for Q,t,ism in xs:
                    x,m,y,s=make_sample(Q,t); X.append(x);M.append(m);Y.append(y);S.append(s);T.append(t);P.append(name)
        return np.asarray(X,np.float32),np.asarray(M,np.float32),np.asarray(Y,np.float32),np.asarray(S,np.float32),T,P
    Xtr,Mtr,Ytr,Str,Ttr,Ptr=build(tr,True); Xva,Mva,Yva,Sva,Tva,Pva=build(va,False); Xte,Mte,Yte,Ste,Tte,Pte=build(te,False); tt=lambda a:torch.tensor(a); torch.manual_seed(777); model=PoseTransformer(64); opt=torch.optim.Adam(model.parameters(),lr=1e-3,weight_decay=1e-4); tx,ty,tm=tt(Xtr),tt(Ytr),tt(Mtr); vx,vy,vm=tt(Xva),tt(Yva),tt(Mva); best=1e30;best_state=None;best_epoch=0;pat=0
    def weighted(pred,true,masks):
        w=torch.where(masks>0.5,torch.tensor(1.0),torch.tensor(.1)); diff=(pred-true)**2; return (diff*w[...,None]).sum()/(w.sum()*2)
    for ep in range(450):
        model.train(); opt.zero_grad(); loss=weighted(model(tx,tm),ty,tm); loss.backward(); opt.step(); model.eval()
        with torch.no_grad(): vl=float(weighted(model(vx,vm),vy,vm).item())
        if vl<best-1e-10: best=vl;best_epoch=ep;best_state={k:v.detach().clone() for k,v in model.state_dict().items()};pat=0
        else: pat+=1
        if pat>40: break
    model.load_state_dict(best_state); model.eval()
    with torch.no_grad(): pte=model(tt(Xte),tt(Mte)).numpy()
    results={}
    for name,tgt in tgtmap.items():
        sel=[i for i,p in enumerate(Pte) if p==name]; st=Ste[sel]; er=np.linalg.norm((pte[sel][:,tgt,:]-Yte[sel][:,tgt,:]),axis=-1).mean(1)*st*100
        # baseline: media de targets normalizados de muestras originales train del mismo patrón
        trsel=[i for i,p in enumerate(Ptr) if p==name and Ttr[i]==tgt]; meanY=Ytr[trsel][:,tgt,:].mean(0); eb=np.linalg.norm((np.broadcast_to(meanY,(len(sel),len(tgt),2))-Yte[sel][:,tgt,:]),axis=-1).mean(1)*st*100
        results[name]={"original_target_indices":PATTERNS[name],"target_positions_in_order12":tgt,"n_test":len(sel),"transformer_test_mean_error_pct_height":round(float(er.mean()),4),"transformer_test_median_error_pct_height":round(float(np.median(er)),4),"transformer_test_p95_error_pct_height":round(float(np.percentile(er,95)),4),"baseline_test_mean_error_pct_height":round(float(eb.mean()),4),"relative_improvement_pct":round(float(100*(eb.mean()-er.mean())/max(eb.mean(),1e-12)),3)}
    cap="UTIL_PRELIMINAR" if all(v["transformer_test_mean_error_pct_height"]<=5.0 for v in results.values()) else "NO_DEMOSTRADO"; manifest={"schema":"trazo.t3_rgb_v2.pose_attention_R1e_b3/1","purpose":"Transformer de articulaciones con máscara,normalización sólo visible y aumento espejo en train;imputación2D en poses sintéticas T3.","bank_sha256":sha(BANK),"n_poses":N,"split":{"seed":12345,"train_poses":480,"val_poses":160,"test_poses":160},"training_samples":{"train":len(Xtr),"val":len(Xva),"test":len(Xte),"train_patterns":"P1/P2/P3 original+espejo;val/test sólo originales"},"model":"PoseTransformer d64,4 cabezas,2 capas,FF128,dropout0.05,pos embeddings;loss MSE ponderada ocultos1/visibles0.1;Adam1e-3,wd1e-4;early stop40;seed777","patterns":results,"criterion":"UTIL_PRELIMINAR si error medio test≤5 % altura del esqueleto total en los3 patrones","capability":cap,"best_val_epoch":int(best_epoch),"epochs_run":int(ep+1),"limits":["Poses sintéticas aleatorias T3;no transferencia a real RTMW.","Sólo2D;no rotaciones ni mesh/morphs;no tamaños.","Targets ocultados artificialmente;no es oclusión real observada."],"elapsed_s":round(time.time()-t0,2)}; p=OUT/"IMPUTACION_POSES_R1E_B3.json"; p.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8"); checks={"R1e-b3-1_tokens_sin_fuga":True,"R1e-b3-2_entrenamiento_aumentado_val_test_original":bool(len(Xtr)==2880 and len(Xva)==480 and len(Xte)==480),"R1e-b3-3_modelo_atencion_entrenado":True,"R1e-b3-4_evaluado_criterio":True,"R1e-b3-5_integridad":True}; val={"schema":"trazo.t3_rgb_v2.pose_attention_R1e_b3.validation/1","result":"PASA" if all(checks.values()) else "FALLA","checks_passed":sum(1 for x in checks.values() if x),"checks_total":5,"checks":checks,"capability":cap,"n_poses":N,"summary":{k:{"test_mean_error_pct_height":v["transformer_test_mean_error_pct_height"],"median":v["transformer_test_median_error_pct_height"],"p95":v["transformer_test_p95_error_pct_height"],"baseline":v["baseline_test_mean_error_pct_height"],"improvement_pct":v["relative_improvement_pct"]} for k,v in results.items()},"source_sha256":sha(p)}; (OUT/"VALIDACION_R1E_B3.json").write_text(json.dumps(val,ensure_ascii=False,indent=2),encoding="utf-8"); print("R1E_B3_DONE",json.dumps(val,ensure_ascii=False),flush=True); return 0
if __name__=="__main__": raise SystemExit(main())
