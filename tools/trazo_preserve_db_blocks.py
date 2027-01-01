#!/usr/bin/env python3
"""Persistencia sin pérdida de bloques de estado no reconstruidos por trazo_reference_db.

El worker reconstruye records/paneles/medidas base; este helper fusiona el overlay
PRESERVED_BLOCKS.json en REFERENCE_DB.json y en metadata SQLite. No valida ni
cambia geometría, gates ni mediciones: solo conserva registros existentes.
"""
from __future__ import annotations
import copy, hashlib, json, sqlite3, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_JSON = ROOT / "docs/references/reference_database/REFERENCE_DB.json"
DB_SQLITE = ROOT / "docs/references/reference_database/REFERENCE_DB.sqlite"
OVERLAY = ROOT / "docs/references/reference_database/PRESERVED_BLOCKS.json"
SCHEMA = "trazo.preserved_blocks/1"


def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_overlay():
    ov = json.loads(OVERLAY.read_text(encoding="utf-8"))
    if ov.get("schema") != SCHEMA: raise ValueError("overlay schema inesperado")
    blocks = ov.get("blocks") or {}
    if len(blocks) != ov.get("block_count") or sorted(blocks) != sorted(ov.get("block_keys") or []): raise ValueError("overlay block_count/keys inconsistente")
    return ov


def merge_overlay(db, ov):
    """Añade bloques preservados sin pisar claves núcleo reconstruidas por el worker."""
    blocks = ov["blocks"]
    for k, v in blocks.items():
        db[k] = copy.deepcopy(v)
    db["preserved_blocks"] = {"schema": SCHEMA, "overlay": str(OVERLAY.relative_to(ROOT)).replace("\\", "/"), "sha256": sha(OVERLAY), "block_count": len(blocks), "block_keys": sorted(blocks), "applied_at": now(), "note": "Overlay de bloques de estado no reconstruidos por el worker; conserva candidatos, R6, paleta, Perchance, selector y controles v01–v03. No valida ni modifica malla/gates."}
    return db


def write_marker_sqlite(con, db):
    marker = db.get("preserved_blocks") or {}
    con.execute("INSERT OR REPLACE INTO metadata VALUES(?,?)", ("preserved_blocks", json.dumps(marker, ensure_ascii=False)))
    con.execute("INSERT OR REPLACE INTO metadata VALUES(?,?)", ("preserved_state_json", json.dumps(db.get("state_blocks") or {k: db[k] for k in marker.get("block_keys", []) if k in db}, ensure_ascii=False)))


def apply_to_existing_db(db_json=DB_JSON, db_sqlite=DB_SQLITE, overlay_path=OVERLAY):
    global OVERLAY
    # permitir test con db/sqlite temporales sin tocar el overlay real
    OVERLAY = Path(overlay_path)
    ov = load_overlay(); db = json.loads(Path(db_json).read_text(encoding="utf-8")); before = sorted(db); merge_overlay(db, ov); db["state_blocks"] = {k: copy.deepcopy(v) for k, v in ov["blocks"].items()}
    tmp = Path(db_json).with_suffix(".json.tmp"); tmp.write_text(json.dumps(db, ensure_ascii=False, indent=2), encoding="utf-8")
    con = sqlite3.connect(str(db_sqlite)); write_marker_sqlite(con, db); con.commit(); con.close(); tmp.replace(Path(db_json))
    return {"ok": True, "schema": "trazo.preserved_blocks_sync/1", "synced_at": now(), "db_json": str(Path(db_json)), "db_sqlite": str(Path(db_sqlite)), "overlay": str(OVERLAY), "overlay_sha256": sha(OVERLAY), "block_count": len(ov["blocks"]), "block_keys": sorted(ov["blocks"]), "previous_keys_count": len(before), "keys_count_after": len(db), "marker": db["preserved_blocks"]}


def main():
    report = apply_to_existing_db(); print("TRAZO_PRESERVE_DB_OK", json.dumps({k: report[k] for k in ("ok", "block_count", "keys_count_after", "overlay_sha256")}, ensure_ascii=False)); return 0


if __name__ == "__main__":
    raise SystemExit(main())
