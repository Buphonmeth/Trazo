#!/usr/bin/env python3
"""Despachador local para la pestaña nativa Laboratorio. Ejecuta herramientas existentes,no las sustituye."""
import json,subprocess,sys,time
from datetime import datetime,timezone
from pathlib import Path
from trazo_calidad_pose import calificar_pose
ROOT=Path(__file__).resolve().parent.parent; V=ROOT/"docs/references/motor_proporciones/t3_rgb_v2"; OUT=V/"laboratorio_R1"; OUT.mkdir(parents=True,exist_ok=True); BLENDER=r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def notify_lab(action,ok,report,elapsed=0.0,summary=None,warning=False):
    try:
        import os
        from trazo_notificacion import notify_report_ready
        ev=notify_report_ready("Trazo Laboratorio: "+action,("Acción terminada; resultado aproximado con calidad limitada" if warning else ("Acción terminada" if ok else "Acción con error")),str(report),kind="laboratorio_accion",status=("ADVERTENCIA" if warning else ("OK" if ok else "ERROR")),exit_code=(0 if ok else 1),summary={"action":action,"elapsed_s":elapsed,"auto":summary or {}},desktop=not bool(os.environ.get("TRAZO_NO_DESKTOP_NOTIFY")))
        return True
    except Exception as e:
        state(notification_error=str(e)); return False
def state(**kw):
    p=OUT/"LAB_ESTADO.json"; old={}
    if p.exists():
        try: old=json.loads(p.read_text(encoding="utf-8"))
        except Exception: old={}
    old.update(kw); old["schema"]="trazo.t3_rgb_v2.laboratorio_estado/1"; old["updated_at_utc"]=now(); p.write_text(json.dumps(old,ensure_ascii=False,indent=2),encoding="utf-8")
def cp2_quality(action):
    """Devuelve calidad graduada de CP2; nunca se usa como veto de utilidad."""
    try:
        if action=="cp2_rigido":
            p=V/"cp2_posefit07_R1/CP2_RIGID_BASELINE.json"
            d=json.loads(p.read_text(encoding="utf-8"))
            m=d.get("metrics") or {}; je=m.get("joint_error_pct_height") or {}; si=m.get("silhouette") or {}
            q=calificar_pose({"lower_all6_mean_pct":je.get("lower_all6_mean"),"upper_rest6_mean_pct":je.get("upper_rest6_mean"),"iou":si.get("iou_t3_warped_vs_sapiens2_foreground")})
            q.update({"source":str(p.relative_to(ROOT)).replace("\\","/"),"reference_status":d.get("status")})
            return q
        p=V/"cp2_posefit07_articulado_R1/CP2_METRICS.json"
        d=json.loads(p.read_text(encoding="utf-8")); si=d.get("silhouette") or {}
        q=calificar_pose({"lower_all6_mean_pct":d.get("lower_all6_mean_pct"),"upper_rest6_mean_pct":d.get("upper_rest6_mean_pct"),"iou":si.get("iou")})
        q.update({"source":str(p.relative_to(ROOT)).replace("\\","/"),"reference_status":d.get("status")})
        return q
    except Exception as e:
        return {"schema":"trazo.calidad_pose/1","nivel":"SIN_EVALUAR","aspectos_en_referencia":0,"aspectos_totales":3,"brechas":[repr(e)],"recomendacion":"Completar CP2 para graduar la pose; no bloquear el resto del diagnóstico.","modo_aproximado_permitido":True,"error":repr(e)}
