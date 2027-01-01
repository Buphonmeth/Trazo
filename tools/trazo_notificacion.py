#!/usr/bin/env python3
"""Notificación local de fin de proceso/reporte listo.

Siempre escribe un evento JSONL persistente; además intenta un toast de Windows
con winotify vendorizado. Un fallo del toast nunca altera el proceso que avisa.
"""
from __future__ import annotations
import argparse,hashlib,json,os,sys,uuid
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
DEFAULT_DIR=ROOT/"docs/references/motor_proporciones/t3_rgb_v2/notificaciones"
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def _rel(p):
    try: return str(Path(p).resolve().relative_to(ROOT)).replace("\\","/")
    except Exception: return str(Path(p))
def _toast(title,message,report_path):
    if os.environ.get("TRAZO_NO_DESKTOP_NOTIFY","").strip() in ("1","true","yes","on"):
        return {"requested":False,"dispatched":False,"reason":"TRAZO_NO_DESKTOP_NOTIFY"}
    if os.name!="nt":
        return {"requested":False,"dispatched":False,"reason":"no_windows"}
    deps=ROOT/"build/vendor/notification_deps"
    if deps.exists() and str(deps) not in sys.path: sys.path.insert(0,str(deps))
    try:
        from winotify import Notification,audio
        toast=Notification(app_id="Trazo",title=str(title)[:80],msg=str(message)[:250],duration="long",launch=Path(report_path).resolve().as_uri() if report_path else "")
        try: toast.set_audio(audio.Default,loop=False)
        except Exception: pass
        toast.show()
        return {"requested":True,"dispatched":True,"reason":"winotify_async_powershell","package":"winotify","note":"dispatch best-effort; la visibilidad depende del escritorio/focus assist"}
    except Exception as ex:
        return {"requested":True,"dispatched":False,"reason":"toast_error","error":repr(ex)}
def notify_report_ready(title,message,report_path,kind="informe_listo",status="OK",exit_code=0,summary=None,event_dir=None,desktop=True):
    event_dir=Path(event_dir) if event_dir else DEFAULT_DIR
    event_dir.mkdir(parents=True,exist_ok=True)
    rp=Path(report_path); norm=rp if rp.is_absolute() else ROOT/rp
    event={"schema":"trazo.notification.report_ready/1","id":"ntf-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid.uuid4().hex[:8],"timestamp_utc":datetime.now(timezone.utc).isoformat(timespec="seconds"),"kind":kind,"status":status,"title":title,"message":message,"report_path":_rel(norm),"report_exists":norm.exists(),"report_sha256":sha(norm) if norm.exists() else None,"exit_code":int(exit_code),"summary":summary or {}}
    if desktop:
        toast=_toast(title,message,norm)
    else:
        toast={"requested":False,"dispatched":False,"reason":"desktop_disabled_by_caller"}
    event["desktop"]=toast
    log=event_dir/"NOTIFICACIONES_T3.jsonl"
    with open(log,"a",encoding="utf-8") as f: f.write(json.dumps(event,ensure_ascii=False)+"\n")
    return {"event_id":event["id"],"log":_rel(log),"report_path":event["report_path"],"desktop":toast}
def main():
    ap=argparse.ArgumentParser(description="Trazo: registrar y avisar que un informe está listo")
    sub=ap.add_subparsers(dest="cmd",required=True)
    s=sub.add_parser("send"); s.add_argument("--title",required=True); s.add_argument("--message",required=True); s.add_argument("--report",required=True); s.add_argument("--kind",default="informe_listo"); s.add_argument("--status",default="OK"); s.add_argument("--exit-code",type=int,default=0); s.add_argument("--summary-json",default="{}"); s.add_argument("--event-dir"); s.add_argument("--no-desktop",action="store_true")
    t=sub.add_parser("selftest"); t.add_argument("--event-dir",default=str(ROOT/"build/notificaciones_test")); t.add_argument("--no-desktop",action="store_true")
    a=ap.parse_args()
    if a.cmd=="send":
        try: summary=json.loads(a.summary_json)
        except Exception: summary={"raw":a.summary_json}
        out=notify_report_ready(a.title,a.message,a.report,kind=a.kind,status=a.status,exit_code=a.exit_code,summary=summary,event_dir=a.event_dir,desktop=not a.no_desktop)
    else:
        # El selftest apunta a un informe real ya generado; no crea evidencia falsa en el informe.
        rp=ROOT/"docs/INFORME_LOCAL_T3_RGB.md"
        if not rp.exists(): raise SystemExit("Falta docs/INFORME_LOCAL_T3_RGB.md para selftest")
        out=notify_report_ready("Trazo - prueba de notificación","El informe local está disponible. Prueba de aviso de fin de proceso.","docs/INFORME_LOCAL_T3_RGB.md",kind="selftest_notificacion",status="OK",exit_code=0,summary={"selftest":True},event_dir=a.event_dir,desktop=not a.no_desktop)
    print("NOTIFICACION",json.dumps(out,ensure_ascii=True))
    return 0
if __name__=="__main__": raise SystemExit(main())
