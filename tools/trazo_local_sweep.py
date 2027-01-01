#!/usr/bin/env python3
"""Lanzador local de barridos predeclarados, con trials aislados y auditoría agregada.

Uso:
  python tools/trazo_local_sweep.py run --config tools/configs/sweep_selftest.json
  python tools/trazo_local_sweep.py run --config ... --resume-dir docs/.../sweeps/<id>/<run_id>
No usa red, no ejecuta shell y no modifica datos fuente. Los trials escriben su propio metrics.json.
"""
from __future__ import annotations
import argparse,hashlib,itertools,json,os,re,subprocess,sys,time
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def getpath(o,path):
    cur=o
    for k in path.split("."):
        if not isinstance(cur,dict) or k not in cur: return None
        cur=cur[k]
    return cur
def safe(s): return re.sub(r"[^A-Za-z0-9_.-]+","-",str(s))[:80]
def test_like_keys(obj,prefix=""):
    """Devuelve rutas de claves de métricas que parecen test/heldout (para trials no finales)."""
    found=[]
    if isinstance(obj,dict):
        for k,v in obj.items():
            path=f"{prefix}.{k}" if prefix else str(k)
            if any(tok in str(k).lower() for tok in ("test","heldout")): found.append(path)
            found.extend(test_like_keys(v,path))
    elif isinstance(obj,list):
        for i,v in enumerate(obj): found.extend(test_like_keys(v,f"{prefix}[{i}]"))
    return found
def validate_config(cfg):
    for k in ["schema","id","description","command","parameters","working_dir","timeout_s","budget_s","max_trials","ranking","acceptance"]:
        if k not in cfg: raise ValueError(f"config falta {k}")
    if cfg["schema"]!="trazo.local_sweep.config/1": raise ValueError("schema no soportado")
    if not isinstance(cfg["command"],list) or not cfg["command"] or any(not isinstance(x,str) for x in cfg["command"]): raise ValueError("command debe ser lista no vacía de strings")
    p=cfg["parameters"]
    if not isinstance(p,dict) or not p or any(not isinstance(v,list) or not v for v in p.values()): raise ValueError("parameters debe ser dict de listas no vacías")
    if "seed" not in p: raise ValueError("parameters debe incluir seed para trazabilidad/determinismo")
    r=cfg["ranking"]
    if not isinstance(r,dict) or not isinstance(r.get("metric"),str) or r.get("direction") not in ["lower","higher"]: raise ValueError("ranking inválido")
    if any(tok in r["metric"].lower() for tok in ("test","heldout")) and not cfg.get("exploratory_only",False): raise ValueError("rankear por test/heldout está prohibido salvo exploratory_only=true")
    a=cfg["acceptance"]
    if not isinstance(a,dict) or not isinstance(a.get("metric"),str) or a.get("op") not in ["<=","<",">=",">","==","!="] or "threshold" not in a: raise ValueError("acceptance inválido")
    for k in ("timeout_s","budget_s"):
        if not isinstance(cfg[k],(int,float)) or cfg[k]<=0: raise ValueError(f"{k} debe ser positivo")
    if not isinstance(cfg["max_trials"],int) or cfg["max_trials"]<=0: raise ValueError("max_trials debe entero positivo")
    if not isinstance(cfg["working_dir"],str): raise ValueError("working_dir inválido")
    return True
def expand(cfg):
    names=list(cfg["parameters"].keys()); return [dict(zip(names,vals)) for vals in itertools.product(*(cfg["parameters"][n] for n in names))]
def trial_id(idx,params): return f"t{idx:04d}_"+safe("_".join(f"{k}={params[k]}" for k in ordered_params(params)))
def ordered_params(params): return list(params.keys())
def substitute(token,params,ctx):
    s=str(token)
    for k,v in params.items(): s=s.replace("{"+k+"}",str(v))
    for k,v in ctx.items(): s=s.replace(k,str(v))
    return s
