"""Wrapper mínimo Blender -> DLL C para exportar el atlas UV (C9) y el grupo
semántico dominante (C8) de Mujer_Base_MPFB.

Usa mesh.calc_loop_triangles()/mesh.loop_triangles en el MISMO orden que
tools/blender_motor_t3_export.py, de modo que el índice de triángulo ti coincide
1:1 con MotorT3::tris. No usa bmesh: bmesh.ops.triangulate puede reordenar o
elegir diagonales distintas y romper esa correspondencia.

La triangulación, validación UV, empaquetado binario, SHA-256 y manifiesto los
hace tools/trazo_uv_export_bridge.c (DLL). Python solo extrae los buffers.
"""
import argparse
import ctypes
import os
import struct
import sys

import bpy

_DLL = None


def _find_dll():
    env = os.environ.get("TRAZO_UV_EXPORT_DLL")
    if env and os.path.isfile(env):
        return env
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    for path in (
        os.path.join(os.getcwd(), "trazo_uv_export_bridge.dll"),
        os.path.join(os.getcwd(), "build", "trazo_uv_export_bridge.dll"),
        os.path.join(root, "build", "trazo_uv_export_bridge.dll"),
        os.path.join(root, "tools", "trazo_uv_export_bridge.dll"),
        os.path.join(here, "trazo_uv_export_bridge.dll"),
    ):
        if os.path.isfile(path):
            return path
    raise OSError("No se encontró trazo_uv_export_bridge.dll; define TRAZO_UV_EXPORT_DLL")


def _load_dll():
    global _DLL
    if _DLL is not None:
        return _DLL
    dll = ctypes.CDLL(_find_dll())
    dll.trazo_c_export_uv_y_grupos.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p,
        ctypes.POINTER(ctypes.c_int32), ctypes.POINTER(ctypes.c_float),
        ctypes.POINTER(ctypes.c_uint16), ctypes.POINTER(ctypes.c_uint8),
        ctypes.c_char_p, ctypes.c_int,
        ctypes.c_int, ctypes.c_int, ctypes.c_int,
    ]
    dll.trazo_c_export_uv_y_grupos.restype = ctypes.c_int
    _DLL = dll
    return dll


def exportar_c8_c9_desde_blender(kept_bin_path, out_bin_path, out_json_path):
    obj = bpy.data.objects.get("Mujer_Base_MPFB")
    if obj is None or obj.type != "MESH":
        raise RuntimeError("No se encontró el objeto Mujer_Base_MPFB")
    mesh = obj.data
    if not mesh.uv_layers.active:
        raise RuntimeError("UVMap activo no encontrado")
    if len(obj.vertex_groups) > 65535:
        raise RuntimeError("Demasiados vertex_groups para uint16")

    with open(kept_bin_path, "rb") as f:
        raw = f.read()
    if len(raw) < 4:
        raise RuntimeError("kept_bin_path inválido")
    n_kept = struct.unpack_from("<I", raw, 0)[0]
    if len(raw) != 4 + 4 * n_kept:
        raise RuntimeError("kept_bin_path: tamaño no coincide con n_kept")
    kept_idx = list(struct.unpack_from("<%di" % n_kept, raw, 4))
    kept_set = set(kept_idx)
    if len(kept_set) != n_kept:
        raise RuntimeError("kept_bin_path contiene índices duplicados")

    n_verts = len(mesh.vertices)
    if any(i < 0 or i >= n_verts for i in kept_idx):
        raise RuntimeError("kept_bin_path contiene un índice fuera de la malla")
    body_vg = obj.vertex_groups.get("body")
    if body_vg is not None:
        body_set = {v.index for v in mesh.vertices
                    if any(g.group == body_vg.index for g in v.groups)}
        if body_set != kept_set:
            raise RuntimeError("kept_bin_path no coincide con el grupo body de esta malla")

    vert_is_kept = (ctypes.c_uint8 * n_verts)()
    for i in kept_idx:
        vert_is_kept[i] = 1

    v_grp = (ctypes.c_uint16 * n_verts)()
    for v in mesh.vertices:
        best_g, best_w = 0, 0.0
        for g in v.groups:
            if g.weight > best_w:
                best_w, best_g = g.weight, g.group + 1
        v_grp[v.index] = best_g
    assert all(v_grp[i] != 0 for i in kept_idx), "Hay vértices kept sin vertex_group; C8 no sería válido"

    names = [vg.name for vg in obj.vertex_groups]
    group_names_blob = b"\0".join(n.encode("utf-8") for n in names) + (b"\0" if names else b"")

    # Mismo orden que blender_motor_t3_export.py (mesh.loop_triangles), no bmesh.
    mesh.calc_loop_triangles()
    lt = mesh.loop_triangles
    n_tris = len(lt)
    uv_layer = mesh.uv_layers.active
    uv_data = uv_layer.data
    tri_verts = (ctypes.c_int32 * (n_tris * 3))()
    tri_uvs = (ctypes.c_float * (n_tris * 6))()
    for ti, tr in enumerate(lt):
        vs = tr.vertices
        loops = tr.loops
        for li in range(3):
            tri_verts[ti * 3 + li] = vs[li]
            uv = uv_data[loops[li]].uv
            tri_uvs[ti * 6 + li * 2 + 0] = uv.x
            tri_uvs[ti * 6 + li * 2 + 1] = uv.y

    rc = _load_dll().trazo_c_export_uv_y_grupos(
        os.fsencode(out_bin_path), os.fsencode(out_json_path),
        tri_verts, tri_uvs, v_grp, vert_is_kept,
        group_names_blob, len(names), n_tris, n_verts, n_kept,
    )
    return rc


if __name__ == "__main__":
    raw = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--kept", required=True)
    ap.add_argument("--out-bin", required=True)
    ap.add_argument("--out-json", required=True)
    a = ap.parse_args(raw)
    r = exportar_c8_c9_desde_blender(a.kept, a.out_bin, a.out_json)
    print("TRAZO_C8_C9_EXPORT_RC", r)
    if r != 0:
        raise SystemExit(r if r > 0 else 1)