def run(action):
    py=sys.executable; tools=ROOT/"tools"
    # Serializar applies: dos pulsaciones de Guardar mientras corre la cadena
    # dejarían órbitas parciales mezcladas de dos modelos distintos.
    if action=="aplicar":
        import atexit, os
        lock=ROOT/"build/trazo_aplicar.lock"
        try:
            fd=os.open(str(lock),os.O_CREAT|os.O_EXCL|os.O_WRONLY); os.write(fd,str(os.getpid()).encode()); os.close(fd)
            atexit.register(lambda: lock.unlink(missing_ok=True))
        except FileExistsError:
            print("APLICAR_YA_EN_CURSO: otro guardado está terminando render/vistas; espera a que desaparezca el aviso.",flush=True); return 0
    cmds={
      "aplicar":[BLENDER,"--background",str(ROOT/"assets/models/base_t3/trazo_base_t3_v02_medial_pose_v03.blend"),"--python",str(tools/"blender_t3_editor_apply.py"),"--","--state",str(V/"editor_tamano/EDITOR_TAMANO_STATE.json"),"--out-blend",str(ROOT/"assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend"),"--out-glb",str(ROOT/"assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.glb"),"--render-before",str(ROOT/"docs/media/3d/candidates/t3_editor_state/before_front.png"),"--render-after",str(ROOT/"docs/media/3d/candidates/t3_editor_state/after_custom_front.png"),"--manifest",str(V/"editor_aplicar_R1/EDITOR_APPLY_STATE.json"),"--label","personalizado_desde_app"],
      "jiggle_ligero":[BLENDER,"--background","--python-exit-code","1",str(ROOT/"assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend"),"--python",str(tools/"blender_t3_jiggle_rig.py"),"--","--out-blend",str(ROOT/"assets/models/candidates/t3_jiggle_v1/trazo_t3_jiggle_candidate.blend"),"--out-glb",str(ROOT/"assets/models/candidates/t3_jiggle_v1/trazo_t3_jiggle_candidate.glb"),"--manifest",str(ROOT/"assets/models/candidates/t3_jiggle_v1/TRAZO_JIGGLE_MANIFEST.json"),"--label","auto_jiggle_tras_aplicar"],
      "orbitas":[BLENDER,"--background","--python-exit-code","1",str(ROOT/"assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.blend"),"--python",str(tools/"blender_t3_turnaround.py"),"--","--out-dir",str(ROOT/"docs/media/3d/candidates/t3_editor_state/orbit"),"--samples","8"],
      "jiggle_periodico":[BLENDER,"--background","--python-exit-code","1",str(ROOT/"assets/models/candidates/t3_jiggle_v1/trazo_t3_jiggle_candidate.blend"),"--python",str(tools/"blender_t3_jiggle_periodico_lateral.py")],
      "animacion_giratoria":[BLENDER,"--background","--python-exit-code","1",str(ROOT/"assets/models/candidates/t3_jiggle_periodico_v1/trazo_t3_jiggle_periodico_lateral.blend"),"--python",str(tools/"blender_t3_base_gira_jiggle.py"),"--","--out-dir",str(ROOT/"docs/media/3d/candidates/t3_editor_state/orbit/jiggle_spin"),"--frames","36","--fps","12","--samples","4","--width","480","--height","640"],
      "campana_multivista":[py,"-X","utf8",str(tools/"trazo_campana_pareto_malla_activa.py")],
      "simetria":[py,str(tools/"trazo_simetria.py")],
      "progreso_forma":[py,str(tools/"trazo_consumidor_forma.py")],
      "forward_completo":[py,str(tools/"trazo_forward_t3_completo.py")],
      "propuesta_forma":[py,str(tools/"trazo_optimizador_forma_completo.py")],
      "cp1_07":[py,str(tools/"trazo_cp1_observation07.py")],
      "perspectiva_07":[py,str(tools/"trazo_correccion_perspectiva.py"),"--pose","07"],
      "cp2_rigido":[py,str(tools/"trazo_cp2_posefit07_baseline.py")],
      "cp2_articulado":[py,str(tools/"trazo_cp2_articulado07.py")],
      "recetas":[py,str(tools/"trazo_recetas_rescate.py"),"validate"],
      "informe":[py,str(tools/"trazo_rgb_informe_local.py")],
      "review":[py,str(tools/"trazo_review.py")],
      "consenso":[py,str(tools/"trazo_consensus.py")],
      "wireframe_mesh":[py,str(tools/"trazo_wireframe_mesh.py"),"--all"],
      "fusion_rgb":[py,str(tools/"trazo_rgb_fusion.py")],
      "pose_articulado":[py,str(tools/"trazo_pose_articulated.py")],
      "r6_pliegue":[py,str(tools/"trazo_r6_cleft.py")],
      "pose_normalize":[py,str(tools/"trazo_pose_normalize.py")],
      "wireframe_dense":[py,str(tools/"trazo_wireframe_dense.py"),"--all"],
      "analizar_referencia":[py,str(tools/"trazo_rgb_observer_onnx.py")],
      "landmark_descriptors":[py,str(tools/"trazo_rgb_landmark_descriptors_r0b.py")],
      "observer_r0c":[py,str(tools/"trazo_rgb_observer_onnx_r0c.py")],
      "silhouette_dense_r2a":[py,str(tools/"trazo_rgb_dense_silhouette_r2a.py")],
      "silhouette_batch_r2b":[py,str(tools/"trazo_rgb_silhouette_batch_r2b.py")],
      "integration_rgb":[py,str(tools/"trazo_rgb_integration.py"),"build"],
      "launcher_prioridad1":[py,str(tools/"trazo_local_sweep.py"),"run","--config",str(tools/"configs/priority1_referencia.json"),"--run-id","prioridad1_desde_app_20261224"]}
    if action=="mantenimiento":
        import msvcrt
        lockpath=OUT/"MANTENIMIENTO_AUTO.lock"
        lf=open(lockpath,"a+b")
        lf.seek(0,2)
        if lf.tell()==0:
            lf.write(b"0"); lf.flush()
        lf.seek(0)
        try:
            msvcrt.locking(lf.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            lf.close(); return 0
        try:
            state(auto_mantenimiento="EN_CURSO",auto_mantenimiento_inicio_utc=now(),auto_mantenimiento_origen="app_modulos")
            r=run("simetria")
            state(auto_mantenimiento=("TERMINADO_OK" if r==0 else "ERROR"),auto_mantenimiento_fin_utc=now(),auto_mantenimiento_returncode=r)
            return r
        except Exception as e:
            state(auto_mantenimiento="ERROR",auto_mantenimiento_error=str(e),auto_mantenimiento_fin_utc=now()); raise
        finally:
            try:
                lf.seek(0); msvcrt.locking(lf.fileno(),msvcrt.LK_UNLCK,1)
            except OSError:
                pass
            lf.close()
    if action not in cmds and action not in ("cadena","pose_workflow07"): raise SystemExit("accion desconocida")
    # Etapas que NO requieren botón: mantenimiento y dependencias se encadenan solas.
    deps={"aplicar":["recetas","informe","review","jiggle_ligero","orbitas","jiggle_periodico","animacion_giratoria"],"simetria":["progreso_forma","forward_completo","propuesta_forma","informe","review"],"cp1_07":["simetria","informe","review"],"cp2_rigido":["informe","review"],"cp2_articulado":["informe","review"],"wireframe_mesh":["wireframe_dense","consenso","review","informe"],"wireframe_dense":[],"consenso":["review","informe"],"informe":["review"],"recetas":[],"review":[],"campana_multivista":[],"fusion_rgb":["informe","review"],"pose_articulado":["pose_normalize"],"r6_pliegue":[],"pose_normalize":[],"analizar_referencia":["landmark_descriptors","observer_r0c","silhouette_dense_r2a","silhouette_batch_r2b","integration_rgb","fusion_rgb","informe","review"],"landmark_descriptors":[],"observer_r0c":[],"silhouette_dense_r2a":[],"silhouette_batch_r2b":[],"integration_rgb":["fusion_rgb","informe","review"],"jiggle_ligero":[]}
    def auto_chain(parent):
        results=[]
        for i,sub in enumerate(deps.get(parent,[])):
            state(last_action=parent+" → auto "+sub,status="EJECUTANDO",started_at_utc=now(),returncode=None,auto_status="EN_CURSO",auto_step=sub,auto_index=i+1,auto_total=len(deps.get(parent,[])),progress_current=i+1,progress_total=len(deps.get(parent,[]))+1,message="Etapa automática en segundo plano;no requiere botón.")
            t0=time.time()
            cmd=list(cmds[sub])
            if sub=="landmark_descriptors":
                import hashlib
                r0m=V/"observaciones_R0/OBSERVACIONES_R0_MANIFEST.json"
                cmd += ["--expected-r0-manifest",hashlib.sha256(r0m.read_bytes()).hexdigest()]
            with (OUT/("auto_"+sub+".log")).open("w",encoding="utf-8") as f:
                rr=subprocess.run(cmd,cwd=str(ROOT),stdout=f,stderr=subprocess.STDOUT)
            results.append({"step":sub,"returncode":rr.returncode,"elapsed_s":round(time.time()-t0,2)})
            if rr.returncode!=0: break
        ok=all(x["returncode"]==0 for x in results) and len(results)==len(deps.get(parent,[]))
        report={"schema":"trazo.t3_rgb_v2.auto_chain/1","parent":parent,"finished_at_utc":now(),"steps":results,"ok":ok}
        (OUT/"AUTO_ENCADENADO.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        return results,ok
    if action=="cadena":
        steps=["informe","simetria","progreso_forma","forward_completo","propuesta_forma","recetas","aplicar","cp2_rigido","cp2_articulado","cp1_07","wireframe_mesh","consenso","review"]; report=[]
        for i,sub in enumerate(steps):
            state(last_action="cadena "+str(i+1)+"/"+str(len(steps))+" ("+sub+")",status="EJECUTANDO",started_at_utc=now(),returncode=None,progress_current=i,progress_total=len(steps),message="Cadena local en curso;puede tardar varios minutos.")
            t0=time.time()
            with (OUT/("cadena_"+sub+".log")).open("w",encoding="utf-8") as f: rr=subprocess.run(cmds[sub],cwd=str(ROOT),stdout=f,stderr=subprocess.STDOUT)
            report.append({"step":sub,"returncode":rr.returncode,"elapsed_s":round(time.time()-t0,2)})
            if rr.returncode!=0: break
        ok=all(x["returncode"]==0 for x in report) and len(report)==len(steps); q=cp2_quality("cp2_articulado"); warning=bool(ok and q["nivel"]!="ALTA")
        (OUT/"CADENA_RESULTADO.json").write_text(json.dumps({"started_at_utc":now(),"steps":report,"ok":ok,"calidad_pose":q,"modo_aproximado_permitido":True},ensure_ascii=False,indent=2),encoding="utf-8")
        subprocess.run([py,str(tools/"trazo_ui_status.py")],cwd=str(ROOT),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        state(last_action="cadena",status=("ERROR" if not ok else ("TERMINADO_CON_ADVERTENCIAS" if warning else "TERMINADO_OK")),finished_at_utc=now(),returncode=0 if ok else 1,elapsed_s=round(sum(x["elapsed_s"] for x in report),2),log="docs/references/motor_proporciones/t3_rgb_v2/laboratorio_R1/CADENA_RESULTADO.json",pose_quality=q["nivel"],calidad_pose=q,modo_aproximado_permitido=True,gate_ok=None,downstream_allowed=None,message=("Cadena completa terminada; calidad de pose "+q["nivel"]+". Revisa CADENA_RESULTADO.json" if ok else "Cadena interrumpida; revisa CADENA_RESULTADO.json"),progress_current=len(steps),progress_total=len(steps),notified=notify_lab("cadena",ok,OUT/"CADENA_RESULTADO.json",round(sum(x["elapsed_s"] for x in report),2),{"steps":len(report),"pose_quality":q["nivel"]},warning=warning)); return 0 if ok else 1
    if action=="pose_workflow07":
        steps=["cp1_07","perspectiva_07","cp2_rigido","cp2_articulado","simetria","progreso_forma","forward_completo","propuesta_forma","informe","review"]; rep=[]
        for k,sub in enumerate(steps):
            state(last_action="pose_workflow07 "+str(k+1)+"/"+str(len(steps))+" ("+sub+")",status="EJECUTANDO",started_at_utc=now(),returncode=None,progress_current=k,progress_total=len(steps),message="Flujo de pose07 en curso.")
            t0=time.time()
            with (OUT/("poseflow_"+sub+".log")).open("w",encoding="utf-8") as f: rr=subprocess.run(cmds[sub],cwd=str(ROOT),stdout=f,stderr=subprocess.STDOUT)
            rep.append({"step":sub,"returncode":rr.returncode,"elapsed_s":round(time.time()-t0,2)})
            if rr.returncode!=0: break
        okall=len(rep)==len(steps) and all(x["returncode"]==0 for x in rep); q=cp2_quality("pose_workflow07"); warning=bool(okall and q["nivel"]!="ALTA"); outj=OUT/"POSE_WORKFLOW_RESULT.json"
        outj.write_text(json.dumps({"finished_at_utc":now(),"steps":rep,"execution_ok":okall,"ok":okall,"calidad_pose":q,"modo_aproximado_permitido":True,"outcome":"ERROR" if not okall else ("TERMINADO_CON_ADVERTENCIAS" if warning else "TERMINADO_OK")},ensure_ascii=False,indent=2),encoding="utf-8")
        final_status="ERROR" if not okall else ("TERMINADO_CON_ADVERTENCIAS" if warning else "TERMINADO_OK"); final_code=0 if okall else 1
        mm=q.get("metricas") or {}; final_msg=("Pose07 aproximada · calidad "+q["nivel"]+f" (inferior {mm.get('error_inferior_pct',0):.3f}%, resto {mm.get('error_resto_pct',0):.3f}%, IoU {mm.get('iou',0):.4f}). Resultado útil con reservas; revisar pose." if okall else "Flujo de pose07 con error de ejecución; revisa el log.")
        state(last_action="pose_workflow07",status=final_status,finished_at_utc=now(),returncode=final_code,elapsed_s=round(sum(x["elapsed_s"] for x in rep),2),progress_current=len(steps),progress_total=len(steps),log=str(outj.relative_to(ROOT)).replace("\\","/"),pose_quality=q["nivel"],calidad_pose=q,modo_aproximado_permitido=True,gate_ok=None,downstream_allowed=None,message=final_msg,notified=notify_lab("pose_workflow07",okall,outj,round(sum(x["elapsed_s"] for x in rep),2),{"steps":len(rep),"pose_quality":q["nivel"]},warning=warning))
        subprocess.run([py,str(tools/"trazo_ui_status.py")],cwd=str(ROOT),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); return final_code
    log=OUT/(action+".log"); state(last_action=action,status="EJECUTANDO",started_at_utc=now(),returncode=None,progress_current=0,progress_total=1,message="Herramienta local lanzada desde la app;puede tardar.")
    t=time.time()
    with log.open("w",encoding="utf-8") as f:
        r=subprocess.run(cmds[action],cwd=str(ROOT),stdout=f,stderr=subprocess.STDOUT)
    # regenerar estado que lee la app
    subprocess.run([py,str(tools/"trazo_ui_status.py")],cwd=str(ROOT),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    ok=r.returncode==0; auto=[]; auto_ok=True
    if ok: auto,auto_ok=auto_chain(action)
    okall=ok and auto_ok; q=cp2_quality(action) if action in ("cp2_rigido","cp2_articulado") else None; warning=bool(okall and q is not None and q["nivel"]!="ALTA")
    final_status="ERROR" if not okall else ("TERMINADO_CON_ADVERTENCIAS" if warning else "TERMINADO_OK"); final_code=0 if okall else (r.returncode if r.returncode else 1)
    mm=q.get("metricas") if q else {}; final_msg=(f"CP2 ejecutado · calidad {q['nivel']} · inferior {mm.get('error_inferior_pct',0):.2f}% · resto {mm.get('error_resto_pct',0):.2f}% · IoU {mm.get('iou',0):.4f} · aproximado útil; revisar pose." if warning else ("Herramienta y etapas automáticas terminadas." if okall else "Revisa el error de la herramienta o de una etapa automática."))
    state(last_action=action,status=final_status,finished_at_utc=now(),returncode=final_code,elapsed_s=round(time.time()-t,2),log=str(log.relative_to(ROOT)).replace("\\","/"),auto_steps=auto,auto_status="OK" if auto_ok else "ERROR",message=final_msg,progress_current=1+len(auto),progress_total=1+len(deps.get(action,[])),pose_quality=q["nivel"] if q else None,calidad_pose=q,modo_aproximado_permitido=True,gate_ok=None,gate=None)
    state(notified=notify_lab(action,okall,OUT/"LAB_ESTADO.json",round(time.time()-t,2),{"auto_ok":auto_ok,"auto_steps":len(auto),"pose_quality":q["nivel"] if q else None},warning=warning))
    subprocess.run([py,str(tools/"trazo_ui_status.py")],cwd=str(ROOT),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return final_code
if __name__=="__main__":
    try: raise SystemExit(run(sys.argv[1]))
    except SystemExit: raise
    except Exception as e:
        state(status="ERROR",message=str(e),finished_at_utc=now()); raise SystemExit(1)
