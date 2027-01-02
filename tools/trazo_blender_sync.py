bl_info = {
    "name": "Trazo Blender Sync",
    "author": "Trazo",
    "version": (1, 1, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > Trazo",
    "description": "Sincroniza las 92 shape keys de Mujer_Base_MPFB desde Local\\TrazoBlenderSync por mmap",
    "category": "Object",
}
# Lado Blender del puente: un timer de 60 FPS abre el bloque compartido con el
# modulo estandar mmap, lee seq y, solo si cambio, aplica los 92 floats por
# indice a Mujer_Base_MPFB.data.shape_keys.key_blocks[i].value.
import bpy
import mmap
import struct
import time

SHM_NAME = r"Local\TrazoBlenderSync"
MAGIC = 0x545A4B31
BLOCK_BYTES = 512
INTERVAL = 0.016
OBJ_NAME = "Mujer_Base_MPFB"
N_KEYS = 92

_state = {
    "mm": None,
    "last_seq": None,
    "last_hash": None,
    "last_origin": 0,
    "hash_key": None,
    "local_hash": 0,
    "applied": 0,
    "last_error": "",
    "connected": False,
    "warned_hash": False,
    "timer": False,
}


def _fnv_names(key_blocks):
    h = 14695981039346656037
    for kb in key_blocks:
        for b in kb.name.encode("utf-8"):
            h ^= b
            h = (h * 1099511628211) & 0xFFFFFFFFFFFFFFFF
        h ^= 0
        h = (h * 1099511628211) & 0xFFFFFFFFFFFFFFFF
    return h


def _open_mm():
    if _state["mm"] is not None:
        return True
    try:
        _state["mm"] = mmap.mmap(-1, BLOCK_BYTES, tagname=SHM_NAME)
        _state["connected"] = True
        _state["last_error"] = ""
        print("[TrazoSync] mmap abierto: %s" % SHM_NAME)
        return True
    except OSError as e:
        _state["last_error"] = "mmap: %s" % e
        return False


def poll_once():
    """Una lectura del bloque. Devuelve True si aplico una actualizacion."""
    if _state["mm"] is None and not _open_mm():
        return False
    mm = _state["mm"]
    try:
        seq = struct.unpack_from("<I", mm, 4)[0]
        if seq == _state["last_seq"] or (seq & 1):
            return False
        raw = mm[:]
        magic, seq2, origin, names_hash = struct.unpack_from("<IIB7xQ", raw, 0)
        if magic != MAGIC or seq2 != seq or (seq2 & 1):
            return False
        obj = bpy.data.objects.get(OBJ_NAME)
        if obj is None or obj.type != "MESH" or obj.data.shape_keys is None:
            return False
        kbs = obj.data.shape_keys.key_blocks
        if len(kbs) != N_KEYS:
            return False
        key = (obj.as_pointer(), len(kbs))
        if _state["hash_key"] != key:
            _state["hash_key"] = key
            _state["local_hash"] = _fnv_names(kbs)
        if _state["local_hash"] != names_hash:
            if not _state["warned_hash"]:
                print("[TrazoSync] names_hash no coincide; no aplico")
                _state["warned_hash"] = True
            return False
        keys = struct.unpack_from("<122f", raw, 24)
        for i in range(1, N_KEYS):
            kb = kbs[i]
            v = keys[i]
            if v == v and abs(v) < 1000.0 and abs(kb.value - v) > 1e-7:
                kb.value = v
        _state["last_seq"] = seq
        _state["last_hash"] = names_hash
        _state["last_origin"] = origin
        _state["applied"] += 1
        _state["last_error"] = ""
        print("[TrazoSync] seq=%d origin=%d claves aplicadas (total %d)" %
              (seq, origin, _state["applied"]))
        return True
    except Exception as e:
        _state["last_error"] = "%s: %s" % (type(e).__name__, e)
        return False


def _poll():
    try:
        poll_once()
    except Exception as e:
        _state["last_error"] = "%s: %s" % (type(e).__name__, e)
    return INTERVAL


def start():
    if not bpy.app.timers.is_registered(_poll):
        bpy.app.timers.register(_poll, first_interval=0.01, persistent=True)
    _state["timer"] = True


def stop():
    if bpy.app.timers.is_registered(_poll):
        bpy.app.timers.unregister(_poll)
    _state["timer"] = False


class TRAZO_OT_sync_start(bpy.types.Operator):
    bl_idname = "trazo.sync_start"
    bl_label = "Iniciar Trazo Sync"
    bl_description = "Leer Local\\TrazoBlenderSync cada 0.016 s"

    def execute(self, context):
        start()
        self.report({"INFO"}, "Trazo Sync iniciado")
        return {"FINISHED"}


class TRAZO_OT_sync_stop(bpy.types.Operator):
    bl_idname = "trazo.sync_stop"
    bl_label = "Detener Trazo Sync"
    bl_description = "Detener la lectura de Local\\TrazoBlenderSync"

    def execute(self, context):
        stop()
        self.report({"INFO"}, "Trazo Sync detenido")
        return {"FINISHED"}


class TRAZO_PT_sync(bpy.types.Panel):
    bl_label = "Trazo Sync"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Trazo"

    def draw(self, context):
        layout = self.layout
        layout.label(text="Local\\TrazoBlenderSync")
        layout.label(text="seq=%s  aplicadas=%d" % (_state["last_seq"], _state["applied"]))
        layout.label(text="timer=%s  mmap=%s" % (_state["timer"], _state["mm"] is not None))
        if _state["last_error"]:
            layout.label(text="err: " + _state["last_error"][:48])
        layout.operator("trazo.sync_start")
        layout.operator("trazo.sync_stop")


_classes = (TRAZO_OT_sync_start, TRAZO_OT_sync_stop, TRAZO_PT_sync)


def register():
    for cls in _classes:
        bpy.utils.register_class(cls)
    _state["last_seq"] = None
    _state["last_hash"] = None
    _state["hash_key"] = None
    _state["warned_hash"] = False
    _open_mm()
    start()


def unregister():
    stop()
    mm = _state["mm"]
    _state["mm"] = None
    _state["connected"] = False
    if mm is not None:
        try:
            mm.close()
        except Exception:
            pass
    for cls in reversed(_classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
