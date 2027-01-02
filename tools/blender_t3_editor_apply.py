#!/usr/bin/env python3
"""Puente sliders→T3: aplica un estado editable a una copia del T3 rigado, renderiza antes/después
y exporta .blend/.glb. No modifica la fuente ni el estado JSON de entrada.

Uso:
  blender --background <T3 rigado.blend> --python tools/blender_t3_editor_apply.py -- \
    --state <estado.json> --out-blend <candidato.blend> --out-glb <candidato.glb> \
    --render-before <antes.png> --render-after <despues.png> --manifest <manifiesto.json>
"""
from __future__ import annotations
import argparse, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blender_t3_rig_facial_reparar import repair_facial_rig

ROOT = Path(__file__).resolve().parent.parent
OBJ = "Mujer_Base_MPFB"
ARM = "Mujer_Base_MPFB.rig"
EXPECTED = "d2d1d05d889a1971471f36ca960153667eac9ba433de0a52db720959e971f3e6"
EXPECTED_ALT = "d6521a1039fd22269bb83631009795bd63420e15afa95897f41cc1ce1e1c2198"
EXPECTED_CALIB = "b10558a64d7e15ae1c48f42be90b0734c84d9d9eded7b1238139038109ee44f5"
GUIDE = ROOT / "docs/references/morph_tests/T3_MORPH_TESTS.json"
# Margen exploratorio uniforme solicitado por el usuario. No es rango anatómico.
TRAZO_MORPH_MIN = -3.0
TRAZO_MORPH_MAX = 3.0
TRAZO_GLOBAL_SCALE_MIN = 0.5
TRAZO_GLOBAL_SCALE_MAX = 2.0
# El morph nativo de distancia entre senos sólo es válido en su dominio 0..1.
# No se extrapola como los demás controles.
BREAST_DISTANCE_KEY = "breast-dist-decr"
BREAST_DISTANCE_MIN = 0.0
BREAST_DISTANCE_MAX = 1.0
CUSTOM_SCALE = {
    "trazo_breast_scale_v1": {"region": "breast", "gain": 0.12, "shape_keys": ["breast-trans-down", "breast-point-decr", "breast-volume-vert-down", "breast-dist-decr"],
                              "center_abs_m": [0.08780, -0.11987, 1.20990], "radii_m": [0.120, 0.125, 0.220]},
    "trazo_glute_scale_v1": {"region": "glute", "gain": 0.15, "shape_keys": ["buttocks-volume-incr"],
                              "center_abs_m": [0.09300, 0.02200, 0.84000], "radii_m": [0.115, 0.115, 0.200]},
}
THIGH_LOCAL_KEY = "trazo_thigh_depth_sin_cadera_lateral_v1"
THIGH_LOCAL_SPEC = {"source_keys": ["l-upperleg-scale-depth-incr", "r-upperleg-scale-depth-incr"], "source_delta": 0.25, "protect_z_m": [0.735, 0.940], "protect_absx_m": [0.140, 0.235], "fade_m": 0.025}
THIGH_SHAPE_KEY = "trazo_muslo_forma_huso_v1"
MAMA_LOCAL_DIR = ROOT / "assets/models/candidates/t3_mama_local_v1"
MAMA_LOCAL_NAMES = ["trazo_mama_proyeccion_local_v1", "trazo_mama_apice_anterior_v1", "trazo_mama_retraer_polo_superior_v1", "trazo_mama_retraer_polo_inferior_v1"]
MAMA_PLENITUD_LATERAL_KEY = "trazo_mama_plenitud_lateral_v1"
MAMA_PLENITUD_LATERAL_DIR = ROOT / "assets/models/candidates/t3_mama_plenitud_lateral_v1"
MAMA_PLENITUD_LATERAL_DELTA = MAMA_PLENITUD_LATERAL_DIR / "trazo_mama_plenitud_lateral_v1_delta.npy"
THIGH_SHAPE_SPEC = {"direction_keys": ["l-upperleg-scale-horiz-incr", "r-upperleg-scale-horiz-incr"], "amplitude": 0.20, "z_m": [0.500, 0.735]}

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")

def _coords(block):
    return np.asarray([tuple(v.co) for v in block.data], dtype=np.float64)

