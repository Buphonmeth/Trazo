#!/usr/bin/env python3
"""
Interfaz local para el generador de prompts de Trazo.

Abre una página en 127.0.0.1 con los modos, vista previa, copia y guardado.
No usa red externa, ni frameworks, ni CDN: solo la biblioteca estándar.

Uso:
    python tools/prompts_ui.py
    python tools/prompts_ui.py --port 8791 --no-browser
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prompts_trazo as gen  # noqa: E402

MODES = ["sistema", "lote", "estetica", "aplicar", "completo", "corto"]
MAX_COUNT = 20
MAX_BODY = 1 << 20

PAGE = r"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Trazo · Prompts</title>
<style>
  :root{
    --bg:#0b0d12; --panel:#131720; --panel2:#1a202b; --line:#2a3240;
    --text:#e9edf4; --muted:#93a0b4; --dim:#6c7a90;
    --gold:#e8b54b; --gold2:#c9962f; --ok:#74c69d; --bad:#ff7b72;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--text);
    font:14px/1.55 "Segoe UI",system-ui,-apple-system,sans-serif}
  header{padding:22px 26px 16px;border-bottom:1px solid var(--line);
    display:flex;gap:16px;align-items:baseline;flex-wrap:wrap}
  h1{font-size:20px;margin:0;letter-spacing:.2px}
  header .tag{color:var(--gold);font-size:12px;letter-spacing:.14em;
    text-transform:uppercase}
  header .sub{color:var(--muted);font-size:12.5px}
  main{display:grid;grid-template-columns:380px 1fr;gap:0;min-height:calc(100vh - 76px)}
  aside{padding:20px;border-right:1px solid var(--line);background:var(--panel)}
  section{padding:20px 24px;min-width:0}
  label{display:block;color:var(--muted);font-size:11px;letter-spacing:.08em;
    text-transform:uppercase;margin:14px 0 6px}
  select,input{width:100%;padding:9px 10px;border-radius:8px;border:1px solid var(--line);
    background:var(--panel2);color:var(--text);font:inherit;outline:none}
  select:focus,input:focus{border-color:var(--gold)}
  .row{display:grid;grid-template-columns:1fr 1fr;gap:10px}
  .chips{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:6px}
  .chip{padding:9px 10px;border:1px solid var(--line);border-radius:8px;
    background:var(--panel2);cursor:pointer;font-size:12.5px;color:var(--muted);
    text-align:left;transition:.15s}
  .chip:hover{border-color:var(--gold2);color:var(--text)}
  .chip.on{border-color:var(--gold);color:var(--gold);background:#221d10}
  .check{display:flex;gap:8px;align-items:center;margin-top:14px;color:var(--muted);font-size:12.5px}
  .check input{width:auto}
  .actions{display:flex;gap:8px;margin-top:20px;flex-wrap:wrap}
  button{padding:10px 14px;border-radius:8px;border:1px solid var(--line);
    background:var(--panel2);color:var(--text);font:inherit;cursor:pointer}
  button:hover{border-color:var(--gold2)}
  button.primary{background:var(--gold);border-color:var(--gold);color:#15120a;font-weight:600}
  button.primary:hover{background:#f2c463}
  .meta{color:var(--dim);font-size:12px;margin-top:10px;min-height:18px}
  .tabs{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}
  .tab{padding:6px 11px;border:1px solid var(--line);border-radius:999px;
    background:transparent;color:var(--muted);font-size:12px;cursor:pointer}
  .tab.on{border-color:var(--gold);color:var(--gold)}
  pre{margin:0;padding:18px;border:1px solid var(--line);border-radius:10px;
    background:var(--panel);white-space:pre-wrap;word-break:break-word;
    max-height:calc(100vh - 250px);overflow:auto;font:12.5px/1.6 ui-monospace,
    "Cascadia Code",Consolas,monospace;color:#dfe6f0}
  .empty{color:var(--dim);text-align:center;padding:60px 0}
  .badge{display:inline-block;padding:2px 8px;border-radius:999px;font-size:11px;
    border:1px solid var(--line);color:var(--muted);margin-left:6px}
  .ok{color:var(--ok)} .bad{color:var(--bad)}
  .foot{margin-top:14px;color:var(--dim);font-size:11.5px}
  @media (max-width:900px){
    main{grid-template-columns:1fr}
    aside{border-right:0;border-bottom:1px solid var(--line)}
    pre{max-height:50vh}
  }
</style>
</head>
<body>
<header>
  <div>
    <div class="tag">Trazo · Taller</div>
    <h1>Generador de prompts</h1>
  </div>
  <div class="sub">Medidas, estética y aplicación al avatar · local, sin red</div>
</header>
<main>
  <aside>
    <label>Modo</label>
    <div class="chips" id="modes"></div>

    <div class="row">
      <div><label>Variantes</label><input id="count" type="number" min="1" max="20" value="1"></div>
      <div><label>Semilla</label><input id="seed" type="number" min="0" value="0"></div>
    </div>

    <label>Repositorio</label>
    <input id="repo" value="refs_privadas/imagenes">

    <label>Carpeta de salida (opcional)</label>
    <input id="out" placeholder="refs_privadas/prompts">

    <div class="check"><input id="compact" type="checkbox"><span>Versión corta (compact)</span></div>

    <div class="actions">
      <button class="primary" id="go">Generar</button>
      <button id="save">Generar y guardar</button>
      <button id="dice" title="Semilla aleatoria">🎲</button>
    </div>
    <div class="meta" id="meta"></div>
    <div class="foot">El filtro del modelo puede actuar igualmente; esto es un encuadre de tarea. Solo contenido adulto, consentido y legal.</div>
  </aside>

  <section>
    <div class="tabs" id="tabs"></div>
    <pre id="view"><div class="empty">Elige un modo y pulsa Generar.</div></pre>
    <div class="actions">
      <button id="copy">Copiar prompt</button>
      <button id="download">Descargar .md</button>
    </div>
  </section>
</main>
<script>
const MODES = ["sistema","lote","estetica","aplicar","completo","corto"];
const NAMES = {sistema:"Sistema",lote:"Lote",estetica:"Estética",
  aplicar:"Aplicar",completo:"Completo",corto:"Corto"};
let mode = "sistema", prompts = [], current = 0, lastSeed = 0;

const $ = id => document.getElementById(id);
function buildChips(){
  const box = $("modes");
  box.innerHTML = "";
  MODES.forEach(m=>{
    const b = document.createElement("button");
    b.className = "chip" + (m===mode?" on":"");
    b.textContent = NAMES[m];
    b.onclick = ()=>{ mode = m; buildChips(); };
    box.appendChild(b);
  });
}
function renderTabs(){
  const box = $("tabs"); box.innerHTML = "";
  prompts.forEach((p,i)=>{
    const b = document.createElement("button");
    b.className = "tab" + (i===current?" on":"");
    b.textContent = "Prompt " + (i+1);
    b.onclick = ()=>{ current = i; renderTabs(); render(); };
    box.appendChild(b);
  });
}
function render(){
  const p = prompts[current];
  if(!p){ $("view").innerHTML = '<div class="empty">Sin resultados.</div>'; return; }
  $("view").textContent = p.text;
  $("meta").innerHTML = `semilla <b>${lastSeed}</b> · ${p.text.length} caracteres` +
    (p.file ? ` · <span class="ok">${p.file}</span>` : "");
}
async function generate(save){
  $("go").disabled = $("save").disabled = true;
  $("meta").textContent = "Generando…";
  try{
    const res = await fetch("/api/generate", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body: JSON.stringify({
        mode, count:+$("count").value, seed:+$("seed").value,
        repo:$("repo").value, out:save ? $("out").value : "",
        compact:$("compact").checked
      })
    });
    const data = await res.json();
    if(!res.ok) throw new Error(data.error || "error");
    prompts = data.prompts; lastSeed = data.seed; current = 0;
    renderTabs(); render();
  }catch(e){
    $("meta").innerHTML = `<span class="bad">${e.message}</span>`;
  }finally{
    $("go").disabled = $("save").disabled = false;
  }
}
$("go").onclick = ()=>generate(false);
$("save").onclick = ()=>{
  if(!$("out").value.trim()) $("out").value = "refs_privadas/prompts";
  generate(true);
};
$("dice").onclick = ()=>{ $("seed").value = Math.floor(Math.random()*999999)+1; };
$("copy").onclick = async ()=>{
  const p = prompts[current]; if(!p) return;
  try{ await navigator.clipboard.writeText(p.text); $("meta").textContent = "Copiado."; }
  catch{ $("meta").textContent = "No se pudo copiar; selecciona el texto."; }
};
$("download").onclick = ()=>{
  const p = prompts[current]; if(!p) return;
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([p.text], {type:"text/markdown"}));
  a.download = `prompt_${mode}_${current+1}.md`; a.click();
  URL.revokeObjectURL(a.href);
};
buildChips();
</script>
</body>
</html>
"""


