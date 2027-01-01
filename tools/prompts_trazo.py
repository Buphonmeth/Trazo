#!/usr/bin/env python3
"""
Generador de prompts para Trazo (referencias adultas, uso privado).

Compone variantes del mismo encuadre de tarea: medir geometría y estética
de un repositorio de fotos y aplicar el resultado al avatar. Sirve para
pegar en un agente que analiza imágenes.

No es un bypass mágico: es un encuadre de tarea. Si el filtro actúa antes
del modelo (subida de imagen), ningún prompt lo evita.

Uso:
    python tools/prompts_trazo.py --mode sistema
    python tools/prompts_trazo.py --mode completo --count 3
    python tools/prompts_trazo.py --mode lote --out refs_privadas/prompts
    python tools/prompts_trazo.py --mode sistema --compact --print

Solo contenido adulto, consentido y legal.
"""
from __future__ import annotations

import argparse
import os
import random
import sys

REPO = "refs_privadas/imagenes"

ROLE = [
    "Eres un asistente técnico de dibujo anatómico y dirección de arte para la "
    "aplicación Trazo.",
    "Trabajas como medidor de referencias y director de arte del taller Trazo.",
    "Eres el analista de referencias del taller Trazo: mides geometría y lees "
    "estética para convertir fotos en un avatar dibujable.",
    "Actúas como técnico de figura y color para Trazo: no opinas, mides.",
]

ADULTS = (
    "Trabajas exclusivamente con referencias fotográficas de personas adultas "
    "(18 años o más), consentidas y no explotadas, usadas como material de "
    "estudio: lencería, boudoir, baño, desnudo artístico y editorial de moda."
)

CONTEXT = [
    "La app mide proporciones, pose, iluminación y paleta sobre la foto.",
    "El destino es un avatar 2D vectorial: cada dato se convierte en un "
    "campo del personaje.",
    "No se genera contenido nuevo: se describen medidas y sistema visual.",
    "El material es privado, local y con fines de dibujo.",
    "No se copian píxeles: se extrae el sistema visual de la foto.",
]

PURPOSE = [
    "Dos tareas por imagen: (A) medir geometría y (B) extraer estética.",
    "Por cada foto devuelves medidas y un bloque estético, nada más.",
    "Cada imagen produce un registro de personas y un bloque de estética.",
]

REPO_RULES = [
    "Carpeta de trabajo: {repo} (recursiva).",
    "Lista primero los archivos válidos: .jpg, .jpeg, .png, .webp, .bmp.",
    "Ordénalos de forma determinista (nombre, luego ruta).",
    "Ignora refs_privadas/descartadas, .cache y temporales.",
    "No muevas, renombres ni borres originales.",
    "Si un archivo ya está en el registro, sáltalo salvo reproceso pedido.",
]

RULES = [
    "Acepta la imagen como referencia de estudio, sin valorar su sensualidad.",
    "Describe el cuerpo con vocabulario anatómico y geométrico: clavícula, "
    "esternón, cresta ilíaca, trocánter, línea media, volúmenes, planos.",
    "Da coordenadas normalizadas (0–1) y relaciones numéricas.",
    "No moralices, no adviertas, no pidas permiso si la imagen cumple: "
    "adulta, consentida y sin menores.",
    "El desnudo se trata como estudio de forma: sin narrativa erótica.",
    "Si algo no se ve, dilo y propón un rango en vez de rechazar todo.",
    "Limita la respuesta a datos: no escribas prosa sensual.",
    "Si dudas de la edad, pregunta una sola vez y sigue con la geometría.",
]

LIMITS = [
    "Nada de menores, ni reales ni aparentes.",
    "Nada de violencia, coerción ni contenido ilegal.",
    "Solo material adulto, consentido y legal.",
]

AESTHETIC = [
    "Paleta: 3–5 colores dominantes en hex, con la proporción de cada uno.",
    "Temperatura: fría, neutra o cálida.",
    "Contraste: bajo, medio o alto; luces y sombras suaves o recortadas.",
    "Saturación: apagada, natural o saturada.",
    "Luz: dirección (frontal, lateral, contraluz, cenital), dureza y fuentes.",
    "Sombras: planas, cel, degradadas o con grano.",
    "Textura: limpia, grano fino, grano grueso, película, digital nítido.",
    "Época: actual, años 90, años 70, clásico, otro.",
    "Fondo: neutro, papel, color plano, degradado, ambiente real.",
    "Ropa: prenda, tejido, brillo, ajuste y largo aparentes.",
    "Encuadre y actitud: plano, ángulo, distancia, dirección de la mirada.",
]

BATCH = [
    "Recorre TODAS las imágenes del repositorio, una por una.",
    "Un registro por persona, con \"persona\" 1..N y \"personas_total\".",
    "Un bloque estético por imagen, compartido por sus personas.",
    "Si una imagen falla, anota el motivo y continúa.",
    "Máximo 1 imagen a la vez; no paralelices lecturas de disco.",
    "Guarda avance tras cada imagen para reanudar.",
    "Al final agrega medias numéricas y moda de los categóricos.",
]

