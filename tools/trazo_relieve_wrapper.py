"""Puente mínimo Blender -> DLL C para el Shape Key trazo_relieve_foto.

La lógica, lectura de archivos, validación y suma de deltas vive en
tools/trazo_relieve_bridge.c. Este módulo solo reserva el buffer nativo, copia
la coordenadas de Basis, llama a la DLL y devuelve el resultado a la shape key.
No abre archivos ni recorre vértices en Python.
"""
import ctypes
import os

import bpy

_DLL = None


def _find_dll():
    env = os.environ.get("TRAZO_RELIEVE_DLL")
    if env and os.path.isfile(env):
        return env
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    candidates = [
        os.path.join(os.getcwd(), "trazo_relieve_bridge.dll"),
        os.path.join(os.getcwd(), "build", "trazo_relieve_bridge.dll"),
        os.path.join(root, "trazo_relieve_bridge.dll"),
        os.path.join(root, "build", "trazo_relieve_bridge.dll"),
        os.path.join(root, "tools", "trazo_relieve_bridge.dll"),
        os.path.join(here, "trazo_relieve_bridge.dll"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    raise OSError("No se encontró trazo_relieve_bridge.dll; define TRAZO_RELIEVE_DLL")


def _load_dll():
    global _DLL
    if _DLL is not None:
        return _DLL
    dll = ctypes.CDLL(_find_dll())
    dll.trazo_c_aplicar_relieve_buffer.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p,
        ctypes.POINTER(ctypes.c_float), ctypes.c_int,
    ]
    dll.trazo_c_aplicar_relieve_buffer.restype = ctypes.c_int
    _DLL = dll
    return dll


def sync_relieve_c(bin_deltas, bin_kept, sk_name="trazo_relieve_foto"):
    """Aplica los deltas a la shape key y devuelve el código de la DLL (0 = OK)."""
    obj = bpy.data.objects.get("Mujer_Base_MPFB")
    if obj is None or obj.type != "MESH":
        raise RuntimeError("No se encontró el objeto Mujer_Base_MPFB")
    if obj.data.shape_keys is None:
        obj.shape_key_add(name="Basis", from_mix=False)
    kbs = obj.data.shape_keys.key_blocks
    sk = kbs.get(sk_name)
    if sk is None:
        sk = obj.shape_key_add(name=sk_name, from_mix=False)

    n_verts = len(obj.data.vertices)
    buf = (ctypes.c_float * (n_verts * 3))()
    kbs["Basis"].data.foreach_get("co", buf)
    rc = _load_dll().trazo_c_aplicar_relieve_buffer(
        os.fsencode(bin_deltas), os.fsencode(bin_kept), buf, n_verts)
    if rc == 0:
        sk.data.foreach_set("co", buf)
        sk.value = 1.0
        obj.data.update()
    return rc


if __name__ == "__main__":
    print("trazo_relieve_wrapper: usa sync_relieve_c(bin_deltas, bin_kept) dentro de Blender")