def child_env(params,tid,metrics_path,final=False):
    env=dict(os.environ); env["TRAZO_SWEEP_TRIAL_ID"]=tid; env["TRAZO_SWEEP_METRICS"]=str(metrics_path); env["TRAZO_SWEEP_FINAL_EVAL"]="1" if final else "0"; env["PYTHONUTF8"]="1"; env.update({"TRAZO_PARAM_"+k.upper():str(v) for k,v in params.items()}); return env
def _read_result(path):
    try: return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception: return None
def run_trial(work,cfg,params,idx,deadline,config_sha):
    tid=trial_id(idx,params); td=work/"trials"/tid; td.mkdir(parents=True,exist_ok=True); metrics_path=td/"metrics.json"; rp=td/"result.json"
    if rp.exists():
        old=_read_result(rp)
        if old and old.get("status")=="completed":
            if old.get("config_sha256")!=config_sha: raise RuntimeError(f"resume integrity: config distinta en {tid}")
            if not metrics_path.exists() or old.get("metrics_sha256")!=sha(metrics_path): raise RuntimeError(f"resume integrity: metrics hash cambiado en {tid}")
            if test_like_keys(old.get("metrics",{})): raise RuntimeError(f"resume integrity: métricas test en trial normal {tid}")
            return old,True
    remain=max(0.1,deadline-time.monotonic()); timeout=min(float(cfg["timeout_s"]),remain); ctx={"{python}":sys.executable,"{out_dir}":str(td),"{trial_id}":tid,"{metrics_path}":str(metrics_path)}; cmd=[substitute(t,params,ctx) for t in cfg["command"]]; env=child_env(params,tid,metrics_path,False)
    (td/"trial.json").write_text(json.dumps({"trial_id":tid,"index":idx,"params":params,"command":cmd,"working_dir":cfg["working_dir"],"timeout_s":timeout,"config_sha256":config_sha},ensure_ascii=False,indent=2),encoding="utf-8"); st=time.monotonic(); status="completed"; rc=None; err=""
    try:
        r=subprocess.run(cmd,cwd=str(ROOT/cfg["working_dir"]),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,shell=False); rc=r.returncode; (td/"stdout.txt").write_text(r.stdout.decode("utf-8","replace"),encoding="utf-8"); (td/"stderr.txt").write_text(r.stderr.decode("utf-8","replace"),encoding="utf-8")
        if rc!=0: status="failed"; err=f"returncode {rc}"
    except subprocess.TimeoutExpired as e:
        status="timeout"; err="timeout"; (td/"stdout.txt").write_text((e.stdout or b"").decode("utf-8","replace") if isinstance(e.stdout,(bytes,bytearray)) else (e.stdout or ""),encoding="utf-8"); (td/"stderr.txt").write_text((e.stderr or b"").decode("utf-8","replace") if isinstance(e.stderr,(bytes,bytearray)) else (e.stderr or ""),encoding="utf-8")
    metrics={}
    if metrics_path.exists():
        try: metrics=json.loads(metrics_path.read_text(encoding="utf-8"))
        except Exception as ex: err=(err+"; "+str(ex)).strip("; "); status="failed_metrics"
    if status=="completed":
        tk=test_like_keys(metrics)
        if tk: status="protocol_violation"; err="métricas test/heldout en trial normal: "+",".join(tk[:4])
    if status=="completed":
        val=getpath(metrics,cfg["ranking"]["metric"])
        if not isinstance(val,(int,float)): status="failed_metric"; err=f"sin métrica ranking {cfg['ranking']['metric']}"
    res={"trial_id":tid,"index":idx,"params":params,"status":status,"returncode":rc,"error":err,"duration_s":round(time.monotonic()-st,3),"metrics":metrics,"metrics_sha256":sha(metrics_path) if metrics_path.exists() else None,"config_sha256":config_sha}; rp.write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding="utf-8"); return res,False