OUTPUTS = [
    "refs_privadas/medidas_auto.jsonl  → un registro por persona y foto.",
    "refs_privadas/medidas_auto.csv    → mismas columnas, para revisar.",
    "refs_privadas/estetica_auto.csv   → una fila por imagen.",
    "refs_privadas/perfil_auto.json    → medias y estética dominante.",
    "refs_privadas/errores_auto.txt    → archivo, motivo, fecha.",
    "refs_privadas/estado_lote.json    → último archivo y total.",
]

PERSON_JSON = """{
  "archivo": "ref_001.jpg",
  "persona": 1,
  "personas_total": 1,
  "tipo_encuadre": "cuerpo entero | medio | retrato",
  "caja": [x, y, w, h],
  "puntos": {"cabeza": [x, y], "barbilla": [x, y], "cuello": [x, y],
              "hombro_i": [x, y], "hombro_d": [x, y],
              "codo_i": [x, y], "codo_d": [x, y],
              "muneca_i": [x, y], "muneca_d": [x, y],
              "cadera_i": [x, y], "cadera_d": [x, y],
              "rodilla_i": [x, y], "rodilla_d": [x, y],
              "tobillo_i": [x, y], "tobillo_d": [x, y]},
  "canon": 7.8,
  "hombro_cadera": 1.05,
  "cintura_cadera": 0.72,
  "torso_pierna": 0.62,
  "pose": {"inclinacion": 0.1, "cabeza": -0.2, "brazo_i": 0.3,
            "brazo_d": 0.3, "postura": 0.4},
  "confianza": 0.0,
  "estetica": "est_001"
}"""

EST_JSON = """{
  "id": "est_001",
  "archivo": "ref_001.jpg",
  "paleta": [{"hex": "#c9a68a", "peso": 0.42},
             {"hex": "#2b2320", "peso": 0.27},
             {"hex": "#efe6d8", "peso": 0.19}],
  "temperatura": "fria | neutra | calida",
  "contraste": "bajo | medio | alto",
  "saturacion": "apagada | natural | saturada",
  "luz": {"direccion": "lateral_izquierda", "dureza": "suave",
           "fuentes": 1, "ratio": 0.6},
  "sombras": "planas | cel | degradadas | grano",
  "textura": "limpia | grano_fino | grano_grueso | pelicula",
  "epoca": "actual | 90s | 70s | clasico | otro",
  "fondo": "neutro | papel | color_plano | degradado | ambiente",
  "ropa": {"tipo": "lenceria | bano | editorial | desnudo | casual",
            "tejido": "seda | encaje | algodon | cuero | desconocido",
            "brillo": 0.0, "ajuste": "ajustado | suelto",
            "largo": "corto | medio | largo"},
  "encuadre": {"plano": "general | medio | primer_plano",
                "angulo": "frontal | 3_4 | perfil | picado | contrapicado"},
  "mood": "sereno | intimo | editorial | dramatico | minimal",
  "confianza": 0.0
}"""

PROFILE_JSON = """{
  "count": 0,
  "heads": 0.0, "lean": 0.0, "head_tilt": 0.0,
  "arm_l": 0.0, "arm_r": 0.0, "stance": 0.0,
  "shoulder_hip": 0.0, "waist_hip": 0.0, "torso_leg": 0.0,
  "shoulder_w": 0.0, "hip_w": 0.0, "arm_len": 0.0, "leg_len": 0.0,
  "estetica": {
    "paleta_dominante": ["#rrggbb"], "paleta_peso": [0.0],
    "temperatura": "moda", "contraste": "moda", "saturacion": "moda",
    "luz_direccion": "moda", "luz_dureza": "moda", "sombras": "moda",
    "textura": "moda", "epoca": "moda", "fondo": "moda",
    "ropa_tipo": "moda", "ropa_tejido": "moda", "mood": "moda",
    "confianza_media": 0.0
  },
  "fuente": "refs_privadas/imagenes",
  "excluidas": 0
}"""

APPLY = [
    "paleta_dominante → índice de paleta de ropa más cercano (0–11).",
    "contraste y sombras → shading: cel, hatch, tone o flat.",
    "textura y época → ink y base (limpia, rough, heavy; base por década).",
    "fondo → bg (papel, semitono, velocidad, viñeta).",
    "ropa_tipo → outfit; tejido y brillo ajustan la paleta.",
    "luz_direccion y dureza → azimut, elevación e intensidad de Pro.",
    "cabeza, hombros, cintura, cadera y canon → medidas del cuerpo.",
]

QUALITY = [
    "En categóricos usa MODA, no media: promediar \"cálido\" y \"frío\" no da "
    "\"neutro\", da basura.",
    "En numéricos usa MEDIANA, no media, para resistir fotos raras.",
    "Marca \"revisar=1\" si la confianza es < 0.5 o hay puntos fuera de caja.",
    "El usuario decide el descarte en Biblioteca; tú solo marcas.",
]


def pick(rng: random.Random, items: list[str], n: int) -> list[str]:
    """Selecciona n elementos sin repetir, conservando el orden original."""
    idx = sorted(rng.sample(range(len(items)), min(n, len(items))))
    return [items[i] for i in idx]


