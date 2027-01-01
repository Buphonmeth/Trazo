#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Guarda en el estado T3 una propuesta aplicada por el motor C de la foto o
por la vista previa de sliders.

Lee `MEDICION_FOTO_T3_PROPUESTA.json` (morfos absolutos ya aplicados en memoria),
actualiza solo esas claves del estado editable, respalda el estado anterior y
lanza el aplicador/render existente sobre una copia candidata. No toca el T3
base ni valida R1-R6/R7. Con `--no-apply` solo escribe el estado indicado; se
usa para verificar el puente en staging sin tocar el estado canónico.

El origen se distingue por `source.type`: `medicion_foto_c` conserva el flujo de
medición y `vista_previa_sliders` se registra como vista previa de sliders, sin
presentarla como medición de foto. En ambos casos el estado solo cambia cuando
se ejecuta este puente con respaldo.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2"
ED = V / "editor_tamano"
PROPOSAL = ED / "MEDICION_FOTO_T3_PROPUESTA.json"
STATE = ED / "EDITOR_TAMANO_STATE.json"
RESULT = ED / "APLICACION_MEDICION_C_RESULTADO.json"
APPLY = V / "editor_aplicar_R1/EDITOR_APPLY_STATE.json"
HISTORY = ED / "historial"
LOG = ROOT / "build/aplicar_medicion_c.log"
LOCK = ROOT / "build/aplicar_medicion_c.lock"
APPLY_LOCK = ROOT / "build/trazo_aplicar.lock"


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rel(path: Path) -> str:
    try:
        return str(Path(path).resolve().relative_to(ROOT)).replace("\\", "/")
    except Exception:
        return str(path)


def atomic_json(path: Path, obj) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp.{os.getpid()}")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def load_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def resolve(path: str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def acquire_lock():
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
        return None
    return lock


