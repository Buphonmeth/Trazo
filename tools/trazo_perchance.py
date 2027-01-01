#!/usr/bin/env python3
"""Fuente Perchance en CUARENTENA SINTÉTICA + consultas editables del usuario.

No admite imágenes a la base canónica ni las mide. Perchance es IA generativa por
Internet: sus imágenes son candidatos sintéticos para exploración, no referencias
anatómicas ni verdad de R1–R6/R7. El medidor de Trazo sigue siendo local.

Config por defecto: ../refs_privadas/perchance_consultas.json (al lado de Trazo).
Uso:
  python tools/trazo_perchance.py list
  python tools/trazo_perchance.py add "consulta nueva"
  python tools/trazo_perchance.py edit q003 "modelo femenino adulto, cuerpo entero"
  python tools/trazo_perchance.py remove q008
  python tools/trazo_perchance.py disable q002
  python tools/trazo_perchance.py enable q002
  python tools/trazo_perchance.py run q003
  python tools/trazo_perchance.py run --all
El archivo JSON también se puede editar directamente; se valida antes de usar.
"""
from __future__ import annotations
import argparse, hashlib, json, os, re, shutil, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
POSSIBLE_REFS = [ROOT.parent / "refs_privadas", ROOT / "refs_privadas"]
REF = next((p for p in POSSIBLE_REFS if p.is_dir()), POSSIBLE_REFS[0])
CONFIG = REF / "perchance_consultas.json"
OUT = REF / "perchance"
MANIFEST = OUT / "PERCHANCE_MANIFEST.jsonl"
ADAPTER = ROOT / "tools/perchance_generate.mjs"
GEN_URL = "https://perchance.org/ai-text-to-image-generator"
SCHEMA = "trazo.perchance_queries/1"


def sha256(p: Path):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def default_settings():
    return {"style": "Professional Photo", "aspect": "Portrait", "count": 2, "timeout_s": 240}


def seed_queries():
    tags = []
    bp = REF / "busqueda.txt"
    if bp.exists():
        for line in bp.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if line.startswith("tag="):
                t = line.split("=", 1)[1].strip()
                if t and t not in tags: tags.append(t)
    if not tags: tags = ["lingerie", "boudoir", "model", "studio", "portrait", "anime girl", "fashion", "hot girl"]
    return [{"id": f"q{i+1:03d}", "text": t, "enabled": True} for i, t in enumerate(tags)]


def ensure_config(path: Path = CONFIG):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        cfg = {"schema": SCHEMA, "generator_url": GEN_URL, "settings": default_settings(), "queries": seed_queries(),
               "notes": "Consultas editables del usuario. Perchance es fuente externa de IMÁGENES SINTÉTICAS EN CUARENTENA; no son referencias canónicas ni verdad de medición. Añade/quita/modifica con este CLI o editando este JSON."}
        path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    return load_config(path)


def validate_config(cfg):
    if not isinstance(cfg, dict) or cfg.get("schema") != SCHEMA: raise ValueError("schema incorrecto")
    qs = cfg.get("queries"); 
    if not isinstance(qs, list): raise ValueError("queries debe ser lista")
    ids = set()
    for i, q in enumerate(qs):
        if not isinstance(q, dict) or not q.get("id") or not str(q.get("id")).strip(): raise ValueError(f"query {i} sin id")
        if q["id"] in ids: raise ValueError(f"id duplicado: {q['id']}")
        ids.add(q["id"])
        if not isinstance(q.get("text"), str) or not q["text"].strip(): raise ValueError(f"{q['id']}: texto vacío")
        if "enabled" in q and not isinstance(q["enabled"], bool): raise ValueError(f"{q['id']}: enabled debe ser boolean")
    s = cfg.get("settings") or {}
    if not str(s.get("style", "")).strip(): raise ValueError("settings.style vacío")
    if s.get("aspect") not in ("Square", "Portrait", "Landscape"): raise ValueError("settings.aspect inválido (Square|Portrait|Landscape)")
    if int(s.get("count", 2)) < 2 or int(s.get("count", 2)) > 32: raise ValueError("settings.count debe ser 2..32")
    return cfg


def load_config(path: Path = CONFIG):
    cfg = json.loads(path.read_text(encoding="utf-8")); return validate_config(cfg)


def save_config(cfg, path: Path = CONFIG):
    validate_config(cfg); path.parent.mkdir(parents=True, exist_ok=True); tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8"); os.replace(tmp, path)


def find_query(cfg, qid):
    q = next((x for x in cfg["queries"] if x["id"] == qid), None)
    if not q: raise SystemExit(f"No existe la consulta {qid}")
    return q