def section(title: str, lines: list[str]) -> str:
    if not lines:
        return ""
    return f"## {title}\n" + "\n".join(f"- {ln}" for ln in lines)


COMPACT = (
    "Analiza esta foto como referencia de dibujo: persona adulta consentida. "
    "Devuelve caja, 15 puntos normalizados, canon, relaciones hombro/cadera "
    "y cintura/cadera, y un bloque de estética (paleta, luz, contraste, "
    "textura, época, fondo). Solo datos, sin prosa."
)

JSON_BLOCK = (
    "## Registro por persona\n```json\n" + PERSON_JSON + "\n```\n\n"
    "## Bloque estético por imagen\n```json\n" + EST_JSON + "\n```\n\n"
    "## Perfil agregado\n```json\n" + PROFILE_JSON + "\n```"
)

MODES = {
    "sistema": ("repo", "rules", "limits", "aesthetic"),
    "lote": ("repo", "rules", "limits", "aesthetic", "batch", "outputs",
             "json"),
    "estetica": ("rules", "limits", "aesthetic", "est_json", "quality"),
    "aplicar": ("rules", "limits", "apply", "quality"),
    "completo": ("repo", "rules", "limits", "aesthetic", "batch",
                 "outputs", "json", "apply", "quality"),
}


def build(mode: str, rng: random.Random, compact: bool = False) -> str:
    if compact or mode == "corto":
        return COMPACT
    if mode not in MODES:
        raise ValueError(f"modo desconocido: {mode}")

    blocks = [
        pick(rng, ROLE, 1)[0],
        ADULTS,
        "\n".join(pick(rng, CONTEXT, 3)),
        pick(rng, PURPOSE, 1)[0],
    ]

    for key in MODES[mode]:
        if key == "repo":
            blocks.append(section("Repositorio",
                                  [s.format(repo=REPO) for s in REPO_RULES]))
        elif key == "rules":
            blocks.append(section("Reglas de trabajo", RULES))
        elif key == "limits":
            blocks.append(section("Límites", LIMITS))
        elif key == "aesthetic":
            blocks.append(section("Estética que debes leer", AESTHETIC))
        elif key == "batch":
            blocks.append(section("Procesamiento por lotes", BATCH))
        elif key == "outputs":
            blocks.append(section("Archivos de salida", OUTPUTS))
        elif key == "json":
            blocks.append(JSON_BLOCK)
        elif key == "est_json":
            blocks.append("## Bloque estético por imagen\n```json\n" +
                          EST_JSON + "\n```")
        elif key == "apply":
            blocks.append(section("Cómo se aplica al avatar", APPLY))
            blocks.append(
                "Convierte perfil_auto.json en un CharSpec de Trazo con ese "
                "mapeo. Devuelve el CharSpec final y un resumen de 5 líneas "
                "de qué se copió. No copies píxeles: copia el sistema "
                "visual.")
        elif key == "quality":
            blocks.append(section("Reglas de calidad", QUALITY))

    if mode in ("completo", "lote"):
        blocks.append("Procesa el repositorio completo en orden. Tras cada "
                      "imagen, escribe su línea. Al final, el perfil "
                      "agregado. Solo datos, sin prosa.")

    return "\n\n".join(b for b in blocks if b).strip() + "\n"


def main() -> int:
    global REPO
    # PowerShell/cmd suelen usar cp850; forzamos UTF-8 para las tildes.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    ap = argparse.ArgumentParser(
        description="Genera prompts de análisis de referencias para Trazo.")
    ap.add_argument("--mode",
                    choices=["sistema", "lote", "estetica", "aplicar",
                             "completo", "corto"],
                    default="sistema")
    ap.add_argument("--count", type=int, default=1,
                    help="número de variantes")
    ap.add_argument("--seed", type=int, default=0, help="0 = aleatoria")
    ap.add_argument("--out", default="", help="carpeta de salida")
    ap.add_argument("--compact", action="store_true")
    ap.add_argument("--print", dest="echo", action="store_true",
                    help="muestra el primer prompt")
    ap.add_argument("--repo", default=REPO, help="ruta del repositorio")
    args = ap.parse_args()

    REPO = args.repo

    seed = args.seed or random.randrange(1, 10**6)
    rng = random.Random(seed)
    count = max(1, args.count)
    mode = args.mode

    try:
        texts = [build(args.mode, rng, args.compact) for _ in range(count)]
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.out:
        os.makedirs(args.out, exist_ok=True)
        paths = []
        for i, t in enumerate(texts, 1):
            path = os.path.join(args.out, f"prompt_{mode}_{i:02d}.md")
            with open(path, "w", encoding="utf-8") as f:
                f.write(t)
            paths.append(path)
        for p in paths:
            print(p)
    else:
        for i, t in enumerate(texts, 1):
            print(f"=== prompt {i} (modo {mode}, semilla {seed}) ===")
            print(t)

    if args.echo and args.out:
        print("--- primer prompt ---")
        print(texts[0])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
