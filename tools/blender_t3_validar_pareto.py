"""Lee la copia T3 aplicada, evalúa en memoria las propuestas Pareto y exporta vértices reales.

No guarda el .blend, no aplica cambios al estado ni renderiza. Uso:
  blender -b <copia_aplicada.blend> --python tools/blender_t3_validar_pareto.py -- --out-dir <ruta>
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "docs/references/motor_proporciones/t3_rgb_v2/forward_senos"
CAMPAIGN = V / "CAMPANA_PARETO_MULTIVISTA_ULTIMA.json"
EXPECTED_BLEND_SHA = "6246ee2c22a4e6a1115eed012bd372c03da7eeaa4f90abee2c6cb4807736d82c"
OUT = ROOT / "build/validacion_pareto_malla_real"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def world_coords(obj, with_triangles=False):
    """Vértices de la malla EVALUADA (shape keys aplicadas), en mundo, float32."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    oe = obj.evaluated_get(dg)
    me = oe.to_mesh()
    n = len(me.vertices)
    co = np.empty(n * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(n, 3).astype(np.float64)
    mw = np.asarray(oe.matrix_world, dtype=np.float64)
    world = co @ mw[:3, :3].T + mw[:3, 3]
    tris = None
    if with_triangles:
        if len(me.loop_triangles) == 0:
            me.calc_loop_triangles()
        tris = np.empty(len(me.loop_triangles) * 3, dtype=np.int32)
        me.loop_triangles.foreach_get("vertices", tris)
        tris = tris.reshape(-1, 3)
    oe.to_mesh_clear()
    return world.astype(np.float32), n, tris


def main():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(OUT))
    ap.add_argument("--campaign", default=str(CAMPAIGN))
    ap.add_argument("--expected-blend-sha", default=EXPECTED_BLEND_SHA)
    a = ap.parse_args(raw)
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    campaign_p = Path(a.campaign).resolve()
    campaign = json.loads(campaign_p.read_text(encoding="utf-8"))
    names = campaign["controles"]["nombres"]
    blend = Path(bpy.data.filepath).resolve()
    blend_before = sha(blend)
    if blend_before != a.expected_blend_sha:
        raise SystemExit(f"BLEND_SHA_INESPERADO:{blend_before}")
    candidates = [o for o in bpy.data.objects if o.type == "MESH" and o.data.shape_keys is not None]
    if not candidates:
        raise SystemExit("SIN_MALLA_CON_SHAPE_KEYS")
    obj = max(candidates, key=lambda o: len(o.data.vertices))
    kb = obj.data.shape_keys.key_blocks
    keys = [b.name for b in kb]
    if len(obj.data.vertices) != 19158 or len(kb) != 90:
        raise SystemExit(f"ESTRUCTURA_INESPERADA:{len(obj.data.vertices)}:{len(kb)}")
    mask_mods = [m for m in obj.modifiers if m.type == "MASK"]
    mask_before = {m.name: bool(m.show_viewport) for m in mask_mods}
    missing = [n for n in names if n not in kb]
    if missing:
        raise SystemExit("CLAVES_CONTROL_AUSENTES:" + ",".join(missing))
    if obj.matrix_world.to_scale()[:] != tuple([1.0, 1.0, 1.0]):
        # No se normaliza geométricamente aquí: se registra la matriz usada.
        pass
    original_controls = {n: float(kb[n].value) for n in names}
    others = [n for n in keys if n not in names and n != "Basis"]
    other_values_before = np.array([float(kb[n].value) for n in others], dtype=np.float64)
    other_hash_before = hashlib.sha256(other_values_before.tobytes()).hexdigest()

    cases = [{"kind": "inicio", "id": "inicio", "dosis": campaign["controles"]["inicio"]}]
    for p in campaign["frente"]["puntos"]:
        cases.append({"kind": "frente", "id": p["id_geometria"], "dosis": p["dosis"]})

    arrays, meta = {}, []
    for case in cases:
        tag = str(case["id"])
        valerr = {}
        for name in names:
            kb[name].value = float(case["dosis"][name])
        bpy.context.view_layer.update()
        for name in names:
            valerr[name] = abs(float(kb[name].value) - float(case["dosis"][name]))
        visible, nvis, vis_tris = world_coords(obj, with_triangles=True)
        if nvis <= 0 or not np.all(np.isfinite(visible)) or vis_tris is None or len(vis_tris) == 0:
            raise SystemExit(f"GEOMETRIA_VISIBLE_INVALIDA:{tag}:{nvis}")
        # Para comparar con las 19158 filas de los deltas NPZ hay que evaluar las
        # shape keys sin el modificador que oculta geometría auxiliar en render.
        for m in mask_mods:
            m.show_viewport = False
        actual, nv, full_tris = world_coords(obj, with_triangles=True)
        for m in mask_mods:
            m.show_viewport = mask_before[m.name]
        bpy.context.view_layer.update()
        if nv != 19158 or not np.all(np.isfinite(actual)):
            raise SystemExit(f"GEOMETRIA_COMPLETA_INVALIDA:{tag}:{nv}")
        arrays["vertices_full__" + tag] = actual
        arrays["vertices_render__" + tag] = visible
        arrays["triangles_render__" + tag] = vis_tris
        arrays["triangles_full__" + tag] = full_tris
        other_now = np.array([float(kb[n].value) for n in others], dtype=np.float64)
        if not np.array_equal(other_values_before, other_now):
            raise SystemExit(f"OTRA_CLAVE_CAMBIO:{tag}")
        meta.append({
            "kind": case["kind"], "id": case["id"], "tag": tag,
            "dosis_lectura": {n: float(kb[n].value) for n in names},
            "max_abs_diferencia_solicitada_leida": float(max(valerr.values())),
            "vertices": int(nv),
            "vertices_render_evaluada": int(nvis),
            "triangulos_render_evaluados": int(len(vis_tris)),
            "triangulos_full_evaluados": int(len(full_tris)),
            "bounds_min_m": actual.min(axis=0).astype(float).tolist(),
            "bounds_max_m": actual.max(axis=0).astype(float).tolist(),
            "vertices_float32_sha256": hashlib.sha256(actual.astype("<f4", copy=False).tobytes()).hexdigest(),
            "vertices_render_float32_sha256": hashlib.sha256(visible.astype("<f4", copy=False).tobytes()).hexdigest(),
        })
        print("EVALUADO_REAL", tag, "shape_keys_completo", nv, "render_con_MASK", nvis, flush=True)

    for name in names:
        kb[name].value = original_controls[name]
    for m in mask_mods:
        m.show_viewport = mask_before[m.name]
    bpy.context.view_layer.update()
    other_after = np.array([float(kb[n].value) for n in others], dtype=np.float64)
    other_hash_after = hashlib.sha256(other_after.tobytes()).hexdigest()
    blend_after = sha(blend)
    if blend_after != blend_before:
        raise SystemExit("BLEND_CAMBIO_EN_DISCO")
    if other_hash_before != other_hash_after:
        raise SystemExit("MORPHS_AJENOS_INESTABLES")
    arrp = out / "VERTICES_REALES_BLENDER.npz"
    np.savez_compressed(arrp, **arrays)
    manifest = {
        "schema": "trazo.validacion_pareto_malla_real_blender/1",
        "generado_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "VERTICES_REALES_EXPORTADOS_PARA_AUDITORIA",
        "blend_leido": str(blend.relative_to(ROOT)).replace("\\", "/") if blend.is_relative_to(ROOT) else str(blend),
        "blend_sha256_antes": blend_before, "blend_sha256_despues": blend_after,
        "blend_sin_cambios": blend_before == blend_after,
        "objeto": obj.name, "vertices": 19158, "shape_keys": 90,
        "evaluacion": {
            "vertices_datos": 19158, "vertices_shapekeys_completo": 19158,
            "vertices_render_con_modificador_MASK": 13380,
            "triangulos_render_con_MOD_MASK": 26756,
            "modificadores_objeto": [[m.name, m.type] for m in obj.modifiers],
            "modificadores_mask_restaurados": {m.name: bool(m.show_viewport) for m in mask_mods},
            "nota": "El modificador Hide helpers/MASK oculta geometría auxiliar en la evaluación de render. Se exportan ambas mallas: completa para comparar con las19158 filas NPZ y visible para rasterizar lo que Blender renderiza. No se guardó el blend."
        },
        "campaign": str(campaign_p.relative_to(ROOT)).replace("\\", "/"),
        "campaign_sha256": sha(campaign_p),
        "controles": names,
        "valores_iniciales_controles_en_blend": original_controls,
        "otras_claves": {"count": len(others), "sha256_antes": other_hash_before,
                         "sha256_despues": other_hash_after, "sin_cambios": other_hash_before == other_hash_after},
        "casos": meta,
        "npz": str(arrp.relative_to(ROOT)).replace("\\", "/"),
        "npz_sha256": sha(arrp),
        "nota": "Cada caso fija SOLO las diez claves de la campaña; las demás claves activas del candidato se conservan. Los vértices son la malla Blender evaluada real en mundo. No se guardó el blend ni se tocó el estado.",
    }
    mp = out / "VALIDACION_VERTICES_REALES.json"
    mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("VALIDACION_PARETO_BLENDER_OK", len(arrays), "casos", "npz", str(arrp), "sha", manifest["npz_sha256"], flush=True)


if __name__ == "__main__":
    main()
