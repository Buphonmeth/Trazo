"""Generador del corpus fresco E01 (T2 v2 E).

Reutiliza exactamente el render/proyección de blender_proportion_benchmark.py
(mismo T3, misma arcilla, cámara, muestras y semillas); sólo sustituye la lista
global STATES por12 estados nuevos preregistrados. No modifica el banco v01.

Uso:
  blender -b assets/models/base_t3/trazo_base_t3_v01_rigged.blend \
    -P tools/blender_proportion_fresh_e01.py -- \
    --out-dir docs/references/motor_proporciones/benchmark_fresco_E01 --samples 12
"""
from __future__ import annotations

import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
import blender_proportion_benchmark as base

# Valores absolutos de las claves declaradas; el resto queda en la base original.
FRESH_STATES = [
    {"id": "F01_cintura_estrecha", "label": "Cintura estrecha", "overrides": {"measure-waist-circ-incr": 0.20, "measure-waist-circ-decr": 0.85}},
    {"id": "F02_cadera_intermedia", "label": "Cadera intermedia", "overrides": {"measure-hips-circ-incr": 0.40, "hip-scale-horiz-incr": 0.70, "hip-scale-depth-incr": 0.15, "buttocks-volume-incr": 0.30}},
    {"id": "F03_piernas_esbeltas", "label": "Piernas esbeltas", "overrides": {"measure-thigh-circ-incr": 0.15, "measure-thigh-circ-decr": 0.85, "measure-calf-circ-incr": 0.10, "measure-calf-circ-decr": 0.80}},
    {"id": "F04_torso_superior_medio", "label": "Torso superior medio", "overrides": {"measure-bust-circ-incr": 0.65, "measure-shoulder-dist-decr": 0.20}},
    {"id": "F05_global_ancho", "label": "Global ancho", "overrides": {"measure-waist-circ-incr": 0.45, "measure-waist-circ-decr": 0.0, "measure-hips-circ-incr": 0.55, "hip-scale-horiz-incr": 0.35, "hip-scale-depth-incr": 0.65, "buttocks-volume-incr": 0.55, "measure-thigh-circ-incr": 0.60, "measure-calf-circ-incr": 0.40, "measure-bust-circ-incr": 0.85, "measure-shoulder-dist-decr": 0.10}},
    {"id": "F06_global_estrecho", "label": "Global estrecho", "overrides": {"measure-waist-circ-incr": 0.05, "measure-waist-circ-decr": 0.55, "measure-hips-circ-incr": 0.15, "hip-scale-horiz-incr": 0.05, "hip-scale-depth-incr": 0.05, "buttocks-volume-incr": 0.15, "measure-thigh-circ-incr": 0.05, "measure-thigh-circ-decr": 0.45, "measure-calf-circ-incr": 0.05, "measure-calf-circ-decr": 0.40, "measure-bust-circ-incr": 0.55, "measure-shoulder-dist-decr": 0.65}},
    {"id": "F07_cadera_ancha_cintura_media", "label": "Cadera ancha, cintura media", "overrides": {"measure-waist-circ-incr": 0.35, "measure-waist-circ-decr": 0.0, "measure-hips-circ-incr": 0.60, "hip-scale-horiz-incr": 0.80, "hip-scale-depth-incr": 0.25, "buttocks-volume-incr": 0.40, "measure-thigh-circ-incr": 0.25, "measure-calf-circ-incr": 0.20, "measure-bust-circ-incr": 0.90, "measure-shoulder-dist-decr": 0.30}},
    {"id": "F08_hombros_anchos_busto_medio", "label": "Hombros anchos, busto medio", "overrides": {"measure-bust-circ-incr": 0.82, "measure-shoulder-dist-decr": 0.05}},
    {"id": "F09_piernas_mixtas", "label": "Piernas mixtas", "overrides": {"measure-thigh-circ-incr": 0.88, "measure-thigh-circ-decr": 0.0, "measure-calf-circ-incr": 0.15, "measure-calf-circ-decr": 0.55}},
    {"id": "F10_cadera_redonda_gluteos", "label": "Cadera redonda/gluteos", "overrides": {"measure-hips-circ-incr": 0.68, "hip-scale-horiz-incr": 0.20, "hip-scale-depth-incr": 0.82, "buttocks-volume-incr": 0.90, "measure-thigh-circ-incr": 0.45}},
    {"id": "F11_combinado_alternativo", "label": "Combinado alternativo", "overrides": {"measure-waist-circ-incr": 0.0, "measure-waist-circ-decr": 0.35, "measure-hips-circ-incr": 0.85, "hip-scale-horiz-incr": 0.12, "hip-scale-depth-incr": 0.55, "buttocks-volume-incr": 0.35, "measure-thigh-circ-incr": 0.80, "measure-thigh-circ-decr": 0.05, "measure-calf-circ-incr": 0.65, "measure-calf-circ-decr": 0.05, "measure-bust-circ-incr": 0.60, "measure-shoulder-dist-decr": 0.30}},
    {"id": "F12_desafio_controlado_extremos", "label": "Desafio controlado de extremos", "overrides": {"measure-waist-circ-incr": 1.0, "measure-waist-circ-decr": 0.0, "measure-hips-circ-incr": 1.0, "hip-scale-horiz-incr": 1.0, "hip-scale-depth-incr": 1.0, "buttocks-volume-incr": 0.25, "measure-thigh-circ-incr": 1.0, "measure-thigh-circ-decr": 0.0, "measure-calf-circ-incr": 0.95, "measure-calf-circ-decr": 0.0, "measure-bust-circ-incr": 0.90, "measure-shoulder-dist-decr": 0.15}},
]

if __name__ == "__main__":
    base.STATES = FRESH_STATES
    base.main()
