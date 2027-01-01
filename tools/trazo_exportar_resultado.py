#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exporta el resultado editable actual (GLB + PNG) a una carpeta estable.

No mide ni modifica el modelo. Sólo empaqueta el candidato ya renderizado por
la app si el manifiesto de aplicación corresponde al estado guardado.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2"
STATE = V / "editor_tamano/EDITOR_TAMANO_STATE.json"
APPLY = V / "editor_aplicar_R1/EDITOR_APPLY_STATE.json"
CAND_GLB = ROOT / "assets/models/candidates/t3_editor_state/trazo_t3_editor_custom_candidate.glb"
RENDER = ROOT / "docs/media/3d/candidates/t3_editor_state/after_custom_front.png"
OUT = ROOT / "exports/resultado_t3"


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    for p in (STATE, APPLY, CAND_GLB, RENDER):
        if not p.exists():
            print("EXPORTACION_SIN_RESULTADO", p)
            return 2
    state = json.loads(STATE.read_text(encoding="utf-8"))
    manifest = json.loads(APPLY.read_text(encoding="utf-8"))
    if manifest.get("state", {}).get("sha256") != sha(STATE):
        print("EXPORTACION_RECHAZADA_ESTADO_SIN_RENDER", "el render actual no corresponde al estado guardado; pulsa Guardar y actualizar")
        return 3
    if manifest.get("reopen_error"):
        print("EXPORTACION_RECHAZADA_REAPERTURA", manifest.get("reopen_error"))
        return 3
    with Image.open(RENDER) as im:
        im.verify()
        image_info = {"width": im.width, "height": im.height}
    glb_size = CAND_GLB.stat().st_size
    if glb_size < 1000:
        print("EXPORTACION_RECHAZADA_GLB_VACIO")
        return 3
    OUT.mkdir(parents=True, exist_ok=True)
    glb_out = OUT / "trazo_resultado_t3.glb"
    png_out = OUT / "trazo_resultado_t3.png"
    shutil.copyfile(CAND_GLB, glb_out)
    shutil.copyfile(RENDER, png_out)
    changed = (manifest.get("applied") or {}).get("changed_morphs") or {}
    record = {
        "schema": "trazo.resultado.export_t3/1",
        "exported_at_utc": now(),
        "status": "RESULTADO_EXPORTADO_PARA_REVISION_NO_APROBADO",
        "files": {
            "glb": {"path": str(glb_out.relative_to(ROOT)).replace("\\", "/"), "bytes": glb_out.stat().st_size, "sha256": sha(glb_out)},
            "png": {"path": str(png_out.relative_to(ROOT)).replace("\\", "/"), "bytes": png_out.stat().st_size, "sha256": sha(png_out), **image_info},
        },
        "state": {"mode": state.get("mode"), "saved_at_utc": state.get("saved_at_utc"), "morphs": state.get("morphs"),
                  "sha256": sha(STATE)},
        "render": {"source": str(RENDER.relative_to(ROOT)).replace("\\", "/"), "render_matches_state": True,
                   "apply_status": manifest.get("status"), "apply_label": manifest.get("label"),
                   "changed_morphs": changed, "apply_generated_at_utc": manifest.get("generated_at_utc")},
        "limits": ["Cuerpo base T3 de desarrollo, sin ropa ni acabado final. No aprobado.",
                   "T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233.",
                   "Export para revisión del usuario; no valida precisión anatómica."],
    }
    mp = OUT / "EXPORT_RESULTADO_T3.json"
    mp.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    print("RESULTADO_EXPORTADO_OK", str(OUT), str(glb_out.name), str(png_out.name), "cambios", changed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
