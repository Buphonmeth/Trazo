#!/usr/bin/env python3
"""Exporta la muestra ligera de jiggle sólo si está sincronizada con el modelo actual.

No sustituye la exportación estática. Copia el GLB animado y los GIF a
exports/jiggle_ligero con manifiesto de hashes. Es cinemática secundaria
horneada de demostración, no Soft Body físico ni validación anatómica.
"""
from __future__ import annotations
import hashlib, json, shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2"
APPLY = V / "editor_aplicar_R1/EDITOR_APPLY_STATE.json"
STATE = V / "editor_tamano/EDITOR_TAMANO_STATE.json"
JIG = ROOT / "assets/models/candidates/t3_jiggle_v1"
MANIFEST = JIG / "TRAZO_JIGGLE_MANIFEST.json"
JIG_BLEND = JIG / "trazo_t3_jiggle_candidate.blend"
JIG_GLB = JIG / "trazo_t3_jiggle_candidate.glb"
FRONT = ROOT / "docs/media/ui/20261225_jiggle_ligero_frente.gif"
BACK = ROOT / "docs/media/ui/20261225_jiggle_ligero_espalda.gif"
SHEET = ROOT / "docs/media/ui/20261225_jiggle_ligero_muestras.png"
OUT = ROOT / "exports/jiggle_ligero"
OUT_MANIFEST = OUT / "EXPORT_JIGGLE_LIGERO.json"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load(p):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception:
        return None


def main():
    apply = load(APPLY) or {}
    jig = load(MANIFEST) or {}
    static_manifest_sha = ((apply.get("candidate") or {}).get("blend") or {}).get("sha256")
    state_manifest_sha = (apply.get("state") or {}).get("sha256")
    jig_in = jig.get("static_input") or {}
    if not jig or not JIG_BLEND.exists() or not JIG_GLB.exists():
        print("JIGGLE_EXPORT_RECHAZADO: jiggle ausente; aplica o guarda primero.")
        return 2
    if not static_manifest_sha or sha(STATE) != state_manifest_sha:
        print("JIGGLE_EXPORT_RECHAZADO: el estado guardado no coincide con la aplicación vigente.")
        return 2
    if jig_in.get("sha256_before") != static_manifest_sha:
        print("JIGGLE_EXPORT_RECHAZADO: jiggle desincronizado del candidato estático; vuelve a aplicar.")
        return 3
    if jig_in.get("state_sha256") != state_manifest_sha:
        print("JIGGLE_EXPORT_RECHAZADO: jiggle generado con otro estado; vuelve a aplicar.")
        return 3
    if sha(JIG_BLEND) != ((jig.get("candidate") or {}).get("blend") or {}).get("sha256"):
        print("JIGGLE_EXPORT_RECHAZADO: el .blend jiggle no coincide con su manifiesto.")
        return 4
    if sha(JIG_GLB) != ((jig.get("candidate") or {}).get("glb") or {}).get("sha256"):
        print("JIGGLE_EXPORT_RECHAZADO: el .glb jiggle no coincide con su manifiesto.")
        return 4
    for p in (FRONT, BACK):
        if not p.exists():
            print("JIGGLE_EXPORT_RECHAZADO: falta muestra", p.name)
            return 4
    OUT.mkdir(parents=True, exist_ok=True)
    out_glb = OUT / "trazo_jiggle_ligero_ANIMADO_NO_APROBADO.glb"
    out_front = OUT / "jiggle_ligero_frente.gif"
    out_back = OUT / "jiggle_ligero_espalda.gif"
    shutil.copyfile(JIG_GLB, out_glb)
    shutil.copyfile(FRONT, out_front)
    shutil.copyfile(BACK, out_back)
    files = {}
    for name, p, src in (("glb_animado", out_glb, JIG_GLB), ("gif_frente", out_front, FRONT), ("gif_espalda", out_back, BACK)):
        h = sha(p)
        if h != sha(src):
            print("JIGGLE_EXPORT_ERROR: copia no coincide", name)
            return 4
        files[name] = {"path": str(p.relative_to(ROOT)).replace("\\", "/"), "bytes": p.stat().st_size, "sha256": h}
    out = {
        "schema": "trazo.t3_rgb_v2.export_jiggle/1", "exported_at_utc": now(),
        "status": "JIGGLE_EXPORTADO_PARA_MUESTRA_EXPERIMENTAL_NO_APROBADO",
        "type": "CINEMATICA_SECUNDARIA_LIGERA_HORNEADA_NO_SOFT_BODY_FISICO",
        "files": files,
        "source": {"jiggle_manifest": str(MANIFEST.relative_to(ROOT)).replace("\\", "/"), "jiggle_manifest_sha256": sha(MANIFEST), "static_blend_sha256": jig_in.get("sha256_before"), "state_sha256": state_manifest_sha, "apply_generated_at_utc": apply.get("generated_at_utc"), "jiggle_generated_at_utc": jig.get("generated_at_utc"), "action": (jig.get("animation") or {}).get("name"), "frames": (jig.get("animation") or {}).get("frame_end"), "fps": (jig.get("animation") or {}).get("fps"), "bones": (jig.get("after") or {}).get("bones"), "shape_keys": (jig.get("after") or {}).get("shape_keys")},
        "limits": ["Muestra experimental de cinemática secundaria horneada; no soft body físico.", "No reemplaza el resultado estático ni lo aprueba anatómicamente.", "La acción horneada corresponde a la demostración de balanceo del rig; no es un solver en tiempo real para cualquier animación del usuario.", "T3 NO APROBADO; measurement_fit=false; R1–R6 no validados; R7 0/368233."],
    }
    OUT_MANIFEST.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("JIGGLE_EXPORTADO_OK", str(OUT), "glb_animado", files["glb_animado"]["sha256"][:16], "frames", out["source"]["frames"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