def compare(v,op,th):
    if not isinstance(v,(int,float)): return None
    return {"<=":v<=th,"<":v<th,">=":v>=th,">":v>th,"==":v==th,"!=":v!=th}[op]
def final_eval(work,cfg,best,config_sha):
    fd=work/"final_eval"; fd.mkdir(parents=True,exist_ok=True); mp=fd/"metrics.json"; rp=fd/"result.json"
    if rp.exists():
        old=_read_result(rp)
        if old and old.get("status")=="completed" and old.get("trial_id")==best["trial_id"]:
            if old.get("config_sha256")!=config_sha: raise RuntimeError("resume integrity: config distinta en final_eval")
            if not mp.exists() or old.get("metrics_sha256")!=sha(mp): raise RuntimeError("resume integrity: metrics hash cambiado en final_eval")
            return old,True
    ctx={"{python}":sys.executable,"{out_dir}":str(fd),"{trial_id}":best["trial_id"]+"_final","{metrics_path}":str(mp)}; cmd=[substitute(t,best["params"],ctx) for t in cfg["command"]]; env=child_env(best["params"],best["trial_id"]+"_final",mp,True); st=time.monotonic(); status="completed"; rc=None; err=""
    try:
        r=subprocess.run(cmd,cwd=str(ROOT/cfg["working_dir"]),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=float(cfg["timeout_s"]),shell=False); rc=r.returncode; (fd/"stdout.txt").write_text(r.stdout.decode("utf-8","replace"),encoding="utf-8"); (fd/"stderr.txt").write_text(r.stderr.decode("utf-8","replace"),encoding="utf-8")
        if rc!=0: status="failed"; err=f"returncode {rc}"
    except subprocess.TimeoutExpired: status="timeout"; err="timeout"
    metrics={}
    if mp.exists():
        try: metrics=json.loads(mp.read_text(encoding="utf-8"))
        except Exception as ex: status="failed_metrics"; err=str(ex)
    res={"trial_id":best["trial_id"],"params":best["params"],"status":status,"returncode":rc,"error":err,"duration_s":round(time.monotonic()-st,3),"metrics":metrics,"metrics_sha256":sha(mp) if mp.exists() else None,"config_sha256":config_sha}; rp.write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding="utf-8"); return res,False