def _smoothstep(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def add_independent_scale_keys(obj, kb, values):
    """Crea claves aditivas locales en la copia; no toca el archivo fuente.

    El campo de escala se calcula sobre la posición ya deformada por las claves
    nativas del estado. Cada clave es independiente (valor 0 = sin cambio) y
    se puede aplicar con valor negativo o positivo. La influencia es un kernel
    espacial suave alrededor de cada centro; la ventana posterior de glúteos
    evita tocar la pelvis anterior. No se pondera con la magnitud irregular de
    otras claves (la primera prueba produjo bandas).
    """
    basis = _coords(kb["Basis"])
    work = basis.copy()
    for block in kb:
        if block.name != "Basis":
            work += float(block.value) * (_coords(block) - basis)
    meta = {}
    bpy.context.view_layer.objects.active = obj
    for name, cfg in CUSTOM_SCALE.items():
        cx, cy, cz = cfg["center_abs_m"]
        radii = np.asarray(cfg["radii_m"], dtype=np.float64)
        weight = np.zeros(len(basis), dtype=np.float64)
        for side, sel, sign in (("xneg", work[:, 0] < 0, -1.0), ("xpos", work[:, 0] > 0, 1.0)):
            center = np.array([sign * cx, cy, cz], dtype=np.float64)
            rho = np.linalg.norm((work - center) / radii, axis=1)
            w = 1.0 - _smoothstep(0.45, 1.0, rho)
            if cfg["region"] == "glute":
                w *= _smoothstep(0.0, 0.035, work[:, 1])
                w *= 1.0 - _smoothstep(0.900, 0.945, work[:, 2])
            weight += w * sel
        delta = np.zeros_like(work)
        centers = {}
        for side, sel in (("xneg", work[:, 0] < 0), ("xpos", work[:, 0] > 0)):
            w = weight * sel
            core = w > 1e-4
            if not np.any(core):
                raise SystemExit(f"CUSTOM_SCALE_EMPTY_REGION: {name} {side}")
            c = np.average(work[core], axis=0, weights=w[core])
            centers[side] = c
            delta[core] += cfg["gain"] * w[core, None] * (work[core] - c)
        key = kb[name] if name in kb else obj.shape_key_add(name=name, from_mix=False)
        key.relative_key = kb["Basis"]
        key.slider_min = TRAZO_MORPH_MIN
        key.slider_max = TRAZO_MORPH_MAX
        key.value = 0.0
        newcoords = basis + delta
        key.data.foreach_set("co", newcoords.astype(np.float32).ravel())
        mag = np.linalg.norm(delta, axis=1)
        active = mag > 1e-7
        meta[name] = {
    "region": cfg["region"], "gain_per_unit": cfg["gain"], "range": [TRAZO_MORPH_MIN, TRAZO_MORPH_MAX], "baseline": 0.0,
            "affected_vertices_at_unit": int(active.sum()), "max_displacement_at_unit_mm": round(float(mag.max() * 1000), 4),
            "mean_displacement_at_unit_over_affected_mm": round(float(mag[active].mean() * 1000), 4),
            "centers_local_m": {k: [round(float(x), 6) for x in v] for k, v in centers.items()},
            "formula": "kernel espacial suave * gain * (posicion_actual - centro_lado); valor negativo contrae, positivo expande",
            "kernel": {"center_abs_m": cfg["center_abs_m"], "radii_m": cfg["radii_m"], "fully_active_rho": 0.45, "zero_at_rho": 1.0, "posterior_window_y_m": [0.0, 0.035] if cfg["region"] == "glute" else None, "waist_upper_fade_z_m": [0.900, 0.945] if cfg["region"] == "glute" else None},
            "support_source_keys": cfg["shape_keys"],
        }
        print("CUSTOM_SCALE_CREATED", name, json.dumps(meta[name], ensure_ascii=True), flush=True)
    return meta


def add_lateral_hip_excluded_thigh_key(obj, kb, values):
    """Clave aditiva bilateral: Δ de profundidad de muslo con protección lateral.

    Reproduce +.25 de las dos claves nativas de profundidad, pero multiplica el
    delta por un peso espacial. En la caja de cadera lateral el peso es 0 exacto;
    fuera de ella recupera 1 con transición suave de 25 mm. La clave nunca se
    escribe en la fuente T3.
    """
    name = THIGH_LOCAL_KEY; sp = THIGH_LOCAL_SPEC; basis = _coords(kb["Basis"]); lcoords = _coords(kb[sp["source_keys"][0]]) - basis; rcoords = _coords(kb[sp["source_keys"][1]]) - basis
    delta = sp["source_delta"] * (lcoords + rcoords)
    work = basis.copy()
    for block in kb:
        if block.name != "Basis": work += float(block.value) * (_coords(block) - basis)
    ax = np.abs(work[:, 0]); z = work[:, 2]; zlo, zhi = sp["protect_z_m"]; xlo, xhi = sp["protect_absx_m"]
    protected = (z >= zlo) & (z <= zhi) & (ax >= xlo) & (ax <= xhi)
    dx = np.maximum(np.maximum(xlo - ax, ax - xhi), 0.0); dz = np.maximum(np.maximum(zlo - z, z - zhi), 0.0)
    dist = np.sqrt(dx * dx + dz * dz); weight = _smoothstep(0.0, sp["fade_m"], dist); weight[protected] = 0.0
    masked = delta * weight[:, None]; key = kb[name] if name in kb else obj.shape_key_add(name=name, from_mix=False); key.relative_key = kb["Basis"]; key.slider_min = TRAZO_MORPH_MIN; key.slider_max = TRAZO_MORPH_MAX; key.value = 0.0
    key.data.foreach_set("co", (basis + masked).astype(np.float32).ravel()); rawmag = np.linalg.norm(delta, axis=1); mag = np.linalg.norm(masked, axis=1); active = mag > 1e-7; changed = np.linalg.norm(delta - masked, axis=1) > 1e-7
    meta = {"region": "muslo_bilateral_profundidad", "provenance": "delta_aditivo_nativo_ambos_muslos_con_mascara_espacial", "source_keys": sp["source_keys"], "source_delta_each": sp["source_delta"], "range": [TRAZO_MORPH_MIN, TRAZO_MORPH_MAX], "dial_value": float(values.get(name, 0.0)), "affected_vertices_at_unit": int(active.sum()), "max_displacement_at_unit_mm": round(float(mag.max() * 1000), 4), "raw_unmasked_max_displacement_at_unit_mm": round(float(rawmag.max() * 1000), 4), "mask_changes_delta_vertices": int(changed.sum()), "protected_box": {"z_m": sp["protect_z_m"], "abs_x_m": sp["protect_absx_m"], "weight_inside": 0.0, "fade_m": sp["fade_m"], "protected_vertices": int(protected.sum()), "max_raw_delta_inside_mm": round(float(rawmag[protected].max() * 1000), 6), "max_masked_delta_inside_mm": round(float(mag[protected].max() * 1000), 9), "mean_masked_delta_inside_mm": round(float(mag[protected].mean() * 1000), 9)}, "formula": "delta = .25*((L_native-Basis)+(R_native-Basis)); co = Basis + smoothstep(0,.025m,distance_to_protected_box)*delta; protegido=0 exacto; dosis linealmente extrapolable de -3 a +3", "symmetry": "ambas claves fuente sumadas con igual delta; máscara definida por |x| y z, no por signo lateral"}
    print("CUSTOM_THIGH_MASKED_CREATED", json.dumps(meta, ensure_ascii=True), flush=True); return name, meta


def add_thigh_shape_huso_key(obj, kb, values):
    """Deformación no uniforme por altura: contorno en huso, no escala radial."""
    name = THIGH_SHAPE_KEY; sp = THIGH_SHAPE_SPEC; basis = _coords(kb["Basis"]); dirs = (_coords(kb[sp["direction_keys"][0]]) - basis) + (_coords(kb[sp["direction_keys"][1]]) - basis)
    work = basis.copy()
    for block in kb:
        if block.name != "Basis": work += float(block.value) * (_coords(block) - basis)
    z = work[:, 2]; zlo, zhi = sp["z_m"]; t = np.clip((z - zlo) / (zhi - zlo), 0.0, 1.0); profile = -np.sin(2.0 * np.pi * t); support = (z > zlo) & (z < zhi); profile[~support] = 0.0
    delta = sp["amplitude"] * profile[:, None] * dirs; key = kb[name] if name in kb else obj.shape_key_add(name=name, from_mix=False); key.relative_key = kb["Basis"]; key.slider_min = TRAZO_MORPH_MIN; key.slider_max = TRAZO_MORPH_MAX; key.value = 0.0; key.data.foreach_set("co", (basis + delta).astype(np.float32).ravel())
    mag = np.linalg.norm(delta, axis=1); active = mag > 1e-7; sign = np.sign(work[:, 0]); outward_dx = sign * delta[:, 0]; upper = active & (t > .5); lower = active & (t < .5); imax = int(mag.argmax())
    meta = {"region": "muslo_bilateral_forma_huso", "provenance": "campo_aditivo_no_uniforme_derivado_de_direccion_nativa_horizontal", "direction_keys": sp["direction_keys"], "amplitude": sp["amplitude"], "range": [TRAZO_MORPH_MIN, TRAZO_MORPH_MAX], "dial_value": float(values.get(name, 0.0)), "z_range_m": sp["z_m"], "profile": "profile(z)=-sin(2*pi*t), t=(z-.50)/(.735-.50); arriba expande, abajo contrae; cero en extremos y fuera del muslo; dosis firmada linealmente extrapolable de -3 a +3", "affected_vertices_at_unit": int(active.sum()), "max_displacement_at_unit_mm": round(float(mag.max() * 1000), 4), "max_at_position_m": [round(float(q), 5) for q in work[imax]], "upper_expand_vertices": int((upper & (outward_dx > 1e-5)).sum()), "lower_contract_vertices": int((lower & (outward_dx < -1e-5)).sum()), "max_outward_x_upper_mm": round(float(outward_dx[upper].max() * 1000), 4) if upper.any() else 0.0, "min_outward_x_lower_mm": round(float(outward_dx[lower].min() * 1000), 4) if lower.any() else 0.0, "sum_outward_x_all_mm": round(float(outward_dx.sum() * 1000), 4), "excludes_lateral_hip_by_z_support": "z>=.735 queda exactamente fuera; no es escala radial uniforme", "symmetry": "las direcciones nativas L+R se suman con el mismo perfil de z; campo par bajo x->-x"}
    print("CUSTOM_THIGH_SHAPE_CREATED", json.dumps(meta, ensure_ascii=True), flush=True); return name, meta


def add_facial_follow_keys(obj, kb):
    """Hace que ojos/accesorios faciales sigan la deformación de la malla corporal.

    Las mallas auxiliares tienen armadura pero ninguna shape key; un morph del
    torso deformaba el cráneo y dejaba atrás esos objetos. Se transfiere el
    desplazamiento actual del vértice corporal más cercano como una clave
    correctiva derivada en cada accesorio. La T3 fuente no se modifica.
    """
    from mathutils import kdtree
    basis = _coords(kb["Basis"]); current = basis.copy()
    for block in kb:
        if block.name != "Basis": current += float(block.value) * (_coords(block) - basis)
    delta_body = current - basis; kd = kdtree.KDTree(len(basis))
    for i, p in enumerate(basis): kd.insert(Vector(p), i)
    kd.balance(); meta = {}
    for other in [o for o in bpy.data.objects if o.type == "MESH" and o is not obj]:
        base = np.asarray([tuple(v.co) for v in other.data.vertices], dtype=np.float64); moved = base.copy(); dist = []; ids = []
        for i, p in enumerate(base):
            co, idx, d = kd.find(Vector(p)); moved[i] += delta_body[idx]; dist.append(float(d)); ids.append(int(idx))
        existing_kb = other.data.shape_keys.key_blocks if other.data.shape_keys else None
        reused = existing_kb is not None
        if reused:
            names = [b.name for b in existing_kb]
            if names != ["Basis", "trazo_seguir_cuerpo_morphs_v1"]:
                raise SystemExit(f"ACCESORIO_SHAPEKEYS_INESPERADAS:{other.name}:{names}")
            key = existing_kb["trazo_seguir_cuerpo_morphs_v1"]
            key.relative_key = existing_kb["Basis"]; key.slider_min = TRAZO_MORPH_MIN; key.slider_max = TRAZO_MORPH_MAX; key.value = 1.0
        else:
            other.shape_key_add(name="Basis", from_mix=False); key = other.shape_key_add(name="trazo_seguir_cuerpo_morphs_v1", from_mix=False); key.slider_min = TRAZO_MORPH_MIN; key.slider_max = TRAZO_MORPH_MAX; key.value = 1.0
        key.data.foreach_set("co", moved.astype(np.float32).ravel())
        dm = np.linalg.norm((moved - base) * 1000.0, axis=1); meta[other.name] = {"key": "trazo_seguir_cuerpo_morphs_v1", "value": 1.0, "vertices": len(base), "reused_existing": reused, "nearest_body_distance_max_mm": round(max(dist) * 1000.0, 4), "transferred_displacement_max_mm": round(float(dm.max()), 4), "transferred_displacement_mean_mm": round(float(dm.mean()), 4), "method": "desplazamiento actual del vértice corporal más cercano en reposo; clave derivada por aplicación; no guardada en fuente"}
        print("FACIAL_FOLLOW_CREATED", other.name, json.dumps(meta[other.name], ensure_ascii=True), flush=True)
    return {"schema": "trazo.t3_editor.seguimiento_facial/1", "enabled": True, "objects": meta, "reason": "mallas auxiliares sin shape keys no seguían torso-scale-vert-incr", "note": "corrección de adherencia de accesorios, no validación anatómica"}


def add_mama_local_modes(obj, kb, values):
    """Crea en la copia las cuatro claves locales mamarias experimentales."""
    basis = _coords(kb["Basis"]); extra = np.load(MAMA_LOCAL_DIR / "MODOS_MAMA_LOCALES_ADICIONALES_V1.npz"); meta = {}
    for name in MAMA_LOCAL_NAMES:
        if name in kb: continue
        delta = np.load(MAMA_LOCAL_DIR / "trazo_mama_proyeccion_local_v1_delta.npy").astype(np.float32) if name == MAMA_LOCAL_NAMES[0] else extra[name].astype(np.float32)
        if delta.shape != basis.shape: raise SystemExit(f"MAMA_LOCAL_SHAPE_INVALID:{name}")
        key = obj.shape_key_add(name=name, from_mix=False); key.relative_key = kb["Basis"]; key.slider_min = 0.0; key.slider_max = 1.0; key.value = float(values.get(name, 0.0)); key.data.foreach_set("co", (basis + delta).astype(np.float32).ravel()); meta[name] = {"dose": key.value, "vertices": len(delta), "moved_vertices": int((np.linalg.norm(delta, axis=1) > 1e-7).sum()), "max_delta_mm": round(float(np.linalg.norm(delta, axis=1).max() * 1000), 4), "range": [0.0, 1.0]}
    return meta


def add_mama_plenitud_lateral_key(obj, kb, values):
    """Crea en la copia la clave independiente de plenitud lateral mamaria superior."""
    basis = _coords(kb["Basis"])
    if not MAMA_PLENITUD_LATERAL_DELTA.is_file():
        raise SystemExit(f"MAMA_PLENITUD_LATERAL_DELTA_MISSING: {MAMA_PLENITUD_LATERAL_DELTA}")
    delta = np.load(MAMA_PLENITUD_LATERAL_DELTA).astype(np.float64)
    if delta.shape != basis.shape:
        raise SystemExit(f"MAMA_PLENITUD_LATERAL_SHAPE_INVALID: {delta.shape} vs {basis.shape}")
    val = float(values.get(MAMA_PLENITUD_LATERAL_KEY, 0.0))
    if not (0.0 - 1e-6 <= val <= 1.0 + 1e-6):
        raise SystemExit(f"MAMA_PLENITUD_LATERAL_OUT_OF_RANGE: {val}")
    key = kb[MAMA_PLENITUD_LATERAL_KEY] if MAMA_PLENITUD_LATERAL_KEY in kb else obj.shape_key_add(name=MAMA_PLENITUD_LATERAL_KEY, from_mix=False)
    key.relative_key = kb["Basis"]
    key.slider_min = 0.0
    key.slider_max = 1.0
    key.value = val
    key.data.foreach_set("co", (basis + delta).astype(np.float32).ravel())
    mag = np.linalg.norm(delta, axis=1)
    meta = {"dose": val, "vertices": int(len(basis)), "moved_vertices": int((mag > 1e-7).sum()),
            "max_delta_mm": round(float(mag.max() * 1000.0), 4),
            "only_x": bool(np.max(np.abs(delta[:, 1:])) < 1e-9), "range": [0.0, 1.0],
            "delta_asset": str(MAMA_PLENITUD_LATERAL_DELTA.relative_to(ROOT)).replace("\\", "/"),
            "delta_asset_sha256": hashlib.sha256(MAMA_PLENITUD_LATERAL_DELTA.read_bytes()).hexdigest(),
            "source": "campo gaussiano lateral superior con difusión torso-torso, probado en build/mama_plenitud_lateral_v01; no es anatomía validada"}
    print("MAMA_PLENITUD_LATERAL_CREATED", json.dumps(meta, ensure_ascii=True), flush=True)
    return meta


def attach_facial_accessories(body, arm):
    """Emparenta y ata los accesorios faciales a la armadura (in-memory en la copia).

    La base v02 trae cejas/pestañas/ojos con Armature.object=None y sin padre;
    al girar la armadura el cuerpo sí la sigue pero ellos quedaban flotando.
    Se conserva la transformación de mundo y se devuelve constancia para el
    manifiesto. No modifica la fuente T3.
    """
    attached = []
    for o in list(bpy.data.objects):
        if o.type != "MESH" or o is body:
            continue
        mw = o.matrix_world.copy()
        amods = [m for m in o.modifiers if m.type == "ARMATURE"]
        if not amods:
            m = o.modifiers.new("Armature", "ARMATURE"); m.object = arm; amods = [m]
        for m in amods:
            m.object = arm
        if o.parent is not arm:
            o.parent = arm
            o.parent_type = "OBJECT"
            o.matrix_parent_inverse = arm.matrix_world.inverted()
            o.matrix_world = mw
        attached.append({"name": o.name, "armature": arm.name, "parent": o.parent.name if o.parent else None, "armature_modifiers": len(amods), "world_preserved": True})
    return {"schema": "trazo.t3_editor.accesorios_faciales_armadura/1", "enabled": True, "objects": attached, "reason": "los accesorios faciales deben seguir el giro y la pose de la armadura; en la base v02 el modificador Armature no tenía objeto y el padre era None"}


def structure():
    obj = bpy.data.objects.get(OBJ)
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    kb = obj.data.shape_keys.key_blocks if obj and obj.type == "MESH" and obj.data.shape_keys else []
    return {
        "mesh_exists": bool(obj is not None),
        "vertices": len(obj.data.vertices) if obj else 0,
        "shape_keys": len(kb),
        "uv_layers": len(obj.data.uv_layers) if obj else 0,
        "armatures": len(arms),
        "armature_bones": sum(len(a.data.bones) for a in arms),
        "armature_scale": [round(float(x), 8) for x in arms[0].scale] if arms else [],
        "mesh_world_scale": [round(float(x), 8) for x in obj.matrix_world.to_scale()] if obj else [],
        "modifiers": [m.type for m in obj.modifiers] if obj else [],
    }

def main():
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", required=True)
    ap.add_argument("--out-blend", required=True)
    ap.add_argument("--out-glb", required=True)
    ap.add_argument("--render-before", required=True)
    ap.add_argument("--render-after", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--label", default="personalizado_desde_editor")
    ap.add_argument("--samples", type=int, default=8)
    ap.add_argument("--width", type=int, default=900)
    ap.add_argument("--height", type=int, default=1200)
    a = ap.parse_args(raw)
    state_p = Path(a.state) if Path(a.state).is_absolute() else ROOT / a.state
    out_blend = Path(a.out_blend) if Path(a.out_blend).is_absolute() else ROOT / a.out_blend
    out_glb = Path(a.out_glb) if Path(a.out_glb).is_absolute() else ROOT / a.out_glb
    render_before = Path(a.render_before) if Path(a.render_before).is_absolute() else ROOT / a.render_before
    render_after = Path(a.render_after) if Path(a.render_after).is_absolute() else ROOT / a.render_after
    manifest_p = Path(a.manifest) if Path(a.manifest).is_absolute() else ROOT / a.manifest
    for p in (out_blend, out_glb, render_before, render_after, manifest_p):
        p.parent.mkdir(parents=True, exist_ok=True)
    if not state_p.exists(): raise SystemExit(f"STATE_MISSING: {state_p}")
    state = json.loads(state_p.read_text(encoding="utf-8"))
    src = Path(bpy.data.filepath).resolve()
    sh_before = sha(src)
    if sh_before not in (EXPECTED, EXPECTED_ALT, EXPECTED_CALIB): raise SystemExit(f"T3_SOURCE_SHA_INESPERADA: {sh_before}")
    obj = bpy.data.objects.get(OBJ); arm = bpy.data.objects.get(ARM)
    if arm is None and obj is not None:
        arm = next((m.object for m in obj.modifiers if m.type == "ARMATURE" and m.object is not None), None)
    if obj is None or arm is None or obj.type != "MESH" or arm.type != "ARMATURE":
        raise SystemExit("T3_OBJECTS_MISSING")
    facial_armature = attach_facial_accessories(obj, arm)
    # La base v02 trae los anclajes faciales MPFB sin evaluar sobre la malla
    # T3. Repararlos en cada aplicación evita que un Guardar del editor
    # reintroduzca jaw/ojos a z~0.70 y vuelva a invertir barbilla/cuello.
    facial_rig = repair_facial_rig(obj, arm)
    kb = obj.data.shape_keys.key_blocks
    # La fuente trae los sliders nativos limitados a 0..1. Ampliarlos ANTES
    # de asignar dosis evita que Blender recorte silenciosamente los valores.
    for block in kb:
        if block.name != "Basis":
            if block.name == BREAST_DISTANCE_KEY:
                block.slider_min = BREAST_DISTANCE_MIN; block.slider_max = BREAST_DISTANCE_MAX
            else:
                block.slider_min = TRAZO_MORPH_MIN; block.slider_max = TRAZO_MORPH_MAX
    before_struct = structure()
    base_keys_ok = (
        before_struct["shape_keys"] == 82
        or (before_struct["shape_keys"] == 91 and "trazo_muslo_medial_volumen_suave_v2" in kb)
        or (
            before_struct["shape_keys"] == 96
            and "trazo_base_humano_real_v1" in kb
            and "measure-chest-circ-decr" in kb
            and "measure-upperarm-circ-decr" in kb
            and "measure-forearm-circ-decr" in kb
        )
    )
    if not base_keys_ok or before_struct["armature_bones"] != 163 or before_struct["uv_layers"] != 1:
        raise SystemExit(f"T3_STRUCTURE_INESPERADA: {before_struct}")
    gscale = float(state.get("global_scale", 1.0))
    if not (TRAZO_GLOBAL_SCALE_MIN - 1e-6 <= gscale <= TRAZO_GLOBAL_SCALE_MAX + 1e-6): raise SystemExit(f"GLOBAL_SCALE_OUT_OF_RANGE: {gscale}")
    state_morphs = state.get("morphs", {})
    missing = [k for k in state_morphs if (k not in kb and k not in CUSTOM_SCALE and k not in (THIGH_LOCAL_KEY, THIGH_SHAPE_KEY) and k not in MAMA_LOCAL_NAMES and k != MAMA_PLENITUD_LATERAL_KEY) or k == "Basis"]
    if missing: raise SystemExit("STATE_MORPHS_MISSING_IN_T3: " + ",".join(missing))
    for k in CUSTOM_SCALE:
        if k in state_morphs and not (TRAZO_MORPH_MIN - 1e-6 <= float(state_morphs[k]) <= TRAZO_MORPH_MAX + 1e-6):
            raise SystemExit(f"CUSTOM_SCALE_OUT_OF_RANGE: {k}={state_morphs[k]}")
    if THIGH_LOCAL_KEY in state_morphs and not (TRAZO_MORPH_MIN - 1e-6 <= float(state_morphs[THIGH_LOCAL_KEY]) <= TRAZO_MORPH_MAX + 1e-6):
        raise SystemExit(f"CUSTOM_THIGH_OUT_OF_RANGE: {THIGH_LOCAL_KEY}={state_morphs[THIGH_LOCAL_KEY]}")
    if THIGH_SHAPE_KEY in state_morphs and not (TRAZO_MORPH_MIN - 1e-6 <= float(state_morphs[THIGH_SHAPE_KEY]) <= TRAZO_MORPH_MAX + 1e-6):
        raise SystemExit(f"CUSTOM_THIGH_SHAPE_OUT_OF_RANGE: {THIGH_SHAPE_KEY}={state_morphs[THIGH_SHAPE_KEY]}")
    for k, v in state_morphs.items():
        if k in MAMA_LOCAL_NAMES and not (0.0 - 1e-6 <= float(v) <= 1.0 + 1e-6):
            raise SystemExit(f"MAMA_LOCAL_OUT_OF_RANGE: {k}={v}")
        if k == MAMA_PLENITUD_LATERAL_KEY and not (0.0 - 1e-6 <= float(v) <= 1.0 + 1e-6):
            raise SystemExit(f"MAMA_PLENITUD_LATERAL_OUT_OF_RANGE: {k}={v}")
        if k == BREAST_DISTANCE_KEY and not (BREAST_DISTANCE_MIN - 1e-6 <= float(v) <= BREAST_DISTANCE_MAX + 1e-6):
            raise SystemExit(f"BREAST_DISTANCE_OUT_OF_SAFE_RANGE: {k}={v}; permitido {BREAST_DISTANCE_MIN}..{BREAST_DISTANCE_MAX}")
        if k in kb and k != "Basis" and not (TRAZO_MORPH_MIN - 1e-6 <= float(v) <= TRAZO_MORPH_MAX + 1e-6):
            raise SystemExit(f"NATIVE_MORPH_OUT_OF_RANGE: {k}={v}")
    actual_base = {k: float(kb[k].value) if k in kb else 0.0 for k in state_morphs}
    changes = {k: {"before": actual_base[k], "requested": float(v), "delta": float(v) - actual_base[k]}
               for k, v in state_morphs.items() if abs(float(v) - actual_base[k]) > 1e-6}
    # baseline geometry/render first, still in memory, source untouched
    guide = json.loads(GUIDE.read_text(encoding="utf-8"))["mesh_as_spatial_guide"]
    half = guide["band_half_m"]; z = guide["z"]
    def verts():
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); oe = obj.evaluated_get(dg); me = oe.to_mesh()
        vv = np.asarray([tuple(oe.matrix_world @ v.co) for v in me.vertices], dtype=float); oe.to_mesh_clear(); return vv
    def span(A, ax): return float(A[:, ax].max() - A[:, ax].min()) if len(A) else float("nan")
    def central(W, gap):
        if len(W) == 0: return W
        order = np.argsort(W[:, 0]); xs = W[order, 0]; cuts = np.where(np.diff(xs) > gap)[0]
        starts = np.r_[0, cuts + 1]; ends = np.r_[cuts, len(xs) - 1]
        for s, e in zip(starts, ends):
            if xs[s] <= 0 <= xs[e]: return W[order[s:e + 1]]
        i = int(np.argmin(np.abs(xs))); return W[order[i:i + 1]]
    def metrics(V):
        def band(zz, gap=.015, central_only=True, right=False):
            W = V[np.abs(V[:, 2] - zz) <= half]; W = central(W, gap) if central_only else W
            if right: W = W[W[:, 0] > 0]
            return span(W, 0), span(W, 1)
        b = band(z["bust"]); w = band(z["waist"]); h = band(z["hip"], gap=.030)
        t = band(z["thigh"], central_only=False, right=True); c = band(z["calf"], central_only=False, right=True)
        return {"bust_width_m": b[0], "waist_width_m": w[0], "waist_depth_m": w[1], "hip_width_m": h[0], "thigh_width_m": t[0], "calf_width_m": c[0]}
    V_before = verts(); geo_before = metrics(V_before); extents_before = [span(V_before, ax) for ax in (0, 1, 2)]
    # fixed camera/CPU scene, same as S0 known legs
    scene = bpy.context.scene; cam = bpy.data.objects.get("Camara")
    if cam is None: raise SystemExit("CAMERA_MISSING")
    scene.camera = cam; center = Vector((0.0, 0.0, 0.779))
    scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = a.samples; scene.cycles.use_denoising = True
    scene.render.resolution_x = a.width; scene.render.resolution_y = a.height; scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"; scene.render.film_transparent = False
    loc = Vector((0.0, -5.092, 0.779)); cam.location = loc; cam.rotation_euler = (center - loc).to_track_quat("-Z", "Y").to_euler(); bpy.context.view_layer.update()
    scene.render.filepath = str(render_before); bpy.ops.render.render(write_still=True)
    # apply only changed native morphs; custom independent scale keys are then
    # generated in this candidate copy and never written to the T3 source.
    for k in changes:
        if k in kb: kb[k].value = float(state_morphs[k])
    bpy.context.view_layer.update()
    custom_meta = add_independent_scale_keys(obj, kb, state_morphs)
    thigh_meta = None
    if THIGH_LOCAL_KEY in state_morphs:
        thigh_name, thigh_meta = add_lateral_hip_excluded_thigh_key(obj, kb, state_morphs)
        custom_meta[thigh_name] = thigh_meta
    if THIGH_SHAPE_KEY in state_morphs:
        shape_name, shape_meta = add_thigh_shape_huso_key(obj, kb, state_morphs)
        custom_meta[shape_name] = shape_meta
    mama_local_meta = add_mama_local_modes(obj, kb, state_morphs)
    mama_plenitud_meta = add_mama_plenitud_lateral_key(obj, kb, state_morphs)
    kb = obj.data.shape_keys.key_blocks
    for k in CUSTOM_SCALE:
        kb[k].value = float(state_morphs.get(k, 0.0))
    if THIGH_LOCAL_KEY in state_morphs:
        kb[THIGH_LOCAL_KEY].value = float(state_morphs.get(THIGH_LOCAL_KEY, 0.0))
    if THIGH_SHAPE_KEY in state_morphs:
        kb[THIGH_SHAPE_KEY].value = float(state_morphs.get(THIGH_SHAPE_KEY, 0.0))
    if abs(gscale - 1.0) > 1e-8: arm.scale = (gscale, gscale, gscale)
    bpy.context.view_layer.update()
    # Los ojos, cejas, pestañas y malla facial auxiliar deben seguir el morph
    # del cuerpo; se les añade una clave derivada en la copia candidata.
    facial_follow = add_facial_follow_keys(obj, kb)
    V_after = verts(); extents_after = [span(V_after, ax) for ax in (0, 1, 2)]
    # Encuadre adaptativo: la cámara fija recortaba la cabeza en modelos altos
    # (p.ej. torso-scale-vert-incr=2.03). Se aumenta la cobertura ortográfica y
    # se recentra; el margen del 12 % deja respirar cabeza, manos y pies.
    zmin_fit = float(np.min(V_after[:, 2])); zmax_fit = float(np.max(V_after[:, 2])); xspan_fit = float(np.max(V_after[:, 0]) - np.min(V_after[:, 0]))
    height_fit = max(0.01, zmax_fit - zmin_fit); aspect_fit = float(a.width) / float(a.height); zc = 0.5 * (zmin_fit + zmax_fit)
    cover = max(height_fit, xspan_fit / aspect_fit) * 1.12
    cam.data.type = "ORTHO"; cam.data.ortho_scale = cover; cam.location = Vector((0.0, -5.092, zc)); cam.rotation_euler = (Vector((0.0, 0.0, zc)) - cam.location).to_track_quat("-Z", "Y").to_euler(); bpy.context.view_layer.update()
    render_framing = {"mode": "adaptativo_ortografico_margen12pct", "world_z_min_m": zmin_fit, "world_z_max_m": zmax_fit, "object_height_m": height_fit, "ortho_scale_m": cover, "camera_center_z_m": zc, "camera_distance_m": 5.092, "aspect": aspect_fit, "horizontal_coverage_m": cover * aspect_fit, "previous_fixed_ortho_scale_m": 1.7147918939590454}
    # Bandas a alturas z fijas del T3 base: para comparar forma con escala global aplicada,
    # se normaliza la malla después por gscale. Así las bandas vuelven a las cotas originales.
    geo_after = metrics(V_after / gscale); after_apply_struct = structure()
    # save candidate before after-render so the rendered state is the saved state
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    scene.render.filepath = str(render_after); bpy.ops.render.render(write_still=True)
    # export selected meshes + armature; no apply transforms/modifiers, keep skins and morphs
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in bpy.data.objects:
        if o.type in ("MESH", "ARMATURE"): o.select_set(True)
    bpy.context.view_layer.objects.active = obj
    glb_error = None
    try:
        bpy.ops.export_scene.gltf(filepath=str(out_glb), export_format="GLB", use_selection=True, export_apply=False,
                                  export_morph=True, export_morph_normal=True, export_animations=False,
                                  export_skins=True, export_cameras=False, export_lights=False)
    except Exception as ex:
        glb_error = repr(ex)
    # reopen candidate and verify it persists structure and selected morph values
    reopen_error = None; after_struct = {}; reopened_vals = {}; after_glb_import = None
    try:
        bpy.ops.wm.open_mainfile(filepath=str(out_blend))
        after_struct = structure(); kk = bpy.data.objects[OBJ].data.shape_keys.key_blocks
        reopened_vals = {k: float(kk[k].value) for k in state_morphs}
    except Exception as ex:
        reopen_error = repr(ex)
    if glb_error is None and out_glb.exists():
        try:
            bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(out_glb))
            meshes = [o for o in bpy.data.objects if o.type == "MESH"]; arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
            after_glb_import = {"ok": True, "meshes": len(meshes), "armatures": len(arms),
                                "shape_key_meshes": [o.name for o in meshes if o.data.shape_keys],
                                "shape_key_counts": [len(o.data.shape_keys.key_blocks) for o in meshes if o.data.shape_keys]}
        except Exception as ex:
            after_glb_import = {"ok": False, "error": repr(ex)}
    else:
        after_glb_import = {"ok": False, "error": glb_error or "glb_missing"}
    sh_after = sha(src)
    source_obj_scale = after_struct.get("armature_scale", [1, 1, 1]) if after_struct else [1, 1, 1]
    deltas = {k: {"before": geo_before[k], "after": geo_after[k], "delta_m": geo_after[k] - geo_before[k], "delta_mm": round((geo_after[k] - geo_before[k]) * 1000, 4), "ratio": round(geo_after[k] / geo_before[k], 8) if geo_before[k] else None} for k in geo_before}
    extents = {nm: {"before_m": extents_before[i], "after_m": extents_after[i], "ratio": round(extents_after[i] / extents_before[i], 8) if extents_before[i] else None} for i, nm in enumerate(["extent_x_m", "extent_y_m", "extent_z_m"])}
    scale_uniform_ok = all(abs(v["ratio"] - gscale) < max(1e-5, gscale * 1e-5) for v in extents.values())
    out = {
        "schema": "trazo.t3_rgb_v2.editor_apply/1", "generated_at_utc": now(), "label": a.label,
        "status": "CANDIDATO_EDITABLE_PERSONALIZADO_NO_VALIDADO",
        "purpose": "Aplicar estado editable de sliders a una copia T3,render antes/después,exportar y verificar. Edición del usuario; no estimación ni validación anatómica.",
        "state": {"path": str(state_p.resolve().relative_to(ROOT)).replace("\\", "/"), "sha256": sha(state_p), "mode": state.get("mode"), "global_scale": gscale, "morph_count": len(state_morphs)},
            "source": {"path": str(src.relative_to(ROOT)).replace("\\", "/"), "sha256_before": sh_before, "sha256_after": sh_after, "expected_sha256": (EXPECTED_CALIB if sh_before == EXPECTED_CALIB else EXPECTED_ALT if sh_before == EXPECTED_ALT else EXPECTED), "unchanged": sh_before == sh_after and sh_before in (EXPECTED, EXPECTED_ALT, EXPECTED_CALIB)},
        "structure_before": before_struct, "structure_after_apply": after_apply_struct, "global_scale_uniform_world_extents_ok": scale_uniform_ok, "structure_after_reopen": after_struct, "reopen_error": reopen_error,
        "custom_morphs": {"schema": "trazo.t3_custom_scale/1", "created_in_candidate_only": True, "keys": custom_meta, "source_unchanged": sh_before == sh_after and sh_before in (EXPECTED, EXPECTED_ALT, EXPECTED_CALIB)},
        "mama_local_modes": {"schema": "trazo.t3_editor.modos_mama_locales/1", "created_in_candidate_only": True, "keys": mama_local_meta},
        "mama_plenitud_lateral": {"schema": "trazo.t3_editor.mama_plenitud_lateral/1", "created_in_candidate_only": True, "key": MAMA_PLENITUD_LATERAL_KEY, "meta": mama_plenitud_meta},
        "facial_follow": facial_follow,
        "facial_armature": facial_armature,
        "facial_rig": facial_rig,
        "render_framing": render_framing,
        "applied": {"changed_morphs": changes, "changed_count": len(changes), "global_scale": gscale, "other_keys_left_at_source_baseline": True, "morphs_unchanged_from_requested": all(abs(reopened_vals.get(k, 1e9) - float(v)) < 1e-5 for k, v in state_morphs.items()) if reopened_vals else False, "baseline_recorded_for_all_state_keys": actual_base},
        "geometry_metrics_m": {"rule": "bandas mesh-guided de T3_MORPH_TESTS;después normalizado por global_scale para comparar forma en las mismas cotas z del T3 base", "before_shape_normalized": geo_before, "after_shape_normalized": geo_after, "deltas_shape_normalized": deltas, "extents_world": extents, "extent_x_ratio_should_equal_global_scale": scale_uniform_ok, "expected_shape_delta_zero_when_only_scale": len(changes) == 0},
        "renders": {"before": {"path": str(render_before.resolve().relative_to(ROOT)).replace("\\", "/"), "sha256": sha(render_before), "bytes": render_before.stat().st_size}, "after": {"path": str(render_after.resolve().relative_to(ROOT)).replace("\\", "/"), "sha256": sha(render_after), "bytes": render_after.stat().st_size}, "changed": sha(render_before) != sha(render_after), "view": "front", "samples": a.samples, "resolution": [a.width, a.height], "engine": "CYCLES CPU"},
        "candidate": {"blend": {"path": str(out_blend.resolve().relative_to(ROOT)).replace("\\", "/"), "bytes": out_blend.stat().st_size, "sha256": sha(out_blend)}, "glb": {"path": str(out_glb.resolve().relative_to(ROOT)).replace("\\", "/") if out_glb.exists() else None, "bytes": out_glb.stat().st_size if out_glb.exists() else 0, "sha256": sha(out_glb) if out_glb.exists() else None}, "glb_export_error": glb_error, "glb_import": after_glb_import},
        "limits": ["Candidato de edición manual del usuario;no es estimación desde imagen ni candidato aprobado.","global_scale se aplica en la escala del objeto armadura raíz;todos los meshes son hijos de ella. Es transformación uniforme,no un shape key.","Métricas geométricas por bandas conocidas del T3 base;con escala≠1 se espera multiplicación de todas las medidas.","Render de baja muestra para evidencia de cambio;no es evaluación estética/anatómica.","No se toca T3 fuente,app ni state JSON de entrada;ningún gate queda abierto."],
    }
    manifest_p.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("EDITOR_APPLY_DONE", json.dumps({"status": out["status"], "state": out["state"]["mode"], "changed": list(changes), "changed_count": len(changes), "scale": gscale, "structure_after": after_struct, "shape_deltas_mm_normalized": {k: v["delta_mm"] for k, v in deltas.items()}, "extent_ratios": {k: v["ratio"] for k, v in extents.items()}, "scale_uniform_ok": scale_uniform_ok, "renders_changed": out["renders"]["changed"], "glb_import": after_glb_import, "manifest": str(manifest_p)}, ensure_ascii=True), flush=True)

if __name__ == "__main__":
    main()
