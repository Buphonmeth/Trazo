#!/usr/bin/env python3
# Lado Blender del puente: lee el bloque compartido Local\TrazoBlenderSync y
# aplica las 92 shape keys al candidato abierto. Solo actua sobre el .blend que
# Blender tiene abierto; no toca el .blend fuente ni el binario del motor.
import bpy
import ctypes
import hashlib
import json
import struct
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\Users\Jesus\Documents\deepseek-harness\default-workspace\trazo")
SHM_NAME = r"Local\TrazoBlenderSync"
MAGIC = 0x545A4B31
FILE_MAP_READ = 0x0004


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fnv_names(key_blocks):
    h = 14695981039346656037
    for kb in key_blocks:
        for b in kb.name.encode("utf-8"):
            h ^= b
            h = (h * 1099511628211) & 0xFFFFFFFFFFFFFFFF
        h ^= 0
        h = (h * 1099511628211) & 0xFFFFFFFFFFFFFFFF
    return h


def read_shared(timeout=15.0):
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.OpenFileMappingW.restype = ctypes.c_void_p
    k32.OpenFileMappingW.argtypes = [ctypes.c_uint32, ctypes.c_int, ctypes.c_wchar_p]
    k32.MapViewOfFile.restype = ctypes.c_void_p
    k32.MapViewOfFile.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32,
                                  ctypes.c_uint32, ctypes.c_size_t]
    k32.UnmapViewOfFile.argtypes = [ctypes.c_void_p]
    k32.CloseHandle.argtypes = [ctypes.c_void_p]
    t0 = time.time()
    last = "sin_bloque"
    while time.time() - t0 < timeout:
        h = k32.OpenFileMappingW(FILE_MAP_READ, 0, SHM_NAME)
        if not h:
            last = "OpenFileMapping fallo %d" % ctypes.get_last_error()
            time.sleep(0.1)
            continue
        p = k32.MapViewOfFile(h, FILE_MAP_READ, 0, 0, 512)
        if not p:
            last = "MapViewOfFile fallo %d" % ctypes.get_last_error()
            k32.CloseHandle(h)
            time.sleep(0.1)
            continue
        try:
            for _ in range(200):
                raw = ctypes.string_at(p, 512)
                magic, seq, origin = struct.unpack_from("<IIB7x", raw, 0)
                if magic != MAGIC or (seq & 1):
                    last = "magic=0x%08X seq=%u" % (magic, seq)
                    time.sleep(0.002)
                    continue
                raw2 = ctypes.string_at(p, 512)
                magic2, seq2, origin2 = struct.unpack_from("<IIB7x", raw2, 0)
                if magic2 != magic or seq2 != seq:
                    time.sleep(0.002)
                    continue
                names_hash = struct.unpack_from("<Q", raw2, 16)[0]
                keys = struct.unpack_from("<122f", raw2, 24)
                return {
                    "magic": magic2, "seq": seq2, "origin": origin2,
                    "names_hash": names_hash, "keys": keys,
                }
            last = "seqlock sin instantanea estable"
        finally:
            k32.UnmapViewOfFile(p)
            k32.CloseHandle(h)
        time.sleep(0.1)
    raise RuntimeError("No se pudo leer %s: %s" % (SHM_NAME, last))


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    receipt_path = Path(args[0]) if args else ROOT / "build/blender_sync_apply_receipt.json"
    cand = Path(bpy.data.filepath).resolve()
    obj = bpy.data.objects.get("Mujer_Base_MPFB")
    if obj is None or obj.type != "MESH" or obj.data.shape_keys is None:
        cands = [o for o in bpy.data.objects if o.type == "MESH" and o.data.shape_keys
                 and len(o.data.vertices) == 19158]
        if not cands:
            raise SystemExit("No se encontro el objeto T3 con shape keys")
        obj = cands[0]
    key_blocks = obj.data.shape_keys.key_blocks
    names = [kb.name for kb in key_blocks]
    n = len(key_blocks)
    if n != 92:
        raise SystemExit("Numero de shape keys inesperado: %d" % n)
    if names[0] != "Basis":
        raise SystemExit("La shape key 0 no es Basis: %r" % names[0])
    before = [float(kb.value) for kb in key_blocks]
    shm = read_shared()
    hash_local = fnv_names(key_blocks)
    if hash_local != shm["names_hash"]:
        raise SystemExit("names_hash no coincide: local=0x%016X bloque=0x%016X; "
                         "primeras=%r" % (hash_local, shm["names_hash"], names[:8]))
    keys = shm["keys"]
    if abs(keys[0] - 1.0) > 1e-5:
        raise SystemExit("Basis del bloque no es 1.0: %r" % (keys[0],))
    changed = []
    for i, kb in enumerate(key_blocks):
        if i == 0:
            continue
        val = float(keys[i])
        if val != val or abs(val) > 100.0:
            raise SystemExit("Valor invalido en clave %d %s: %r" % (i, kb.name, val))
        if abs(val - before[i]) > 1e-7:
            changed.append({"index": i, "name": kb.name, "before": before[i], "after": val})
        kb.value = val
    bpy.context.view_layer.update()
    after = [float(kb.value) for kb in key_blocks]
    cand_sha_before = sha256(cand)
    # Guardar sobre la copia candidata abierta; el .blend fuente no se abre aqui.
    bpy.ops.wm.save_mainfile()
    cand_sha_after = sha256(cand)
    receipt = {
        "schema": "trazo.blender_sync_apply/1",
        "blender_version": bpy.app.version_string,
        "blend": str(cand),
        "blend_sha256_before_save": cand_sha_before,
        "blend_sha256_after_save": cand_sha_after,
        "shared_memory": SHM_NAME,
        "shared_magic": "0x%08X" % shm["magic"],
        "shared_seq": shm["seq"],
        "shared_origin": shm["origin"],
        "shared_names_hash": "0x%016X" % shm["names_hash"],
        "object": obj.name,
        "n_keys": n,
        "n_changed": len(changed),
        "changed": changed,
        "before": before,
        "after": after,
    }
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("BLENDER_SYNC_APPLIED seq=%d origin=%d hash=0x%016X changed=%d blend=%s" %
          (shm["seq"], shm["origin"], shm["names_hash"], len(changed), cand))
    for c in changed:
        print("BLENDER_SYNC_KEY %s %.8f -> %.8f" % (c["name"], c["before"], c["after"]))
    print("BLENDER_SYNC_RECEIPT %s" % receipt_path)
    print("BLENDER_SYNC_CAND_SHA_BEFORE %s" % cand_sha_before)
    print("BLENDER_SYNC_CAND_SHA_AFTER %s" % cand_sha_after)


if __name__ == "__main__":
    main()