def safe_out(path: str) -> str:
    path = (path or "").strip()
    if not path:
        return ""
    path = path.replace("\\", "/").strip("/")
    if path.startswith("/") or ":" in path:
        raise ValueError("la carpeta de salida debe ser relativa")
    parts = [p for p in path.split("/") if p not in ("", ".")]
    if any(p == ".." for p in parts):
        raise ValueError("la carpeta no puede salir del proyecto")
    return "/".join(parts)


class Handler(BaseHTTPRequestHandler):
    server_version = "TrazoPrompts/1.0"

    def log_message(self, fmt, *args):
        pass

    def _json(self, code: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if urlparse(self.path).path not in ("/", "/index.html"):
            self.send_error(404)
            return
        body = PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if urlparse(self.path).path != "/api/generate":
            self.send_error(404)
            return
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if n <= 0 or n > MAX_BODY:
                raise ValueError("cuerpo inválido")
            data = json.loads(self.rfile.read(n).decode("utf-8"))
        except Exception as exc:
            self._json(400, {"error": f"solicitud inválida: {exc}"})
            return

        try:
            mode = data.get("mode", "sistema")
            if mode not in MODES:
                raise ValueError(f"modo desconocido: {mode}")
            count = max(1, min(MAX_COUNT, int(data.get("count", 1))))
            seed = int(data.get("seed", 0)) or random.randrange(1, 10**6)
            compact = bool(data.get("compact"))
            repo = str(data.get("repo") or gen.REPO).strip()
            out = safe_out(str(data.get("out") or ""))

            gen.REPO = repo or gen.REPO
            rng = random.Random(seed)
            texts = [gen.build(mode, rng, compact) for _ in range(count)]

            files = []
            if out:
                os.makedirs(out, exist_ok=True)
                for i, text in enumerate(texts, 1):
                    path = os.path.join(out, f"prompt_{mode}_{i:02d}.md")
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(text)
                    files.append(path.replace("\\", "/"))
            prompts = [{"text": t, "file": files[i] if files else ""}
                       for i, t in enumerate(texts)]
            self._json(200, {"seed": seed, "mode": mode, "prompts": prompts})
        except Exception as exc:
            self._json(400, {"error": str(exc)})


def main() -> int:
    ap = argparse.ArgumentParser(description="Interfaz local de prompts Trazo.")
    ap.add_argument("--port", type=int, default=8791)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()

    httpd = None
    port = args.port
    last = None
    for p in range(port, port + 6):
        try:
            httpd = ThreadingHTTPServer((args.host, p), Handler)
            port = p
            break
        except OSError as exc:
            last = exc
    if httpd is None:
        print(f"No pude abrir el puerto: {last}", file=sys.stderr)
        return 1

    url = f"http://{args.host}:{port}/"
    print(f"Trazo Prompts en {url}")
    print("Ctrl+C para cerrar.")
    if not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nCerrando.")
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
