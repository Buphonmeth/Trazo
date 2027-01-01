#!/usr/bin/env python3
"""
Puente local entre Trazo y ComfyUI (SDXL / Illustrious / Pony / FLUX).

No genera por sí mismo: habla con un ComfyUI en 127.0.0.1:8188.
La app escribe un job JSON y este script devuelve una imagen PNG.

Uso:
    python tools/comfy_bridge.py --check
    python tools/comfy_bridge.py --job refs_privadas/jobs/2d_job.json
    python tools/comfy_bridge.py --prompt "..." --width 832 --height 1216

Requiere ComfyUI arrancado con un checkpoint SDXL instalado.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, "refs_privadas")
JOBS = os.path.join(REF, "jobs")
OUT = os.path.join(REF, "generado")
BASE = os.environ.get("COMFY_URL", "http://127.0.0.1:8188").rstrip("/")
RESULT = os.path.join(JOBS, "2d_result.json")


def http_json(path: str, payload: dict | None = None, timeout: int = 30) -> dict:
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(BASE + path, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def http_bytes(path: str, timeout: int = 120) -> bytes:
    with urllib.request.urlopen(BASE + path, timeout=timeout) as r:
        return r.read()


def checkpoints() -> list[str]:
    try:
        info = http_json("/object_info/CheckpointLoaderSimple")
        return info["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]
    except Exception:
        return []


def check() -> int:
    try:
        st = http_json("/system_stats", timeout=5)
        ckpts = checkpoints()
        print(f"ComfyUI: {BASE}")
        print(f"Sistema: {st.get('system', {}).get('os', '?')} · "
              f"Python {st.get('system', {}).get('python_version', '?')}")
        if ckpts:
            print("Checkpoints:")
            for c in ckpts[:20]:
                print("  " + c)
        else:
            print("Sin checkpoints visibles.")
        return 0
    except Exception as exc:
        print(f"ComfyUI no disponible en {BASE}: {exc}", file=sys.stderr)
        print("Arranca ComfyUI o define COMFY_URL.", file=sys.stderr)
        return 3


def choose_checkpoint(ckpts: list[str]) -> str:
    if not ckpts:
        return ""
    for key in ("illustrious", "pony", "sdxl", "realvis", "juggernaut",
                "dreamshaper"):
        for c in ckpts:
            if key in c.lower():
                return c
    return ckpts[0]


def build_workflow(job: dict, ckpt: str, seed: int) -> dict:
    pos = job.get("prompt", "")
    neg = job.get("negative", "low quality, bad anatomy, extra limbs")
    w = int(job.get("width", 832))
    h = int(job.get("height", 1216))
    steps = int(job.get("steps", 28))
    cfg = float(job.get("cfg", 5.5))
    sampler = job.get("sampler", "euler")
    sched = job.get("scheduler", "normal")
    prefix = job.get("prefix", "trazo")
    return {
        "1": {"class_type": "CheckpointLoaderSimple",
              "inputs": {"ckpt_name": ckpt}},
        "2": {"class_type": "CLIPTextEncode",
              "inputs": {"text": pos, "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode",
              "inputs": {"text": neg, "clip": ["1", 1]}},
        "4": {"class_type": "EmptyLatentImage",
              "inputs": {"width": w, "height": h, "batch_size": 1}},
        "5": {"class_type": "KSampler",
              "inputs": {"seed": seed, "steps": steps, "cfg": cfg,
                          "sampler_name": sampler, "scheduler": sched,
                          "denoise": 1.0, "model": ["1", 0],
                          "positive": ["2", 0], "negative": ["3", 0],
                          "latent_image": ["4", 0]}},
        "6": {"class_type": "VAEDecode",
              "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage",
              "inputs": {"images": ["6", 0], "filename_prefix": prefix}},
    }


def generate(job: dict) -> dict:
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(JOBS, exist_ok=True)
    ckpts = checkpoints()
    ckpt = job.get("checkpoint") or choose_checkpoint(ckpts)
    if not ckpt:
        raise RuntimeError("no hay checkpoint en ComfyUI")
    seed = int(job.get("seed", -1))
    if seed < 0:
        seed = random.randint(1, 2**32 - 1)
    wf = build_workflow(job, ckpt, seed)
    client = str(uuid.uuid4())
    res = http_json("/prompt", {"prompt": wf, "client_id": client})
    pid = res.get("prompt_id")
    if not pid:
        raise RuntimeError(f"respuesta sin prompt_id: {res}")

    deadline = time.time() + float(job.get("timeout", 900))
    images = []
    while time.time() < deadline:
        hist = http_json(f"/history/{pid}", timeout=15)
        entry = hist.get(pid)
        if entry:
            images = entry.get("outputs", {}).get("7", {}).get("images", [])
            if images:
                break
        time.sleep(1.0)
    if not images:
        raise RuntimeError("tiempo agotado esperando la imagen")

    img = images[0]
    q = urllib.parse.urlencode({"filename": img["filename"],
                                "subfolder": img.get("subfolder", ""),
                                "type": img.get("type", "output")})
    data = http_bytes("/view?" + q)
    name = f"trazo_{seed}_{int(time.time())}.png"
    path = os.path.join(OUT, name)
    with open(path, "wb") as f:
        f.write(data)
    result = {"image": path.replace("\\", "/"), "seed": seed,
              "checkpoint": ckpt, "width": job.get("width", 832),
              "height": job.get("height", 1216),
              "prompt": job.get("prompt", "")}
    with open(RESULT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description="Puente Trazo ↔ ComfyUI")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--job")
    ap.add_argument("--prompt")
    ap.add_argument("--negative",
                    default="low quality, bad anatomy, extra limbs, text")
    ap.add_argument("--checkpoint", default="")
    ap.add_argument("--width", type=int, default=832)
    ap.add_argument("--height", type=int, default=1216)
    ap.add_argument("--steps", type=int, default=28)
    ap.add_argument("--cfg", type=float, default=5.5)
    ap.add_argument("--seed", type=int, default=-1)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--prefix", default="trazo")
    args = ap.parse_args()

    if args.check:
        return check()
    if args.job:
        with open(args.job, encoding="utf-8-sig") as f:
            job = json.load(f)
    elif args.prompt:
        job = {"prompt": args.prompt, "negative": args.negative,
               "width": args.width, "height": args.height, "steps": args.steps,
               "cfg": args.cfg, "seed": args.seed,
               "checkpoint": args.checkpoint, "prefix": args.prefix,
               "timeout": args.timeout}
    else:
        ap.error("usa --check, --job o --prompt")
    try:
        r = generate(job)
        print(r["image"])
        print(f"seed={r['seed']} checkpoint={r['checkpoint']}")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 4


if __name__ == "__main__":
    raise SystemExit(main())
