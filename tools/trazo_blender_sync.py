bl_info = {
    "name": "Trazo Blender Sync",
    "author": "Trazo",
    "version": (1, 2, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > Trazo",
    "description": "Sincroniza bidireccionalmente las shape keys de Mujer_Base_MPFB por Local\\TrazoBlenderSync",
    "category": "Object",
}
# Lado Blender del puente: un timer de 60 FPS abre el bloque compartido con el
# modulo estandar mmap. Lee paquetes origin=1 (APP_C) con seqlock y, si no hay
# paquete entrante, detecta cambios locales de shape keys y los publica como
# origin=2 (BLENDER). Los cambios de C aterrizan en las shape keys de la vista
# previa aislada; este add-on no guarda el blend ni modifica el modelo del .bin.
import bpy
import mmap
import struct

SHM_NAME = r"Local\TrazoBlenderSync"
MAGIC = 0x545A4B31
BLOCK_BYTES = 512
MAX_KEYS = 122
ORIGIN_APP = 1
ORIGIN_BLENDER = 2
VALUE_LIMIT = 3.0
EPS = 1e-5
INTERVAL = 0.016
OBJ_NAME = "Mujer_Base_MPFB"

_state = {
    "mm": None,
    "last_seq": None,
    "last_hash": None,
    "last_origin": 0,
    "last_vals": None,
    "hash_key": None,
    "local_hash": 0,
    "applied": 0,
    "published": 0,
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


def _sync_key_blocks(kbs):
    """Las claves trazo_relieve_* viven solo en Blender y no se sincronizan con
    el bin C de 92 claves; se excluyen para conservar el names_hash."""
    return [kb for kb in kbs if not kb.name.startswith("trazo_relieve_")]


def _clamp_local(kbs):
    """Vector actual con Basis=0, valores finitos y recorte [-3,3]."""
    n = len(kbs)
    if hasattr(kbs, "foreach_get"):
        curr = [0.0] * n
        kbs.foreach_get("value", curr)
    else:
        curr = [kb.value for kb in kbs]
    curr[0] = 0.0
    for i in range(n):
        v = curr[i]
        if v != v:
            v = 0.0
        if v < -VALUE_LIMIT:
            v = -VALUE_LIMIT
        elif v > VALUE_LIMIT:
            v = VALUE_LIMIT
        curr[i] = v
    return curr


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
    """Lee C->Blender o, si no hay paquete nuevo de C, publica cambios locales.
    Devuelve True solo si aplicó un paquete nuevo desde C."""
    if _state["mm"] is None and not _open_mm():
        return False
    mm = _state["mm"]
    try:
        obj = bpy.data.objects.get(OBJ_NAME)
        if obj is None or obj.type != "MESH" or obj.data.shape_keys is None:
            return False
        kbs = _sync_key_blocks(obj.data.shape_keys.key_blocks)
        n_keys = len(kbs)
        if n_keys < 1 or n_keys > MAX_KEYS:
            return False
        nhash = _fnv_names(kbs)

        seq = struct.unpack_from("<I", mm, 4)[0]
        magic = struct.unpack_from("<I", mm, 0)[0]
        if seq & 1:
            return False

        # 1. C -> Blender
        if seq != _state["last_seq"]:
            raw = mm[:]
            magic, seq2, origin, names_hash = struct.unpack_from("<IIB7xQ", raw, 0)
            if magic != MAGIC or seq2 != seq or (seq2 & 1):
                return False
            if origin != ORIGIN_APP:
                # Paquete propio o de otro origen: no reaplicar ni hacer eco.
                _state["last_seq"] = seq2
                return False
            if names_hash != nhash:
                if not _state["warned_hash"]:
                    print("[TrazoSync] names_hash no coincide; no aplico")
                    _state["warned_hash"] = True
                return False
            keys = struct.unpack_from("<%df" % MAX_KEYS, raw, 24)
            for i in range(1, n_keys):
                kb = kbs[i]
                v = keys[i]
                if v != v or abs(v) >= 1000.0:
                    continue
                if v < -VALUE_LIMIT:
                    v = -VALUE_LIMIT
                elif v > VALUE_LIMIT:
                    v = VALUE_LIMIT
                if abs(kb.value - v) > 1e-7:
                    kb.value = v
            _state["last_seq"] = seq2
            _state["last_hash"] = names_hash
            _state["last_origin"] = origin
            _state["last_vals"] = _clamp_local(kbs)
            _state["applied"] += 1
            _state["last_error"] = ""
            print("[TrazoSync] seq=%d origin=%d claves aplicadas (total %d)" %
                  (seq2, origin, _state["applied"]))
            return True

        # 2. Blender -> C: solo si el usuario cambió alguna shape key local.
        curr = _clamp_local(kbs)
        last_vals = _state["last_vals"]
        if last_vals is None or len(last_vals) != n_keys:
            _state["last_vals"] = curr
            _state["hash_key"] = obj.as_pointer()
            return False
        if max(abs(a - b) for a, b in zip(curr, last_vals)) <= EPS:
            return False

        # Escritura con el mismo seqlock que C: seq impar mientras se escribe.
        base = seq if magic == MAGIC and not (seq & 1) else 0
        odd = base + 1
        struct.pack_into("<I", mm, 4, odd)
        struct.pack_into("<I", mm, 0, MAGIC)
        struct.pack_into("<B7x", mm, 8, ORIGIN_BLENDER)
        struct.pack_into("<Q", mm, 16, nhash)
        keys = [0.0] * MAX_KEYS
        keys[:n_keys] = curr
        struct.pack_into("<%df" % MAX_KEYS, mm, 24, *keys)
        struct.pack_into("<I", mm, 4, odd + 1)

        _state["last_seq"] = odd + 1
        _state["last_hash"] = nhash
        _state["last_origin"] = ORIGIN_BLENDER
        _state["last_vals"] = curr
        _state["hash_key"] = obj.as_pointer()
        _state["published"] += 1
        _state["last_error"] = ""
        print("[TrazoSync] seq=%d origin=%d cambios locales publicados (total %d)" %
              (odd + 1, ORIGIN_BLENDER, _state["published"]))
        return False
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
    bl_description = "Sincronizar las shape keys con Local\\TrazoBlenderSync cada 0.016 s"

    def execute(self, context):
        start()
        self.report({"INFO"}, "Trazo Sync iniciado")
        return {"FINISHED"}


class TRAZO_OT_sync_stop(bpy.types.Operator):
    bl_idname = "trazo.sync_stop"
    bl_label = "Detener Trazo Sync"
    bl_description = "Detener la sincronizacion con Local\\TrazoBlenderSync"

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
        layout.label(text="seq=%s  origin=%s" % (_state["last_seq"], _state["last_origin"]))
        layout.label(text="aplicadas=%d  publicadas=%d" %
                     (_state["applied"], _state["published"]))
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
    _state["last_origin"] = 0
    _state["last_vals"] = None
    _state["hash_key"] = None
    _state["warned_hash"] = False
    _open_mm()
    start()


def unregister():
    stop()
    mm = _state["mm"]
    _state["mm"] = None
    _state["connected"] = False
    _state["last_vals"] = None
    if mm is not None:
        try:
            mm.close()
        except Exception:
            pass
    for cls in reversed(_classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
