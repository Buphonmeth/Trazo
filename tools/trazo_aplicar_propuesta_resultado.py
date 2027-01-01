#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Aplica automáticamente la propuesta de dosis de imagen al estado editable T3.

Valida el anclaje canónico, respalda el estado previo, escribe las dosis
absolutas propuestas y lanza el render existente sobre la copia candidata.
No toca la T3 fuente ni mide anatomía. El resultado es exploratorio.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2"
OUT = V / "forward_R1/forward_parcial_R1"
PROPOSAL = OUT / "PROPUESTA_DOSIS_COMPLETA.json"
MODEL = V / "forward_R1/forward_completo_R1/J_COMPLETO.json"
STATE = V / "editor_tamano/EDITOR_TAMANO_STATE.json"
APPLY = V / "editor_aplicar_R1/EDITOR_APPLY_STATE.json"
APPLIED = V / "editor_tamano/APLICACION_PROPUESTA_RESULTADO.json"
HISTORY = V / "editor_tamano/historial"
LOG = ROOT / "build/aplicar_propuesta_resultado.log"
LOCK = ROOT / "build/aplicar_propuesta_resultado.lock"


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def atomic_json(path, obj):
    path = Path(path)
    tmp = path.with_name(path.name + f".tmp.{os.getpid()}")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def status(**kw):
    old = {}
    if APPLIED.exists():
        try:
            old = json.loads(APPLIED.read_text(encoding="utf-8"))
        except Exception:
            old = {}
    old.update(kw)
    old["updated_at_utc"] = now()
    atomic_json(APPLIED, old)