def write_report(work,cfg,run_id,config_sha,planned,results,best,final,processed,elapsed,stopped):
    a=cfg["acceptance"]; fv=getpath(final.get("metrics",{}),a["metric"]) if final else None; passed=compare(fv,a["op"],a["threshold"]) if final and final.get("status")=="completed" else None; verdict=("ACEPTA_CRITERIO_CONFIGURADO" if passed else "NO_ACEPTA_CRITERIO_CONFIGURADO") if passed is not None else ("NO_FINALIST" if not best else "SIN_EVALUACION_FINAL_VALIDA")
    rows=[]
    for r in results:
        rv=getpath(r.get("metrics",{}),cfg["ranking"]["metric"]); ps=", ".join(f"{k}={v}" for k,v in r["params"].items()); rows.append(f"| {r['trial_id']} | {r['status']} | {ps} | {rv if rv is not None else '—'} | {r.get('duration_s','—')} | {r.get('error') or ''} |")
    md=["# Barrido local — "+cfg["id"],"",f"Generado `{now()}` · run `{run_id}` · config SHA `{config_sha}`","",cfg["description"],"","## Reglas","",f"- Ranking por **{cfg['ranking']['metric']}** ({cfg['ranking']['direction']})." if not any(t in cfg['ranking']['metric'].lower() for t in ('test','heldout')) else f"- **EXPLORATORIO:** ranking por `{cfg['ranking']['metric']}` autorizado; no confirmatorio.","- Sólo `final_eval` puede contener métricas de test; un trial normal con clave test/heldout se marca `protocol_violation`.","- La evaluación final se ejecuta una sola vez al ganador con `TRAZO_SWEEP_FINAL_EVAL=1`.","- Trials planificados: **"+str(len(planned))+"**; procesados o reanudados: **"+str(processed)+"**; máximo: "+str(cfg["max_trials"])+"; presupuesto: "+str(cfg["budget_s"])+" s; transcurrido: "+str(round(elapsed,2))+" s.",f"- Criterio de aceptación configurado: `{a['metric']} {a['op']} {a['threshold']}`.",""]
    if stopped: md += [f"> **Parada:** {stopped}",""]
    md += ["## Trials","","| Trial | Estado | Parámetros | Ranking metric | s | Error |","|---|---|---|---:|---:|---|"]+rows+[""]
    if best:
        md += ["## Finalista elegido por validación","",f"- Trial: `{best['trial_id']}`",f"- Parámetros: `{json.dumps(best['params'],ensure_ascii=False)}`",f"- Valor ranking: **{getpath(best['metrics'],cfg['ranking']['metric'])}**","","## Evaluación final única",""]
        if final and final.get("status")=="completed": md += [f"- Estado: `{final['status']}`",f"- Valor `{a['metric']}`: **{fv}**",f"- Criterio: `{a['metric']} {a['op']} {a['threshold']}` → **{passed}**",f"- Dictamen: **{verdict}**",""]
        else: md += [f"- Estado final: `{final.get('status') if final else None}`; error: `{final.get('error') if final else 'sin ejecución'}`","",f"Dictamen: **{verdict}**",""]
    else: md += ["## Resultado","","**NO_FINALIST:** ningún trial produjo métrica de ranking válida.",""]
    md += ["## Límites de auditoría","","- Un PASS de ejecución no valida capacidad científica; sólo el protocolo/experimento declarado puede hacerlo.","- Un test ya observado antes del barrido deja de ser confirmatorio para nuevas variantes; debe documentarse como exploratorio.","- No se borran trials fallidos ni violaciones. El barrido no decide umbrales ni promedios de tamaños.","- Evidencia por trial en `trials/*/{trial.json,metrics.json,stdout.txt,stderr.txt,result.json}` y `final_eval/`.",""]
    (work/"SWEEP_REPORT.md").write_text("\n".join(md),encoding="utf-8"); idx={"schema":"trazo.local_sweep.index/2","run_id":run_id,"generated_at_utc":now(),"config":cfg,"config_sha256":config_sha,"planned_trials":len(planned),"processed_trials":processed,"elapsed_s":round(elapsed,2),"stopped":stopped,"trials":results,"selected_by_validation":best,"final_eval":final,"final_value":fv,"final_acceptance_passed":passed,"verdict":verdict}; (work/"SWEEP_INDEX.json").write_text(json.dumps(idx,ensure_ascii=False,indent=2),encoding="utf-8"); return idx
