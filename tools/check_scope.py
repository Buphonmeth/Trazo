#!/usr/bin/env python3
"""Puerta de alcance Trazo: exige que cada pasada declare a qué capa sirve.

Dos capas legítimas e inseparables:
  BASE_ANATOMICA — construir la base femenina completa con relieve/hull/marcas.
  PRODUCTO       — capacidades editables/vestibles del generador.

Uso:
  python tools/check_scope.py docs/pasadas/AAAA-MM-DD_mi_pasada.md
  python tools/check_scope.py docs/pasadas/AAAA-MM-DD_mi_pasada.md --write-approved

Códigos: 0 = PASA; 2 = BLOQUEADO_POR_ALCANCE/incompleto; 3 = archivo ilegible.
Este verificador no sustituye la lectura humana: comprueba que la pasada declara
objetivo, fase, entrega, prueba y, si es base anatómica, su integración futura.
No prohíbe hull/relieve/marcas: exige que tengan destino de activo base.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FASES = {
    "0": "cerrar alcance, referencias y representación canónica",
    "1": "base anatómica femenina completa",
    "2": "base editable e integrada en el generador",
    "3": "apariencia y armario 3D",
    "4": "pose, export y comprobación externa",
    "5": "amplitud, rendimiento y opcionales de referencia/IA",
}


def field(text: str, label_prefix: str) -> str | None:
    """Devuelve el contenido de una línea '- **etiqueta...:** valor'."""
    pat = re.compile(rf"^\s*[-*]\s*\*\*{re.escape(label_prefix)}[^*]*\*\*\s*(.*)$", re.I | re.M)
    m = pat.search(text)
    return m.group(1).strip() if m else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("report", help="markdown de pasada")
    ap.add_argument("--write-approved", action="store_true",
                    help="añade la línea de verificación al final si PASA")
    args = ap.parse_args()
    path = Path(args.report)
    if not path.is_absolute():
        candidates = [Path.cwd() / path, ROOT / path, ROOT.parent / path]
        path = next((c for c in candidates if c.exists()), path)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as e:
        print(f"SCOPE_GUARD: no se puede leer {path}: {e}")
        return 3

    errors: list[str] = []
    if "COMPROBACIÓN DE ALCANCE" not in text:
        errors.append("falta la sección 'COMPROBACIÓN DE ALCANCE' de la plantilla")
    gate = (field(text, "Resultado de la puerta") or "").upper().replace("`", "")
    if "PASA" not in gate or "BLOQUEADO" in gate:
        errors.append("la puerta no dice PASA (revisar el alcance antes de editar)")

    target = (field(text, "Tipo de objetivo") or "").upper()
    layer = "BASE_ANATOMICA" if "BASE_ANATOMICA" in target else (
        "PRODUCTO" if "PRODUCTO" in target else None)
    if layer is None:
        errors.append("falta 'Tipo de objetivo': debe ser BASE_ANATOMICA o PRODUCTO")
    tool = field(text, "Herramienta objetivo") or ""
    if not re.search(r"\bT(10|[1-9])\b", tool):
        errors.append("falta 'Herramienta objetivo': Tn de docs/ORDEN_HERRAMIENTAS.md")

    phase_raw = field(text, "Fase del PLAN_PRODUCTO") or ""
    m = re.search(r"[`\s]*([0-5])\b", phase_raw)
    if not m:
        errors.append("falta una fase 0–5 del PLAN_PRODUCTO")

    story = (field(text, "Historia de usuario") or field(text, "Objetivo anatómico") or "")
    delivery = field(text, "Entrega verificable") or ""
    acceptance = field(text, "Prueba de aceptación") or ""
    for label, value in (("Historia de usuario / objetivo anatómico", story),
                         ("Entrega verificable", delivery),
                         ("Prueba de aceptación", acceptance)):
        if not value or value.strip(" .…") == "" or value.strip() == "…":
            errors.append(f"falta contenido en '{label}'")
    # Aceptar cualquier redacción que hable de «historia ... objetivo anatómico»
    if not story:
        alt = field(text, "Historia de usuario / objetivo")
        if alt and alt.strip(" .…"):
            story = alt

    if layer == "PRODUCTO":
        native = field(text, "Prueba en la app nativa") or ""
        if not native or native.strip(" .…") == "" or native.strip() == "…":
            errors.append("PRODUCTO exige 'Prueba en la app nativa': pantalla/menú, acción, cambio y evidencia; CLI/Blender no cuenta")
    if layer == "PRODUCTO":
        measures = field(text, "Medidas de la base") or ""
        if not measures or measures.strip(" .…") == "" or measures.strip() == "…":
            errors.append("PRODUCTO exige 'Medidas de la base': perfil R1–R6 validado sobre la geometría final, R7 y gate measurement_fit; una base técnica no validada bloquea la UI")
    if layer == "BASE_ANATOMICA":
        integration = field(text, "Integración en el generador") or ""
        if not integration or integration.strip(" .…") == "" or integration.strip() == "…":
            errors.append("BASE_ANATOMICA exige 'Integración en el generador': qué activo deja y cómo se usará")
        marks = field(text, "Marcas 2D") or ""
        if not marks or marks.strip(" .…") == "" or marks.strip() == "…":
            errors.append("BASE_ANATOMICA exige 'Marcas 2D — prioridad y estado': inventario, aplicadas y pendientes (los detalles son prioridad)")
        precision = field(text, "Método de medición de precisión") or ""
        if not precision or precision.strip(" .…") == "" or precision.strip() == "…":
            errors.append("BASE_ANATOMICA exige 'Método de medición de precisión': capas, máscara/fuente, landmarks/calidad, regiones/profundidad y R7 UV (protocolo §17)")

    if not story or not delivery or not acceptance:
        # no duplicar más errores; ya se añadieron arriba
        pass

    if errors:
        print("BLOQUEADO_POR_ALCANCE / informe incompleto:")
        for e in errors:
            print(" -", e)
        print("No editar mallas, app ni assets hasta corregir la pasada.")
        return 2

    if args.write_approved:
        stamp = "\n\n---\n**SCOPE_GUARD:** PASA · verificado automáticamente por `tools/check_scope.py`.\n"
        if "**SCOPE_GUARD:**" not in text:
            path.write_text(text.rstrip() + stamp, encoding="utf-8")
    print(f"SCOPE_GUARD: PASA · {layer} · fase {m.group(1)} · {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