def main():
    import msvcrt
    lock = open(LOCK, "a+b")
    lock.seek(0, 2)
    if lock.tell() == 0:
        lock.write(b"0")
        lock.flush()
    lock.seek(0)
    try:
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        lock.close()
        print("PROPUESTA_YA_EN_CURSO")
        return 0
    try:
        for p in (PROPOSAL, MODEL, STATE):
            if not p.exists():
                print("FALTA_ENTRADA", p)
                return 2
        prop = json.loads(PROPOSAL.read_text(encoding="utf-8"))
        model = json.loads(MODEL.read_text(encoding="utf-8"))
        old_state = json.loads(STATE.read_text(encoding="utf-8"))
        if prop.get("inputs", {}).get("j_completo_sha256") != sha(MODEL):
            print("PROPUESTA_OBSOLETA_MODELO", "regenerar la propuesta antes de aplicar")
            return 3
        opt = prop.get("optimizador") or {}
        if opt.get("anclaje_modelo", "").find("dosis_baseline_modelo") < 0:
            print("PROPUESTA_SIN_ANCLAJE_CANONICO", "regenerar la propuesta con el optimizador anclado")
            return 3
        controls = model.get("predictores") or []
        doses = opt.get("dosis_propuesta") or {}
        canonical = opt.get("dosis_modelo_canonica") or {}
        if len(controls) != len(doses) or set(controls) != set(doses):
            print("DOSIS_INCOMPLETAS", len(controls), len(doses))
            return 3
        for c in controls:
            v = doses[c]
            if not isinstance(v, (int, float)) or not math.isfinite(float(v)) or not (0.0 <= float(v) <= 1.0):
                print("DOSIS_FUERA_DE_RANGO", c, v)
                return 3
            if abs(float(canonical.get(c, -999)) - float(model.get("dosis_baseline_modelo", {}).get(c, -998))) > 1e-6:
                print("ANCLAJE_INCOHERENTE", c)
                return 3
        old_morphs = old_state.get("morphs") or {}
        preserved = {k: float(v) for k, v in old_morphs.items() if k not in controls}
        new_morphs = dict(preserved)
        new_morphs.update({c: float(doses[c]) for c in controls})
        stamp = now().replace(":", "-").replace("+00-00", "Z")
        HISTORY.mkdir(parents=True, exist_ok=True)
        backup = HISTORY / f"EDITOR_TAMANO_STATE_ANTES_PROPUESTA_{stamp}.json"
        backup.write_bytes(STATE.read_bytes())
        status(schema="trazo.resultado.aplicar_propuesta_imagen/1", started_at_utc=now(),
               status="APLICANDO_PROPUESTA_EN_CANDIDATO", propuesta_sha256=sha(PROPOSAL),
               modelo_sha256=sha(MODEL), estado_previo_sha256=sha(STATE),
               respaldo=str(backup.relative_to(ROOT)).replace("\\", "/"),
               anclaje_modelo="dosis_baseline_modelo canonica", dosis_absolutas=doses,
               claves_manuales_preservadas=sorted(preserved))
        new_state = {
            "schema": "trazo.t3_rgb_v2.editor_tamano/1",
            "saved_at_utc": now(),
            "mode": "personalizado",
            "applied_to_mesh": False,
            "global_scale": float(old_state.get("global_scale", 1.0)),
            "morphs": new_morphs,
            "note": "Dosis absolutas aplicadas automáticamente desde la propuesta de imagen (objetivos ponderados + forward completo). Copia candidata experimental; no aprobada.",
            "source": {
                "type": "propuesta_imagen",
                "proposal_path": str(PROPOSAL.relative_to(ROOT)).replace("\\", "/"),
                "proposal_sha256": sha(PROPOSAL),
                "model_sha256": sha(MODEL),
                "anclaje_modelo": "dosis_baseline_modelo canonica",
                "claves_manuales_preservadas": sorted(preserved),
                "applied_at_utc": now(),
            },
        }
        atomic_json(STATE, new_state)
        status(estado_nuevo_sha256=sha(STATE), apply_started_at_utc=now())
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("w", encoding="utf-8") as f:
            r = subprocess.run([sys.executable, str(ROOT / "tools/trazo_laboratorio_acciones.py"), "aplicar"],
                               cwd=str(ROOT), stdout=f, stderr=subprocess.STDOUT)
        apply = json.loads(APPLY.read_text(encoding="utf-8")) if APPLY.exists() else {}
        applied_ok = (r.returncode == 0 and apply.get("state", {}).get("sha256") == sha(STATE)
                      and not apply.get("reopen_error") and ((apply.get("candidate") or {}).get("glb_import") or {}).get("ok") is True)
        changed = (apply.get("applied") or {}).get("changed_morphs") or {}
        status(status=("PROPUESTA_APLICADA_Y_RENDERIZADA_NO_APROBADA" if applied_ok else "ERROR_AL_APLICAR"),
               finished_at_utc=now(), apply_returncode=r.returncode, apply_status=apply.get("status"),
               apply_generated_at_utc=apply.get("generated_at_utc"), changed_count=len(changed),
               changed_morphs=changed, render_changed=bool((apply.get("renders") or {}).get("changed")),
               glb_import_ok=bool(((apply.get("candidate") or {}).get("glb_import") or {}).get("ok")),
               log=str(LOG.relative_to(ROOT)).replace("\\", "/"))
        print("PROPUESTA_APLICADA_OK" if applied_ok else "PROPUESTA_APLICADA_CON_ERROR",
              json.dumps({"status": "PROPUESTA_APLICADA_Y_RENDERIZADA_NO_APROBADA" if applied_ok else "ERROR",
                          "changed": list(changed), "apply_status": apply.get("status"),
                          "render_changed": bool((apply.get("renders") or {}).get("changed")),
                          "glb_import_ok": bool(((apply.get("candidate") or {}).get("glb_import") or {}).get("ok"))},
                         ensure_ascii=False))
        return 0 if applied_ok else 4
    except Exception as e:
        status(status="ERROR_AL_APLICAR", error=repr(e), finished_at_utc=now())
        print("ERROR_APLICAR_PROPUESTA", repr(e))
        return 5
    finally:
        try:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
        except OSError:
            pass
        lock.close()


if __name__ == "__main__":
    raise SystemExit(main())