def wait_apply_lock(timeout_s: float = 600.0) -> bool:
    deadline = time.time() + timeout_s
    while APPLY_LOCK.exists() and time.time() < deadline:
        time.sleep(1.0)
    return not APPLY_LOCK.exists()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--proposal", default=str(PROPOSAL))
    ap.add_argument("--state-in", default=str(STATE))
    ap.add_argument("--state-out", default="")
    ap.add_argument("--result", default=str(RESULT))
    ap.add_argument("--backup-dir", default=str(HISTORY))
    ap.add_argument("--no-apply", action="store_true")
    args = ap.parse_args()

    proposal_path = resolve(args.proposal)
    state_in = resolve(args.state_in)
    state_out = resolve(args.state_out) if args.state_out else state_in
    result_path = resolve(args.result)
    backup_dir = resolve(args.backup_dir)
    started = now()
    lock = acquire_lock()
    if lock is None:
        print("MEDICION_C_YA_EN_CURSO")
        return 0

    result = {
        "schema": "trazo.resultado.aplicar_medicion_c/1",
        "started_at_utc": started,
        "status": "INICIANDO",
        "proposal": rel(proposal_path),
        "state_in": rel(state_in),
        "state_out": rel(state_out),
        "no_apply": bool(args.no_apply),
    }
    try:
        if not proposal_path.exists():
            print("FALTA_PROPUESTA", proposal_path)
            return 2
        if not state_in.exists():
            print("FALTA_ESTADO", state_in)
            return 2
        prop = load_json(proposal_path)
        if prop.get("schema") != "trazo.photo_t3_measurement/1":
            print("PROPUESTA_SCHEMA_INVALIDO", prop.get("schema"))
            return 3
        raw_morphs = prop.get("morphs")
        if not isinstance(raw_morphs, dict) or not raw_morphs:
            print("PROPUESTA_SIN_MORFOS")
            return 3
        clean = {}
        for key, value in raw_morphs.items():
            if not isinstance(key, str) or not key or key == "Basis":
                print("CLAVE_INVALIDA", key)
                return 3
            try:
                f = float(value)
            except (TypeError, ValueError):
                print("VALOR_NO_NUMERICO", key, value)
                return 3
            if not math.isfinite(f) or abs(f) > 3.0:
                print("VALOR_FUERA_DE_RANGO", key, value)
                return 3
            clean[key] = f
        old_state = load_json(state_in)
        old_morphs = old_state.get("morphs")
        if not isinstance(old_morphs, dict):
            old_morphs = {}
        source = prop.get("source")
        if not isinstance(source, dict):
            source = {}
        is_preview = source.get("type") == "vista_previa_sliders"
        changed_keys = sorted(
            k
            for k, v in clean.items()
            if k not in old_morphs or abs(float(old_morphs[k]) - v) > 1e-6
        )
        new_state = dict(old_state)
        merged = dict(old_morphs)
        merged.update(clean)
        new_state["schema"] = old_state.get("schema", "trazo.t3_rgb_v2.editor_tamano/1")
        new_state["mode"] = "personalizado_vista_previa" if is_preview else "personalizado_medido_foto"
        new_state["applied_to_mesh"] = False
        new_state["saved_at_utc"] = now()
        new_state["morphs"] = merged
        if is_preview:
            new_state["note"] = (
                "Valores T3 actualizados desde la vista previa de sliders; no es una "
                "medición de foto ni validación anatómica. Las claves no propuestas y el "
                "resto del estado se conservan. Aplicar sobre una copia candidata; no es T3 aprobado."
            )
            new_state["vista_previa_morfos"] = {
                "schema": prop.get("schema"),
                "proposal": rel(proposal_path),
                "proposal_sha256": sha(proposal_path),
                "photo": prop.get("photo", ""),
                "model": prop.get("model", ""),
                "source": source,
                "morphs_incluidos": sorted(clean),
                "morphs_cambiados": changed_keys,
                "aplicado_al_estado": now(),
                "puente": "tools/trazo_aplicar_medicion_c.py",
            }
        else:
            new_state["note"] = (
                "Valores T3 actualizados desde la medición de foto C; las claves no "
                "propuestas y el resto del estado se conservan. Aplicar sobre una "
                "copia candidata; no es T3 aprobado."
            )
            new_state["medicion_foto_c"] = {
                "schema": prop.get("schema"),
                "proposal": rel(proposal_path),
                "proposal_sha256": sha(proposal_path),
                "photo": prop.get("photo", ""),
                "model": prop.get("model", ""),
                "source": source,
                "morphs_incluidos": sorted(clean),
                "morphs_cambiados": changed_keys,
                "aplicado_al_estado": now(),
                "puente": "tools/trazo_aplicar_medicion_c.py",
            }
        if state_out == state_in:
            backup_dir.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            backup = backup_dir / f"EDITOR_TAMANO_STATE_ANTES_MEDICION_C_{stamp}.json"
            if backup.exists():
                backup = backup_dir / f"EDITOR_TAMANO_STATE_ANTES_MEDICION_C_{stamp}_{os.getpid()}.json"
            backup.write_bytes(state_in.read_bytes())
            result["backup"] = rel(backup)
        before_sha = sha(state_in)
        atomic_json(state_out, new_state)
        after_sha = sha(state_out)
        result.update(
            {
                "proposal_sha256": sha(proposal_path),
                "state_before_sha256": before_sha,
                "state_after_sha256": after_sha,
                "photo": prop.get("photo", ""),
                "origin": "vista_previa_sliders" if is_preview else "medicion_foto_c",
                "state_mode": new_state.get("mode", ""),
                "morphs_incluidos": sorted(clean),
                "morphs_incluidos_count": len(clean),
                "morphs_cambiados_vs_estado_anterior": changed_keys,
                "morphs_cambiados_count": len(changed_keys),
                "morphs_preserved_count": len(merged) - len(clean),
            }
        )
        if args.no_apply:
            result.update(
                {
                    "status": "MEDICION_C_ESTADO_ESCRITO_NO_APLICADO",
                    "apply_status": "NO_APLICADO",
                    "finished_at_utc": now(),
                }
            )
            atomic_json(result_path, result)
            print("MEDICION_C_ESTADO_ESCRITO", json.dumps(result, ensure_ascii=False))
            return 0
        if state_out.resolve() != STATE.resolve():
            print("APLICAR_SOLO_PERMITIDO_SOBRE_ESTADO_CANONICO", rel(state_out))
            return 4
        if not wait_apply_lock():
            print("APLICAR_YA_EN_CURSO", "otro guardado sigue activo")
            result.update({"status": "BLOQUEADO_APLICAR_EN_CURSO", "finished_at_utc": now()})
            atomic_json(result_path, result)
            return 5
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("w", encoding="utf-8") as f:
            r = subprocess.run(
                [sys.executable, str(ROOT / "tools/trazo_laboratorio_acciones.py"), "aplicar"],
                cwd=str(ROOT),
                stdout=f,
                stderr=subprocess.STDOUT,
            )
        apply_state = load_json(APPLY) if APPLY.exists() else {}
        applied_ok = (
            r.returncode == 0
            and (apply_state.get("state") or {}).get("sha256") == after_sha
            and not apply_state.get("reopen_error")
            and bool((((apply_state.get("candidate") or {}).get("glb_import") or {}).get("ok")))
        )
        result.update(
            {
                "status": "MEDICION_C_APLICADA_Y_RENDERIZADA" if applied_ok else "ERROR_AL_APLICAR",
                "apply_returncode": r.returncode,
                "apply_status": apply_state.get("status"),
                "glb_import_ok": bool((((apply_state.get("candidate") or {}).get("glb_import") or {}).get("ok"))),
                "render_changed": bool((apply_state.get("renders") or {}).get("changed")),
                "apply_manifest": rel(APPLY),
                "log": rel(LOG),
                "finished_at_utc": now(),
            }
        )
        atomic_json(result_path, result)
        print("MEDICION_C_OK" if applied_ok else "MEDICION_C_CON_ERROR", json.dumps(result, ensure_ascii=False))
        return 0 if applied_ok else 1
    except Exception as exc:
        result.update({"status": "ERROR", "error": repr(exc), "finished_at_utc": now()})
        try:
            atomic_json(result_path, result)
        except Exception:
            pass
        print("ERROR_MEDICION_C", repr(exc))
        return 1
    finally:
        try:
            import msvcrt

            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
        except OSError:
            pass
        lock.close()


if __name__ == "__main__":
    raise SystemExit(main())