def main():
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd",required=True); rp=sub.add_parser("run"); rp.add_argument("--config",required=True); rp.add_argument("--resume-dir"); rp.add_argument("--run-id"); args=ap.parse_args(); cp=Path(args.config)
    if not cp.is_absolute(): cp=ROOT/cp
    cfg=json.loads(cp.read_text(encoding="utf-8")); validate_config(cfg); csha=sha(cp); planned=expand(cfg)
    if args.resume_dir:
        work=Path(args.resume_dir); work=work if work.is_absolute() else ROOT/work; meta_p=work/"run_meta.json"
        if not meta_p.exists(): raise SystemExit("RESUME_RECHAZADO: falta run_meta.json; no reanudar carpeta desconocida")
        meta=json.loads(meta_p.read_text(encoding="utf-8"))
        if meta.get("config_sha256")!=csha: raise SystemExit("RESUME_RECHAZADO: config_sha256 no coincide con el run original")
        if meta.get("planned_count")!=len(planned): raise SystemExit("RESUME_RECHAZADO: planned_count no coincide")
        run_id=meta["run_id"]
    else:
        run_id=args.run_id or cfg["id"]+"_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"); work=ROOT/"docs/references/motor_proporciones/t3_rgb_v2/sweeps"/cfg["id"]/run_id
        if work.exists() and any(work.iterdir()): raise SystemExit(f"RUN_EXISTE: {work}; use --run-id nuevo o --resume-dir")
        work.mkdir(parents=True,exist_ok=True); (work/"run_meta.json").write_text(json.dumps({"schema":"trazo.local_sweep.run/2","run_id":run_id,"config_sha256":csha,"planned_count":len(planned),"created_at_utc":now()},ensure_ascii=False,indent=2),encoding="utf-8")
    (work/"config.json").write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding="utf-8"); start=time.monotonic(); deadline=start+float(cfg["budget_s"]); results=[]; processed=0; stopped=""
    for pos,params in enumerate(planned,1):
        if pos>int(cfg["max_trials"]):
            results.append({"trial_id":trial_id(pos,params),"index":pos,"params":params,"status":"not_run","error":f"max_trials={cfg['max_trials']}"})
        elif time.monotonic()>=deadline:
            results.append({"trial_id":trial_id(pos,params),"index":pos,"params":params,"status":"not_run","error":"budget_s agotado"}); stopped=stopped or "budget_s agotado antes de iniciar trial"
        else:
            res,reused=run_trial(work,cfg,params,pos,deadline,csha); results.append(res); processed+=1; print("TRIAL",res["trial_id"],res["status"],res.get("duration_s"),flush=True)
            if time.monotonic()>=deadline and pos<len(planned): stopped="budget_s agotado tras trial"
    valid=[r for r in results if r.get("status")=="completed" and isinstance(getpath(r.get("metrics",{}),cfg["ranking"]["metric"]),(int,float))]; key=lambda r:getpath(r["metrics"],cfg["ranking"]["metric"]); best=(max(valid,key=key) if cfg["ranking"]["direction"]=="higher" else min(valid,key=key)) if valid else None; final=None
    if best and time.monotonic()<deadline:
        try: final,_=final_eval(work,cfg,best,csha); print("FINAL",final.get("status"),getpath(final.get("metrics",{}),cfg["acceptance"]["metric"]),flush=True)
        except RuntimeError as ex: stopped=(stopped+"; " if stopped else "")+str(ex)
    elif best: stopped=stopped or "sin presupuesto para evaluación final"
    idx=write_report(work,cfg,run_id,csha,planned,results,best,final,processed,time.monotonic()-start,stopped)
    try:
        from trazo_notificacion import notify_report_ready
        notify_report_ready(title="Trazo - barrido terminado",message=f"Barrido {run_id}: {idx.get('verdict')}; procesados {processed}/{len(planned)}; final={idx.get('final_acceptance_passed')}",report_path=work/"SWEEP_REPORT.md",kind="barrido_listo",status=str(idx.get("verdict") or "TERMINADO"),exit_code=0 if best else 2,summary={"run_id":run_id,"verdict":idx.get("verdict"),"planned":len(planned),"processed":processed,"trials":len(results),"completed":len(valid),"selected":best["trial_id"] if best else None,"final_value":idx.get("final_value"),"final_acceptance_passed":idx.get("final_acceptance_passed"),"stopped":stopped,"index":str((work/"SWEEP_INDEX.json").relative_to(ROOT)).replace('\\','/')})
    except Exception as ex:
        print("NOTIFY_ERROR",repr(ex),flush=True)
    print("SWEEP_DONE",json.dumps({"run_dir":str(work),"report":str(work/"SWEEP_REPORT.md"),"trials":len(results),"processed":processed,"completed":len(valid),"selected":best["trial_id"] if best else None,"verdict":idx["verdict"]},ensure_ascii=False)); return 0 if best else 2
if __name__=="__main__": raise SystemExit(main())