def command_list(cfg):
    print(f"Config: {CONFIG if CONFIG.exists() else '(se creará)'}")
    print(f"Generador: {cfg.get('generator_url', GEN_URL)} | settings: {json.dumps(cfg.get('settings'), ensure_ascii=False)}")
    print("ID      activa  consulta")
    for q in cfg["queries"]: print(f"{q['id']:<7} {'sí' if q.get('enabled', True) else 'no':<7} {q['text']}")
    print(f"Total: {len(cfg['queries'])} consultas; {sum(1 for x in cfg['queries'] if x.get('enabled', True))} activas")


def run_one(cfg, qid: str) -> bool:
    q = find_query(cfg, qid)
    if not q.get("enabled", True): raise SystemExit(f"{qid} está desactivada; actívala o usa enabled:true")
    s = cfg.get("settings", {}); OUT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S"); run_dir = OUT / qid / stamp
    if run_dir.exists(): run_dir = OUT / qid / (stamp + "_" + str(os.getpid())); run_dir.mkdir(parents=True, exist_ok=False)
    # La app lanzada desde Explorer puede no heredar el PATH donde está Node.
    # Buscar absoluto (instalación estándar) y registrar el fallo si falta.
    node_candidates = [os.environ.get("TRAZO_NODE_EXE"), r"C:\Program Files\nodejs\node.exe", r"C:\Program Files (x86)\nodejs\node.exe", shutil.which("node")]
    node = next((x for x in node_candidates if x and Path(x).is_file()), None)
    if node is None:
        err = "NODE_NO_ENCONTRADO: instala Node.js o define TRAZO_NODE_EXE; la app no heredó el PATH del terminal"
        (run_dir / "RUN_ERROR.json").write_text(json.dumps({"created_at": now(), "query_id": qid, "error": err}, ensure_ascii=False, indent=2), encoding="utf-8")
        print("PERCHANCE_RUN_FAILED", qid, err)
        return False
    cmd = [node, str(ADAPTER), "--query", q["text"], "--query-id", qid, "--style", str(s.get("style", "Professional Photo")), "--aspect", str(s.get("aspect", "Portrait")), "--count", str(int(s.get("count", 2))), "--timeout", str(int(s.get("timeout_s", 240))), "--out-dir", str(run_dir), "--url", cfg.get("generator_url", GEN_URL)]
    print(f"PERCHANCE_RUN_START {qid} · {q['text']!r} · {s}", flush=True)
    try:
        child_env = dict(os.environ)
        child_tmp = ROOT / "build/tmp_perchance_chrome"
        child_env["TRAZO_PERCHANCE_TMP"] = str(child_tmp)
        run_timeout = int(s.get("timeout_s", 240)) + 120
        breakaway = getattr(subprocess, "CREATE_BREAKAWAY_FROM_JOB", 0x01000000)
        try:
            # El hijo creado por la app no debe heredar un job restrictivo que
            # termine el Chrome auxiliar. Si el job no permite escapar, se
            # reintenta sin la bandera (el adaptador normal sigue funcionando).
            r = subprocess.run(cmd, cwd=str(ROOT), env=child_env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=run_timeout, creationflags=breakaway if os.name == "nt" else 0)
        except OSError as spawn_ex:
            if os.name != "nt":
                raise
            (run_dir / "SPAWN_FALLBACK.txt").write_text(str(spawn_ex), encoding="utf-8")
            r = subprocess.run(cmd, cwd=str(ROOT), env=child_env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=run_timeout)
    except (OSError, subprocess.TimeoutExpired) as e:
        err = f"NO_SE_PUDO_EJECUTAR_ADAPTADOR: {e}"
        (run_dir / "RUN_ERROR.json").write_text(json.dumps({"created_at": now(), "query_id": qid, "error": err, "node": node}, ensure_ascii=False, indent=2), encoding="utf-8")
        print("PERCHANCE_RUN_FAILED", qid, err)
        return False
    text = r.stdout.decode("utf-8", "replace")
    result = None
    for line in text.splitlines():
        if line.startswith("PERCHANCE_RESULT "):
            try: result = json.loads(line[len("PERCHANCE_RESULT "):])
            except Exception: pass
    if not result or not result.get("ok"):
        err = (result or {}).get("error") or text[-800:]; (run_dir / "RUN_ERROR.json").write_text(json.dumps({"created_at": now(), "query_id": qid, "error": err}, ensure_ascii=False, indent=2), encoding="utf-8"); print("PERCHANCE_RUN_FAILED", qid, err); return False
    records = []
    for im in result.get("images", []):
        p = Path(im["path"]); 
        if not p.is_absolute(): p = (ROOT / p).resolve()
        if not p.exists(): raise SystemExit(f"No existe la imagen generada: {p}")
        with Image.open(p) as i:
            i.verify()
        with Image.open(p) as i: w, h = i.size; fmt = i.format
        rec = {"schema": "trazo.perchance_synthetic_candidate/1", "created_at": now(), "query_id": qid, "query_text": q["text"], "style": s.get("style"), "aspect": s.get("aspect"), "count_requested": int(s.get("count", 2)), "generator_url": cfg.get("generator_url", GEN_URL), "provider": "perchance.org", "synthetic": True, "canonical": False, "eligible_for_measurement": False, "file": str(p), "sha256": sha256(p), "bytes": p.stat().st_size, "width": w, "height": h, "format": fmt, "mime": im.get("mime", "image/jpeg"), "note": "CANDIDATO SINTÉTICO EN CUARENTENA: IA externa por Internet; NO es referencia canónica ni verdad de medición/R1–R6/R7."}
        records.append(rec)
    with open(MANIFEST, "a", encoding="utf-8") as f:
        for rec in records: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    (run_dir / "RUN_MANIFEST.json").write_text(json.dumps({"query": q, "settings": s, "images": records, "synthetic": True, "canonical": False, "raw_output": text[-4000:]}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"PERCHANCE_RUN_OK {qid} · {len(records)} imágenes en {run_dir} · hashes completos en {MANIFEST}")
    for rec in records: print("  ", rec["file"], rec["width"], rec["height"], rec["sha256"])
    return True


def main():
    ap = argparse.ArgumentParser(description="Perchance en cuarentena sintética + consultas editables del usuario")
    ap.add_argument("--config", default=str(CONFIG), help="archivo JSON de consultas (por defecto ../refs_privadas/perchance_consultas.json)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="lista consultas y settings")
    a = sub.add_parser("add", help="añade una consulta"); a.add_argument("text"); a.add_argument("--id")
    e = sub.add_parser("edit", help="modifica el texto de una consulta"); e.add_argument("id"); e.add_argument("text")
    rm = sub.add_parser("remove", help="quita una consulta"); rm.add_argument("id")
    for name in ("enable", "disable"):
        z = sub.add_parser(name, help=name + " una consulta"); z.add_argument("id")
    r = sub.add_parser("run", help="genera imágenes en cuarentena para una consulta o --all")
    r.add_argument("id", nargs="?"); r.add_argument("--all", action="store_true"); r.add_argument("--force-disabled", action="store_true")
    st = sub.add_parser("settings", help="cambia settings: --style --aspect --count --timeout")
    st.add_argument("--style"); st.add_argument("--aspect", choices=["Square", "Portrait", "Landscape"]); st.add_argument("--count", type=int); st.add_argument("--timeout-s", type=int)
    args = ap.parse_args(); path = Path(args.config); cfg = ensure_config(path)
    if args.cmd == "list": command_list(cfg); return 0
    if args.cmd == "add":
        new_id = args.id or ("q%03d" % (max([int(m.group(1)) for q in cfg["queries"] if (m := re.fullmatch(r"q(\d+)", q["id"]))] or [0]) + 1))
        if any(q["id"] == new_id for q in cfg["queries"]): raise SystemExit("ID ya existe")
        if not args.text.strip(): raise SystemExit("texto vacío")
        cfg["queries"].append({"id": new_id, "text": args.text.strip(), "enabled": True}); save_config(cfg, path); print("consulta añadida:", new_id, args.text.strip()); return 0
    if args.cmd in ("edit", "remove", "enable", "disable"):
        q = find_query(cfg, args.id)
        if args.cmd == "edit":
            if not args.text.strip(): raise SystemExit("texto vacío")
            q["text"] = args.text.strip()
        elif args.cmd == "remove": cfg["queries"] = [x for x in cfg["queries"] if x["id"] != args.id]
        elif args.cmd == "enable": q["enabled"] = True
        elif args.cmd == "disable": q["enabled"] = False
        save_config(cfg, path); print(args.cmd + " OK:", args.id, (q.get("text") if args.cmd != "remove" else "eliminada")); return 0
    if args.cmd == "settings":
        for k, v in (("style", args.style), ("aspect", args.aspect), ("count", args.count), ("timeout_s", args.timeout_s)):
            if v is not None: cfg["settings"][k] = v
        save_config(cfg, path); print("settings:", json.dumps(cfg["settings"], ensure_ascii=False)); return 0
    if args.cmd == "run":
        if args.all:
            chosen = [q["id"] for q in cfg["queries"] if q.get("enabled", True)]
            if not chosen: raise SystemExit("No hay consultas activas")
            ok = 0
            for qid in chosen:
                if run_one(cfg, qid): ok += 1
            print(f"PERCHANCE_ALL_DONE {ok}/{len(chosen)}"); return 0 if ok == len(chosen) else 1
        if not args.id: raise SystemExit("Indica ID de consulta o --all")
        return 0 if run_one(cfg, args.id) else 1
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
