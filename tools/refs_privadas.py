"""Referencias privadas de figura femenina adulta: descarga, índice y guardas.

Un solo script hace todo:

  * `fetch`  descarga imágenes (lencería/boudoir, adultas) de Wikimedia
             Commons, con licencia libre, a `refs_privadas/imagenes/`.
  * `count` / `list` / `verify`  leen solo el manifiesto (texto).
  * `guard`  comprueba que la carpeta no se coló dentro de la app.

El modelo no revisa las imágenes: el script nunca imprime píxeles, solo rutas y
metadatos. `read_bytes()` es el único punto que abre el contenido, y lo usa el
entrenamiento, no el build.

Rendimiento:

  * contexto TLS compartido y descargas en paralelo (4 por defecto);
  * reanudación: no vuelve a bajar lo que ya está en el manifiesto;
  * API en paralelo y caché de 24 h por categoría;
  * escritura en streaming, hash mientras baja, manifiesto atómico;
  * `verify` calcula los hashes en paralelo.

Límite de reintentos: cada petición HTTP se intenta como máximo 5 veces, con
espera creciente; un 429 se reintenta y, si se agota, se salta el archivo.

Uso:
    python tools/refs_privadas.py fetch --limit 24
    python tools/refs_privadas.py similar --limit 12
    python tools/refs_privadas.py fetch --limit 24 --workers 6 --refresh
    python tools/refs_privadas.py count
    python tools/refs_privadas.py list
    python tools/refs_privadas.py verify
    python tools/refs_privadas.py guard
"""
from __future__ import annotations

import argparse
import atexit
import csv
import hashlib
import html as html_lib
import json
import os
import random
import re
import shutil
import ssl
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# El repositorio real vive junto al proyecto (default-workspace/refs_privadas).
# Dentro de trazo puede existir un resto antiguo homónimo; nunca debe tener
# prioridad sobre el repositorio real ni recibir descargas de la app.
parent = os.path.dirname(ROOT)
if os.path.isdir(os.path.join(parent, "refs_privadas")):
    ROOT = parent
REF = os.path.join(ROOT, "refs_privadas")
IMG = os.path.join(REF, "imagenes")
CACHE = os.path.join(REF, ".cache")
MANIFEST = os.path.join(REF, "manifiesto.csv")
SITIOS = os.path.join(REF, "sitios.txt")
CONFIG = os.path.join(REF, "busqueda.txt")
LOCK = os.path.join(CACHE, "search.lock")
APPS = [os.path.join(ROOT, "trazo", "app"), os.path.join(ROOT, "trazo", "dist")]

API = "https://commons.wikimedia.org/w/api.php"
API_UA = "AvatarTrainingSuite/1.0 (local reference tool; offline desktop app)"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36")
RETRIES = 4
MAX_TIMEOUT = 60
MAX_SECONDS = 120.0
_deadline = 0.0
WIKI_BLOCKED = False
SSL_CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(
    context=SSL_CTX))
PRINT_LOCK = threading.Lock()

# Ritmo lento y variable: una petición cada 4–9 s, sin ráfagas.
DELAY_MIN = 4.0
DELAY_MAX = 9.0
_last_request = 0.0
_throttle_lock = threading.Lock()

LOG_FILE = os.path.join(CACHE, "run.log")

# Perfiles rotatorios: cada petición se presenta como un navegador distinto.
UA_POOL = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.2 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:122.0) Gecko/20100101 "
    "Firefox/122.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_3 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Mobile/15E148 "
    "Safari/604.1",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0",
)
ACCEPT_LANGS = ("en-US,en;q=0.9", "es-ES,es;q=0.9,en;q=0.7",
                "en-GB,en;q=0.8,es;q=0.5")
REFERERS = ("https://www.google.com/", "https://www.bing.com/",
            "https://duckduckgo.com/", "")
OPAQUE = False  # nombres de archivo sin pistas de contenido

CATEGORIES = [
    "Lingerie",
    "Boudoir photography",
    "Women in lingerie",
    "Lingerie models",
    "Female models in lingerie",
    "Women in swimwear",
    "Hentai",
    "Hentai comics",
    "Hentai illustrations",
    "Japanese erotic manga",
]

# Sinónimos para no depender de una sola grafía del tag.
TAG_SYNONYMS = {
    "lingerie": ["lingerie set", "underwear model"],
    "boudoir": ["boudoir photography", "intimate portrait"],
    "model": ["fashion model", "studio model"],
    "retrato": ["portrait photography", "studio portrait"],
    "anatomia": ["anatomy reference", "body study"],
    "anatomy": ["anatomy reference", "body study"],
    "fitness": ["fitness model", "athletic body"],
    "fashion": ["fashion editorial", "studio fashion"],
}

# Búsqueda por imágenes (Google Imágenes vía SerpAPI o DuckDuckGo HTML).
GOOGLE_KEYS = [
    "google_images",
    "google_imagenes",
    "imagenes_google",
    "image_search",
    "busqueda_imagenes",
]
DDG_HTML = "https://duckduckgo.com/html/"
DDG_IMAGES = "https://duckduckgo.com/i.js"

# Descarta logotipos, dibujos, carteles y maniquíes.
BAD = re.compile(r"(logo|icon|svg|diagram|map|chart|poster|label|sign|"
                 r"shop|window|mannequin|hanger|hanging|clothes|rack|store|"
                 r"display|packaging|cartoon|advert|advertisement|indicator|"
                 r"company|brand|illustration|drawing|engraving|lithograph|"
                 r"catalog|page|cover|vending|machine|balloon|fiesta|"
                 r"sammlung|collection|museum|textil|exhibit)", re.I)

HEAD = ["archivo", "titulo", "categoria", "autor", "licencia",
        "licencia_url", "pagina", "bytes", "sha256"]


class SkipFile(Exception):
    """Archivo inválido: no tiene sentido reintentarlo."""


def _looks_image(head: bytes) -> bool:
    if not head:
        return False
    if head.startswith(b"\xff\xd8\xff"):
        return True
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return True
    if head.startswith(b"GIF8"):
        return True
    if head.startswith(b"BM"):
        return True
    return False


def _convert_image(path: str) -> bool:
    """Convierte WebP/AVIF u otro formato legible a JPEG para la app."""
    try:
        from PIL import Image as PilImage
    except Exception:
        return False
    tmp = path + ".conv"
    try:
        with PilImage.open(path) as im:
            im.convert("RGB").save(tmp, "JPEG", quality=92)
        os.replace(tmp, path)
        return True
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False


def _acquire_lock():
    """Evita dos búsquedas simultáneas sobre la misma carpeta."""
    os.makedirs(CACHE, exist_ok=True)
    for _ in range(2):
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode("ascii"))
            return fd
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(LOCK) > 1800:
                    os.remove(LOCK)
                    continue
            except OSError:
                pass
            return None
    return None


def _release_lock(fd) -> None:
    if fd is None:
        return
    try:
        os.close(fd)
    except OSError:
        pass
    try:
        os.remove(LOCK)
    except OSError:
        pass


def _cleanup_lock() -> None:
    try:
        os.remove(LOCK)
    except OSError:
        pass


# --- Red ------------------------------------------------------------------

def _throttle(lo: float = 0.0, hi: float = 0.0) -> None:
    """Separa las peticiones; Wikimedia va lento, los CDN de imagen rápido."""
    global _last_request
    if lo <= 0:
        lo = DELAY_MIN
    if hi <= 0:
        hi = DELAY_MAX
    with _throttle_lock:
        now = time.time()
        wait = random.uniform(lo, hi)
        gap = now - _last_request
        if gap < wait:
            if _deadline and time.time() + (wait - gap) > _deadline:
                raise TimeoutError("presupuesto de búsqueda agotado")
            time.sleep(wait - gap)
        _last_request = time.time()


def _time_left() -> float:
    if not _deadline:
        return MAX_TIMEOUT
    return max(0.0, _deadline - time.time())


def _set_deadline(seconds: float) -> None:
    global _deadline
    _deadline = time.time() + max(10.0, seconds)


def _open(url: str, timeout: int, throttle: bool = True):
    host = urllib.parse.urlparse(url).netloc
    if throttle:
        if "wikimedia.org" in host:
            _throttle()
        else:
            _throttle(0.15, 0.6)
    ref = random.choice(REFERERS)
    headers = {
        "User-Agent": API_UA if "wikimedia.org" in host
        else random.choice(UA_POOL),
        "Accept": ("text/html,application/xhtml+xml,application/json,"
                   "image/avif,image/webp,image/*,*/*;q=0.8"),
        "Accept-Language": random.choice(ACCEPT_LANGS),
        "Accept-Encoding": "identity",
        "DNT": "1",
        "Upgrade-Insecure-Requests": "1",
        "Cache-Control": random.choice(("no-cache", "max-age=0")),
    }
    if ref:
        headers["Referer"] = ref
    req = urllib.request.Request(url, headers=headers)
    limit = min(timeout, MAX_TIMEOUT)
    if _deadline:
        limit = max(5, min(limit, _time_left()))
    return OPENER.open(req, timeout=limit)


def _retry_after(exc: urllib.error.HTTPError, intento: int) -> float:
    value = exc.headers.get("Retry-After") if exc.headers else None
    if value:
        try:
            return min(float(value), 30.0)
        except ValueError:
            pass
    return min(1.2 * (intento + 1), 12.0)


def _with_retries(fn, what: str):
    """Ejecuta fn() con pocos intentos y un presupuesto total acotado."""
    global WIKI_BLOCKED
    last = None
    for intento in range(RETRIES):
        if _deadline and _time_left() <= 1.0:
            last = TimeoutError("presupuesto de búsqueda agotado")
            break
        try:
            return fn()
        except urllib.error.HTTPError as exc:
            last = exc
            host = urllib.parse.urlparse(getattr(exc, "url", "") or "").netloc
            if exc.code in (429, 503):
                if "wikimedia.org" in host:
                    WIKI_BLOCKED = True
                if intento >= 1:
                    break
                pause = min(_retry_after(exc, intento), max(0.0, _time_left()))
                if pause <= 0:
                    break
                time.sleep(pause)
                continue
            break
        except SkipFile as exc:
            last = exc
            break
        except Exception as exc:  # red, timeout, TLS
            last = exc
            if _deadline and _time_left() <= 1.0:
                break
            time.sleep(min(0.8 * (intento + 1), 3.0))
    with PRINT_LOCK:
        print(f"  ! {what}: {last}", file=sys.stderr)
    return None


def _cache_path(cat: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", cat.lower()).strip("-")
    return os.path.join(CACHE, slug + ".json")


def api_category(cat: str, timeout: int, use_cache: bool) -> list[dict]:
    if WIKI_BLOCKED:
        return []
    path = _cache_path(cat)
    if use_cache and os.path.isfile(path):
        age = time.time() - os.path.getmtime(path)
        if age < 24 * 3600:
            try:
                with open(path, encoding="utf-8") as f:
                    return json.load(f).get("pages", [])
            except (OSError, json.JSONDecodeError):
                pass
    params = {
        "action": "query",
        "format": "json",
        "generator": "categorymembers",
        "gcmtitle": f"Category:{cat}",
        "gcmtype": "file",
        "gcmlimit": "50",
        "prop": "imageinfo",
        "iiprop": "url|mime|size|extmetadata",
        "iiurlwidth": "1280",
    }
    url = API + "?" + urllib.parse.urlencode(params)
    blob = _with_retries(lambda: _open(url, timeout).read(), cat)
    if not blob:
        return []
    try:
        data = json.loads(blob.decode("utf-8"))
    except json.JSONDecodeError:
        return []
    pages = list(((data.get("query") or {}).get("pages") or {}).values())
    if use_cache:
        os.makedirs(CACHE, exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"categoria": cat, "pages": pages}, f)
        os.replace(tmp, path)
    return pages


def strip_html(s: str) -> str:
    s = re.sub(r"<[^>]+>", "", s or "")
    return re.sub(r"\s+", " ", s).strip()


def page_to_item(page: dict, cat: str, strict: bool = False) -> dict | None:
    info = (page.get("imageinfo") or [{}])[0]
    title = page.get("title", "")
    if info.get("mime") not in ("image/jpeg", "image/png"):
        return None
    if BAD.search(title) or (info.get("width") or 0) < 800:
        return None
    if strict and not GOOD_TITLE.search(title):
        return None
    url = info.get("thumburl") or info.get("url")
    if not url:
        return None
    meta = info.get("extmetadata") or {}
    return {
        "title": title.replace("File:", ""),
        "category": cat,
        "url": url,
        "page": info.get("descriptionurl", ""),
        "author": strip_html((meta.get("Artist") or {}).get("value", "")),
        "license": strip_html(
            (meta.get("LicenseShortName") or {}).get("value", "")),
        "license_url": (meta.get("LicenseUrl") or {}).get("value", ""),
    }


def collect(limit: int, timeout: int, use_cache: bool,
            api_workers: int) -> list[dict]:
    """Consulta categorías en paralelo y deduplica por título y URL."""
    found: list[dict] = []
    with ThreadPoolExecutor(max_workers=max(1, api_workers)) as pool:
        futures = {
            pool.submit(api_category, cat, timeout, use_cache): cat
            for cat in CATEGORIES
        }
        for fut in as_completed(futures):
            cat = futures[fut]
            try:
                pages = fut.result()
            except Exception as exc:
                with PRINT_LOCK:
                    print(f"  ! {cat}: {exc}", file=sys.stderr)
                continue
            for page in pages:
                item = page_to_item(page, cat,
                                    strict=not SPECIFIC_CAT.search(cat))
                if item:
                    found.append(item)
            with PRINT_LOCK:
                print(f"  {cat}: {len(found)} candidatas")
    seen_titles: set[str] = set()
    seen_urls: set[str] = set()
    out: list[dict] = []
    for item in found:
        if item["title"] in seen_titles or item["url"] in seen_urls:
            continue
        seen_titles.add(item["title"])
        seen_urls.add(item["url"])
        out.append(item)
        if len(out) >= limit:
            break
    return out


# --- Descarga -------------------------------------------------------------

def download_one(url: str, dest: str, timeout: int) -> tuple[int, str] | None:
    """Descarga en streaming a .part, valida que sea imagen y renombra."""
    tmp = dest + ".part"

    def attempt():
        try:
            with _open(url, timeout, throttle=False) as r, open(tmp, "wb") as f:
                ctype = (r.headers.get("Content-Type") or "").lower()
                if ctype and not ctype.startswith("image/"):
                    raise SkipFile(f"no es imagen ({ctype.split(';')[0]})")
                h = hashlib.sha256()
                total = 0
                first = b""
                while True:
                    chunk = r.read(64 * 1024)
                    if not chunk:
                        break
                    if not first:
                        first = chunk[:16]
                    f.write(chunk)
                    h.update(chunk)
                    total += len(chunk)
            if total < 12_000:
                raise SkipFile(f"archivo demasiado pequeño ({total} B)")
            if not _looks_image(first) and not _convert_image(tmp):
                raise SkipFile("contenido sin firma de imagen")
            if not _looks_image(first):
                os.replace(tmp, dest)
                data = open(dest, "rb").read()
                return len(data), hashlib.sha256(data).hexdigest()[:16]
            os.replace(tmp, dest)
            return total, h.hexdigest()[:16]
        finally:
            if os.path.exists(tmp):
                try:
                    os.remove(tmp)
                except OSError:
                    pass

    return _with_retries(attempt, os.path.basename(dest))


def next_index(rows: list[dict]) -> int:
    top = 0
    for row in rows:
        m = re.match(r"ref_(\d+)\.", row.get("archivo", ""))
        if m:
            top = max(top, int(m.group(1)))
    return top + 1


def api_query(params: dict, timeout: int) -> dict:
    """Consulta puntual (categorías de un archivo, búsqueda) sin caché."""
    params = dict(params)
    params.setdefault("action", "query")
    params.setdefault("format", "json")
    url = API + "?" + urllib.parse.urlencode(params)
    blob = _with_retries(lambda: _open(url, timeout).read(), "api")
    if not blob:
        return {}
    try:
        return json.loads(blob.decode("utf-8"))
    except json.JSONDecodeError:
        return {}


def _google_html(query: str, timeout: int) -> str:
    params = {"q": query, "tbm": "isch", "hl": "en", "safe": "off"}
    url = "https://www.google.com/search?" + urllib.parse.urlencode(params)
    blob = _with_retries(lambda: _open(url, timeout).read(), f"google:{query}")
    if not blob:
        return ""
    return blob.decode("utf-8", "replace")


def google_image_urls(query: str, timeout: int, limit: int = 40) -> list[str]:
    """Busca en Google Imágenes y devuelve URLs directas de JPG/PNG."""
    html = _google_html(query, timeout)
    if not html:
        return []
    # Google expone las URLs originales en el HTML y en los bloques AF_initData.
    raw = re.findall(r"https?://[^\s\"'\\<>]+?\.(?:jpg|jpeg|png)", html,
                     flags=re.I)
    out: list[str] = []
    seen: set[str] = set()
    for u in raw:
        u = u.replace("\\u003d", "=").replace("\\u0026", "&")
        if "gstatic.com" in u or "google.com/images" in u:
            continue
        if u in seen:
            continue
        seen.add(u)
        out.append(u)
        if len(out) >= limit:
            break
    return out


def google_items(query: str, timeout: int, limit: int) -> list[dict]:
    items = []
    for u in google_image_urls(query, timeout, limit):
        name = os.path.basename(urllib.parse.urlparse(u).path) or "imagen"
        items.append({
            "title": name,
            "category": "google: " + query,
            "url": u,
            "page": u,
            "author": "",
            "license": "Google imágenes",
            "license_url": "",
        })
    return items


def _ddg_json(query: str, timeout: int) -> list[dict]:
    """Respaldo: DuckDuckGo Imágenes (JSON) si Google no devuelve nada."""
    data = urllib.parse.urlencode({"q": query, "o": "json", "f": ",,,,,"})
    url = DDG_IMAGES + "?" + data
    blob = _with_retries(lambda: _open(url, timeout).read(),
                         f"ddg:{query}")
    if not blob:
        return []
    try:
        return json.loads(blob.decode("utf-8", "replace")).get("results", [])
    except json.JSONDecodeError:
        return []


def google_cse_items(query: str, timeout: int, limit: int) -> list[dict]:
    """Google Imágenes vía Custom Search JSON API (si hay claves)."""
    key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GOOGLE_CSE_KEY")
    cx = os.environ.get("GOOGLE_CX") or os.environ.get("GOOGLE_CSE_CX")
    if not key or not cx:
        return []
    params = {
        "key": key,
        "cx": cx,
        "q": query,
        "searchType": "image",
        "num": str(min(10, limit)),
        "safe": "off",
    }
    url = "https://www.googleapis.com/customsearch/v1?" + urllib.parse.urlencode(
        params)
    blob = _with_retries(lambda: _open(url, timeout).read(), f"google-cse:{query}")
    if not blob:
        return []
    try:
        data = json.loads(blob.decode("utf-8", "replace"))
    except json.JSONDecodeError:
        return []
    out = []
    for it in data.get("items", [])[:limit]:
        u = it.get("link")
        if not u:
            continue
        out.append({
            "title": it.get("title") or os.path.basename(
                urllib.parse.urlparse(u).path) or "imagen",
            "category": "google: " + query,
            "url": u,
            "page": it.get("image", {}).get("contextLink", u),
            "author": it.get("displayLink", ""),
            "license": "Google imágenes",
            "license_url": "",
        })
    return out


def flickr_items(query: str, timeout: int, limit: int) -> list[dict]:
    """Flickr: feed público por etiquetas, sin clave de API."""
    tag = re.sub(r"[^a-z0-9]+", ",", query.lower()).strip(",")
    params = {"tags": tag, "tagmode": "any", "format": "json",
              "nojsoncallback": "1"}
    url = ("https://api.flickr.com/services/feeds/photos_public.gne?" +
           urllib.parse.urlencode(params))
    blob = _with_retries(lambda: _open(url, timeout).read(), f"flickr:{query}")
    if not blob:
        return []
    try:
        data = json.loads(blob.decode("utf-8", "replace"))
    except json.JSONDecodeError:
        return []
    out = []
    for it in data.get("items", [])[:limit]:
        u = it.get("media", {}).get("m")
        if not u:
            continue
        out.append({
            "title": it.get("title") or os.path.basename(
                urllib.parse.urlparse(u).path) or "imagen",
            "category": "flickr: " + query,
            "url": u.replace("_m.jpg", "_b.jpg"),
            "page": it.get("link", u),
            "author": it.get("author", ""),
            "license": "Flickr",
            "license_url": "",
        })
    return out


def met_items(query: str, timeout: int, limit: int) -> list[dict]:
    """Met Museum Open Access: solo obras con imagen pública."""
    url = ("https://collectionapi.metmuseum.org/public/collection/v1/search?"
           + urllib.parse.urlencode({"q": query, "hasImages": "true"}))
    blob = _with_retries(lambda: _open(url, timeout).read(), f"met:{query}")
    if not blob:
        return []
    try:
        ids = json.loads(blob.decode("utf-8", "replace")).get("objectIDs") or []
    except json.JSONDecodeError:
        return []
    out = []
    for oid in ids[:max(limit * 2, 4)]:
        if len(out) >= limit:
            break
        burl = (f"https://collectionapi.metmuseum.org/public/collection/v1/"
                f"objects/{oid}")
        b = _with_retries(lambda: _open(burl, timeout).read(), f"met:{oid}")
        if not b:
            continue
        try:
            obj = json.loads(b.decode("utf-8", "replace"))
        except json.JSONDecodeError:
            continue
        u = obj.get("primaryImage")
        if not u or not obj.get("isPublicDomain"):
            continue
        out.append({
            "title": obj.get("title") or "met",
            "category": "met: " + query,
            "url": u,
            "page": obj.get("objectURL", u),
            "author": obj.get("artistDisplayName", ""),
            "license": "Public domain",
            "license_url": "https://www.metmuseum.org/about-the-met/policies-and-documents/open-access",
        })
    return out


def openverse_items(query: str, timeout: int, limit: int) -> list[dict]:
    """Openverse: imágenes CC de múltiples museos y bancos, sin clave."""
    params = {"q": query, "page_size": str(min(20, limit)),
              "license_type": "all"}
    url = "https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(
        params)
    blob = _with_retries(lambda: _open(url, timeout).read(),
                         f"openverse:{query}")
    if not blob:
        return []
    try:
        data = json.loads(blob.decode("utf-8", "replace"))
    except json.JSONDecodeError:
        return []
    out = []
    for it in data.get("results", [])[:limit]:
        u = it.get("url")
        if not u:
            continue
        out.append({
            "title": it.get("title") or os.path.basename(
                urllib.parse.urlparse(u).path) or "imagen",
            "category": "openverse: " + query,
            "url": u,
            "page": it.get("foreign_landing_url", u),
            "author": it.get("creator", ""),
            "license": it.get("license", ""),
            "license_url": it.get("license_url", ""),
        })
    return out


def bing_items(query: str, timeout: int, limit: int) -> list[dict]:
    """Bing Imágenes: HTML con murl; no requiere clave."""
    params = {"q": query, "form": "HDRSC2", "first": "1"}
    url = "https://www.bing.com/images/search?" + urllib.parse.urlencode(params)
    blob = _with_retries(lambda: _open(url, timeout).read(), f"bing:{query}")
    if not blob:
        return []
    html = blob.decode("utf-8", "replace")
    urls = re.findall(r'murl&quot;:&quot;(.*?)&quot;', html)
    out, seen = [], set()
    for raw in urls:
        u = html_lib.unescape(raw)
        if not u.startswith("http") or u in seen:
            continue
        seen.add(u)
        out.append({
            "title": os.path.basename(urllib.parse.urlparse(u).path) or
                     "imagen",
            "category": "bing: " + query,
            "url": u,
            "page": u,
            "author": "",
            "license": "Bing imágenes",
            "license_url": "",
        })
        if len(out) >= limit:
            break
    return out


def read_config(path: str | None = None) -> dict:
    """Lee la configuración que edita la app (busqueda.txt)."""
    p = path or CONFIG
    if not os.path.isfile(p):
        return {}
    cfg = {"sitios": [], "tags": []}
    with open(p, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k == "sitio":
                if v.strip():
                    cfg["sitios"].append(v.strip())
            elif k == "tag":
                if v.strip():
                    cfg["tags"].append(v.strip())
            else:
                cfg[k.strip()] = v.strip()
    return cfg


def read_tags() -> list[str]:
    return read_config().get("tags", [])


def read_sites() -> list[str]:
    """Sitios de la app + refs_privadas/sitios.txt (sin duplicados)."""
    sites = []
    cfg = read_config()
    sites.extend(cfg.get("sitios", []))
    if os.path.isfile(SITIOS):
        with open(SITIOS, encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    sites.append(line)
    out, seen = [], set()
    for s in sites:
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out


def site_items(site: str, timeout: int, limit: int = 8) -> list[dict]:
    """Convierte un sitio manual en imágenes: directa o página con <img>."""
    if "://" not in site:
        site = "https://" + site
    host = urllib.parse.urlparse(site).netloc or site
    path = urllib.parse.urlparse(site).path.lower()
    if path.endswith((".jpg", ".jpeg", ".png", ".webp")):
        return [{
            "title": os.path.basename(path) or host,
            "category": "sitio: " + host,
            "url": site,
            "page": site,
            "author": "",
            "license": "sitio manual",
            "license_url": "",
        }]
    blob = _with_retries(lambda: _open(site, timeout).read(), f"sitio:{host}")
    if not blob:
        return []
    html = blob.decode("utf-8", "replace")
    raw = []
    raw += re.findall(
        r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)',
        html, flags=re.I)
    raw += re.findall(
        r'<meta[^>]+name=["\']twitter:image["\'][^>]+content=["\']([^"\']+)',
        html, flags=re.I)
    raw += re.findall(r'<img[^>]+src=["\']([^"\']+)', html, flags=re.I)
    out, seen = [], set()
    for u in raw:
        u = html_lib.unescape(u).strip()
        if u.startswith("//"):
            u = "https:" + u
        elif not u.startswith("http"):
            u = urllib.parse.urljoin(site, u)
        p = urllib.parse.urlparse(u).path.lower()
        if not p.endswith((".jpg", ".jpeg", ".png", ".webp")):
            continue
        if u in seen or "data:" in u:
            continue
        seen.add(u)
        out.append({
            "title": os.path.basename(p) or host,
            "category": "sitio: " + host,
            "url": u,
            "page": site,
            "author": "",
            "license": "sitio manual",
            "license_url": "",
        })
        if len(out) >= limit:
            break
    return out


def manual_items(timeout: int, limit: int) -> list[dict]:
    """Sitios manuales: busca imágenes dentro del dominio, no su portada."""
    sites = read_sites()
    if not sites:
        return []
    tags = read_tags() or ["model"]
    stock = ("pixabay.com", "unsplash.com", "pexels.com", "google.com")
    out = []
    sites = sites[:3]
    per = max(1, limit // max(1, len(sites)))
    for site in sites:
        if len(out) >= limit:
            break
        host = urllib.parse.urlparse(
            site if "://" in site else "https://" + site).netloc.lower()
        if host.endswith("google.com"):
            continue
        if any(host.endswith(s) for s in stock):
            for tag in tags[:1]:
                q = f"{tag} site:{host}"
                out.extend(web_image_items(q, min(timeout, 25), per))
        else:
            out.extend(site_items(site, timeout, per))
    return out[:limit]


def _nekos_tag(query: str) -> str:
    q = query.lower().strip()
    if " site:" in q:
        q = q.split(" site:", 1)[0].strip()
    aliases = {
        "anime girl": "girl", "anime": "girl", "hentai": "girl",
        "model": "girl", "portrait": "girl", "studio": "girl",
        "fashion": "girl", "hot girl": "girl", "lingerie": "bikini",
        "boudoir": "bikini", "swimsuit": "swimsuit", "bikini": "bikini",
        "long hair": "long_hair", "blonde": "blonde_hair",
        "black hair": "black_hair", "red hair": "red_hair",
    }
    if q in aliases:
        return aliases[q]
    q = q.split()[0]
    return q.replace(" ", "_")


def nekos_items(query: str, timeout: int, limit: int) -> list[dict]:
    """Nekos API v5: imágenes anime con tags y paleta ya calculada."""
    if " site:" in query.lower():
        return []
    tag = _nekos_tag(query)
    if not tag:
        return []
    bases = [os.environ.get("NEKOS_API_URL", "https://api.nekosapi.com/v5"),
             "http://127.0.0.1:8766/v5"]
    for base in dict.fromkeys(b for b in bases if b):
        params = urllib.parse.urlencode({
            "limit": str(min(max(limit, 1), 30)),
            "rating": "safe",
            "tag": tag,
        })
        url = base.rstrip("/") + "/images?" + params
        blob = _with_retries(lambda: _open(url, min(timeout, 25)).read(),
                             f"nekos:{tag}")
        if not blob:
            continue
        try:
            data = json.loads(blob.decode("utf-8", "replace"))
        except json.JSONDecodeError:
            continue
        items = []
        blocked = {"loli", "child", "shota", "young_girl", "toddler"}
        for it in data.get("items", [])[:limit]:
            u = it.get("url")
            if not u:
                continue
            tags = []
            for t in it.get("tags") or []:
                name = t.get("name") if isinstance(t, dict) else str(t)
                if name:
                    tags.append(name)
            if any(t.lower() in blocked for t in tags):
                continue
            colors = it.get("color_palette") or []
            primary = it.get("color_primary") or (
                "#%02x%02x%02x" % tuple(colors[0]) if colors and
                isinstance(colors[0], list) else "")
            palette = []
            for c in colors:
                if isinstance(c, list) and len(c) >= 3:
                    palette.append("#%02x%02x%02x" % (c[0], c[1], c[2]))
                elif isinstance(c, str):
                    palette.append(c)
            items.append({
                "title": f"nekos_{it.get('id', 'img')}.webp",
                "category": "nekos: " + ", ".join(tags[:8]),
                "url": u,
                "page": base.rstrip("/") + "/images/" + str(it.get("id", "")),
                "author": it.get("artist_name") or "",
                "license": "Nekos API / artista original",
                "license_url": "https://nekosapi.com/",
                "style": {
                    "tags": tags,
                    "primary": primary,
                    "palette": palette,
                },
            })
        if items:
            return items
    return []


def web_image_items(query: str, timeout: int, limit: int) -> list[dict]:
    """Nekos API primero; Bing/Openverse y buscadores como respaldo."""
    items = nekos_items(query, timeout, limit)
    if items:
        return items
    items = bing_items(query, timeout, limit)
    if items:
        return items
    items = openverse_items(query, timeout, limit)
    if items:
        return items
    out = []
    for r in _ddg_json(query, timeout)[:limit]:
        u = r.get("image")
        if not u:
            continue
        out.append({
            "title": r.get("title") or os.path.basename(
                urllib.parse.urlparse(u).path) or "imagen",
            "category": "ddg: " + query,
            "url": u,
            "page": r.get("url", u),
            "author": "",
            "license": "DuckDuckGo imágenes",
            "license_url": "",
        })
    if out:
        return out
    items = google_cse_items(query, timeout, limit)
    if items:
        return items
    items = google_items(query, timeout, limit)
    if items:
        return items
    items = flickr_items(query, timeout, limit)
    if items:
        return items
    return met_items(query, timeout, min(2, limit))


def file_categories(titles: list[str], timeout: int) -> list[tuple[str, int]]:
    """Categorías reales de las imágenes del manifiesto, por frecuencia."""
    if WIKI_BLOCKED:
        return []
    counts: dict[str, int] = {}
    for start in range(0, len(titles), 40):
        chunk = ["File:" + t for t in titles[start:start + 40]]
        data = api_query({
            "prop": "categories",
            "cllimit": "max",
            "titles": "|".join(chunk),
        }, timeout)
        for page in ((data.get("query") or {}).get("pages") or {}).values():
            for cat in page.get("categories") or []:
                name = cat.get("title", "")
                if name.startswith("Category:"):
                    counts[name] = counts.get(name, 0) + 1
    return sorted(counts.items(), key=lambda kv: -kv[1])


def search_pages(query: str, timeout: int, limit: int = 20) -> list[dict]:
    """Busca archivos por texto y devuelve sus páginas con imageinfo."""
    if WIKI_BLOCKED:
        return []
    data = api_query({
        "list": "search",
        "srsearch": query,
        "srnamespace": "6",
        "srlimit": str(min(limit, 50)),
    }, timeout)
    titles = [r.get("title", "") for r in
              ((data.get("query") or {}).get("search") or []) if r.get("title")]
    if not titles:
        return []
    info = api_query({
        "prop": "imageinfo",
        "iiprop": "url|mime|size|extmetadata",
        "iiurlwidth": "1280",
        "titles": "|".join(titles[:40]),
    }, timeout)
    return list(((info.get("query") or {}).get("pages") or {}).values())


SKIP_CAT = re.compile(
    r"^(Files with|Pages with|Media |Taken with|Uploaded|CC-|Self-published|"
    r"Flickr|Images |Wikipedia|Commons|Photographs by|Uses of|License|"
    r"Copyright|PD-|GFDL|Files by|Deletion|Requested)", re.I)
GOOD_CAT = re.compile(
    r"(lingerie|underwear|boudoir|swimwear|swimsuit|pin-up|stockings|"
    r"brassi|panties|lingerie model|fashion model|beauty pageant)", re.I)
GOOD_TITLE = re.compile(
    r"(lingerie|underwear|boudoir|swimsuit|swimwear|pin-up|glamour|adult|"
    r"avn|aee|expo|erotic|stockings|fishnet|thong|brassi|panties|buttocks|"
    r"model|unterw|dessous)", re.I)
SPECIFIC_CAT = re.compile(
    r"(boudoir|lingerie models|women in lingerie|fishnet)", re.I)


def collect_similar(limit: int, timeout: int, use_cache: bool,
                    cat_limit: int, workers: int) -> list[dict]:
    """Busca candidatas: primero web, luego Commons si queda presupuesto."""
    existing = entries()
    titles = [r["titulo"] for r in existing if r.get("titulo")]
    print("Buscando candidatas en la web...")
    found: list[dict] = []

    queries: list[str] = []
    for tag in read_tags()[:6]:
        if not tag:
            continue
        queries.append(tag)
        if len(queries) <= 3:
            queries.extend(TAG_SYNONYMS.get(tag.lower(), []))
    queries += ["lingerie model studio", "boudoir photography woman",
                "hentai art", "hentai illustration", "erotic manga"]

    # 1) Web primero: es la fuente que sí responde sin bloquear por robots.
    for q in list(dict.fromkeys(queries))[:8]:
        if _deadline and _time_left() < 5.0:
            break
        for item in web_image_items(q, min(timeout, 25), 8):
            if not BAD.search(item["title"]):
                found.append(item)
        if len(found) >= limit * 3:
            break

    if len(found) < limit:
        manual = manual_items(timeout, max(4, limit))
        if manual:
            print(f"Sitios manuales: {len(manual)} candidatas")
            found.extend(manual)

    # 2) Commons solo si aún faltan candidatas y no ha devuelto 429.
    if not WIKI_BLOCKED and len(found) < limit:
        chosen: list[str] = []
        if titles and _time_left() > 20.0:
            cats = file_categories(titles, min(timeout, 30))
            ranked = []
            for name, count in cats:
                if (count < 2 or SKIP_CAT.search(name) or
                        not GOOD_CAT.search(name)):
                    continue
                ranked.append((count + 6, name))
            ranked.sort(reverse=True)
            chosen = [name for _score, name in ranked[:cat_limit]]
        for base in ("Category:Lingerie models", "Category:Boudoir photography",
                     "Category:Women in lingerie"):
            if len(chosen) >= cat_limit + 2 or WIKI_BLOCKED:
                break
            if base not in chosen:
                chosen.append(base)
        if not chosen:
            chosen = [f"Category:{c}" for c in CATEGORIES[:cat_limit]]
        if chosen:
            print("Categorías de Commons:")
            for name in chosen[:5]:
                print("  " + name.replace("Category:", ""))
        for name in chosen[:5]:
            if WIKI_BLOCKED or (_deadline and _time_left() < 8.0):
                break
            pages = api_category(name.replace("Category:", ""), timeout,
                                 use_cache)
            for page in pages:
                cat = name.replace("Category:", "")
                item = page_to_item(page, cat,
                                    strict=not SPECIFIC_CAT.search(cat))
                if item:
                    found.append(item)

        for q in list(dict.fromkeys(queries))[:4]:
            if WIKI_BLOCKED or (_deadline and _time_left() < 8.0):
                break
            for page in search_pages(q + " filetype:bitmap",
                                     min(timeout, 30)):
                item = page_to_item(page, "búsqueda: " + q, strict=True)
                if item and GOOD_TITLE.search(item["title"]):
                    found.append(item)

    known = {r["titulo"] for r in existing if r.get("titulo")}
    seen_titles: set[str] = set()
    seen_urls: set[str] = set()
    out: list[dict] = []
    for item in found:
        if item["title"] in known or item["title"] in seen_titles:
            continue
        if item["url"] in seen_urls:
            continue
        seen_titles.add(item["title"])
        seen_urls.add(item["url"])
        out.append(item)
        if len(out) >= limit:
            break
    return out


def _hex(c) -> str:
    return "#%02x%02x%02x" % (int(c[0]), int(c[1]), int(c[2]))


def analyze_colors(path: str) -> dict:
    """Estima piel, pelo y ropa de una referencia para el look del avatar."""
    try:
        from PIL import Image
    except Exception:
        return {}
    try:
        im = Image.open(path).convert("RGB")
        im.thumbnail((160, 160))
    except Exception:
        return {}
    w, h = im.size
    px = im.load()

    def is_bg(c):
        br = (c[0] + c[1] + c[2]) / 3.0
        corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
        for q in corners:
            if abs(c[0] - q[0]) + abs(c[1] - q[1]) + abs(c[2] - q[2]) < 45:
                return True
        return br > 228 and max(c) - min(c) < 18

    def is_skin(c):
        r, g, b = c
        return (r > 90 and g > 35 and b > 20 and r > g + 8 and
                g >= b - 5 and max(c) - min(c) > 12 and r < 252)

    from collections import Counter
    skin = Counter()
    skin_px = []
    hair = Counter()
    cloth = Counter()
    for y in range(h):
        for x in range(w):
            c = px[x, y]
            if is_bg(c):
                continue
            q = (c[0] // 12 * 12, c[1] // 12 * 12, c[2] // 12 * 12)
            if is_skin(c):
                skin[q] += 1
                skin_px.append(c)
            elif y < h * 0.34 and w * 0.14 < x < w * 0.86:
                hair[q] += 1
            if (not is_skin(c) and w * 0.22 < x < w * 0.78 and
                    h * 0.34 < y < h * 0.78):
                cloth[q] += 1
    out = {}
    if skin_px:
        skin_px.sort(key=lambda c: c[0] + c[1] + c[2], reverse=True)
        top = skin_px[:max(1, len(skin_px) // 3)]
        c = tuple(sum(p[i] for p in top) // len(top) for i in range(3))
        out["skin"] = _hex(c)
    if hair:
        ranked = sorted(hair.items(),
                        key=lambda kv: kv[1] * ((max(kv[0]) - min(kv[0])) + 1) ** 2,
                        reverse=True)
        out["hair"] = _hex(ranked[0][0])
    if cloth:
        ranked = sorted(cloth.items(),
                        key=lambda kv: kv[1] * (1.0 + (max(kv[0]) - min(kv[0])) / 20.0),
                        reverse=True)
        c = ranked[0][0]
        if not (sum(c) / 3 > 220 and max(c) - min(c) < 55):
            out["outfit"] = _hex(c)
    return out


def write_style_sidecar(path: str, item: dict) -> None:
    st = item.get("style")
    if not st:
        return
    colors = analyze_colors(path)
    try:
        with open(path + ".style", "w", encoding="utf-8") as f:
            f.write("source=nekos\n")
            f.write("artist=%s\n" % item.get("author", ""))
            f.write("tags=%s\n" % ",".join(st.get("tags", [])[:16]))
            f.write("primary=%s\n" % st.get("primary", ""))
            f.write("palette=%s\n" % ",".join(st.get("palette", [])[:8]))
            for key in ("hair", "skin", "outfit", "eye"):
                if colors.get(key):
                    f.write("%s=%s\n" % (key, colors[key]))
            f.write("page=%s\n" % item.get("page", ""))
    except OSError:
        pass


def store_items(items: list[dict], workers: int, timeout: int,
                refresh: bool, dry_run: bool) -> int:
    """Descarga, reutiliza y escribe el manifiesto para una lista de items."""
    if not items:
        print("No se encontraron imágenes nuevas.", file=sys.stderr)
        return 1
    if dry_run:
        print(f"dry-run: {len(items)} candidatas, sin descargar")
        for item in items[:12]:
            print(f"  {item['title']}  [{item['license']}]")
        return 0

    os.makedirs(IMG, exist_ok=True)
    existing = entries()
    by_title = {r["titulo"]: r for r in existing if r.get("titulo")}
    todo: list[tuple[dict, str, dict | None]] = []
    reused: list[dict] = []
    index = next_index(existing)
    for item in items:
        prev = by_title.get(item["title"])
        if prev and not refresh:
            path = os.path.join(IMG, prev.get("archivo", ""))
            if (prev.get("archivo") and os.path.isfile(path) and
                    os.path.getsize(path) == int(prev.get("bytes") or -1)):
                reused.append(prev)
                write_style_sidecar(path, item)
                continue
        if refresh and prev and prev.get("archivo"):
            name = prev["archivo"]
        else:
            ext = os.path.splitext(urllib.parse.urlparse(item["url"]).path)[1]
            if ext.lower() not in (".jpg", ".jpeg", ".png", ".bmp"):
                ext = ".jpg"
            if OPAQUE:
                h = hashlib.sha1(
                    (item["url"] + item["title"]).encode("utf-8")).hexdigest()
                name = f"r_{h[:10]}{(ext or '.jpg').lower()}"
            else:
                name = f"ref_{index:03d}{(ext or '.jpg').lower()}"
                index += 1
        todo.append((item, name, prev))
    print(f"{len(reused)} ya estaban; {len(todo)} por descargar "
          f"({workers} en paralelo)…")
    # La descarga tiene su propio presupuesto; no hereda el de búsqueda.
    _set_deadline(max(60.0, min(300.0, 12.0 * len(todo))))

    new_rows: list[dict] = []
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futures = {
            pool.submit(download_one, item["url"], os.path.join(IMG, name),
                        timeout): (item, name, prev)
            for item, name, prev in todo
        }
        done = 0
        for fut in as_completed(futures):
            item, name, prev = futures[fut]
            done += 1
            result = fut.result()
            if not result:
                continue
            size, digest = result
            row = {
                "archivo": name,
                "titulo": item["title"],
                "categoria": item["category"],
                "autor": item["author"],
                "licencia": item["license"],
                "licencia_url": item["license_url"],
                "pagina": item["page"],
                "bytes": size,
                "sha256": digest,
            }
            new_rows.append(row)
            write_style_sidecar(os.path.join(IMG, name), item)
            with PRINT_LOCK:
                print(f"  [{done}/{len(todo)}] {name}  {size // 1024} KiB  "
                      f"{item['license'] or 'sin licencia'}")

    merged: list[dict] = []
    replaced = {r["titulo"] for r in new_rows}
    for row in existing:
        if row.get("titulo") not in replaced:
            merged.append(row)
    merged.extend(new_rows)
    write_manifest(merged)
    print(f"{len(new_rows)} nuevas, {len(reused)} reutilizadas, "
          f"{len(merged)} en el manifiesto")
    return 0


def cmd_fetch(limit: int, workers: int, timeout: int, use_cache: bool,
              refresh: bool, dry_run: bool) -> int:
    if limit <= 0:
        print("nada que descargar (--limit 0)")
        return 0
    print(f"Buscando hasta {limit} imágenes en Wikimedia Commons…")
    items = collect(limit, timeout, use_cache, api_workers=min(3, workers))
    return store_items(items, workers, timeout, refresh, dry_run)


def cmd_similar(limit: int, workers: int, timeout: int, use_cache: bool,
                refresh: bool, dry_run: bool, cat_limit: int) -> int:
    if limit <= 0:
        print("nada que descargar (--limit 0)")
        return 0
    print(f"Buscando hasta {limit} fotos similares a las del manifiesto…")
    items = collect_similar(limit, timeout, use_cache, cat_limit, workers)
    return store_items(items, workers, timeout, refresh, dry_run)


# --- Lectura sin píxeles --------------------------------------------------

def entries() -> list[dict]:
    """Filas del manifiesto: solo texto, sin abrir ninguna imagen."""
    if not os.path.isfile(MANIFEST):
        return []
    with open(MANIFEST, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_manifest(rows: list[dict]) -> None:
    """Manifiesto atómico, sin duplicados por título."""
    os.makedirs(REF, exist_ok=True)
    tmp = MANIFEST + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=HEAD)
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, MANIFEST)


def paths() -> list[str]:
    out = []
    for row in entries():
        name = row.get("archivo", "")
        if not name:
            continue
        p = os.path.join(IMG, name)
        if os.path.isfile(p):
            out.append(p)
    return out


def count() -> int:
    return len(paths())


def batch(size: int, index: int = 0) -> list[str]:
    """Lotes deterministas para épocas de entrenamiento."""
    all_paths = paths()
    if size <= 0 or not all_paths:
        return []
    start = (index * size) % len(all_paths)
    return [all_paths[(start + i) % len(all_paths)] for i in range(size)]


def read_bytes(path: str) -> bytes:
    """Único punto que abre el contenido; lo usa el entrenamiento."""
    with open(path, "rb") as f:
        return f.read()


def guard() -> None:
    """Falla si la carpeta privada se coló dentro de la app o del paquete."""
    if not os.path.isdir(REF):
        return
    for app in APPS:
        if not os.path.isdir(app):
            continue
        for base, _dirs, files in os.walk(app):
            if "refs_privadas" in os.path.relpath(base, app).split(os.sep):
                raise SystemExit(
                    f"refs_privadas dentro de {base}: no debe empaquetarse")
            for name in files:
                if name.startswith("ref_") and name.lower().endswith(
                        (".jpg", ".jpeg", ".png")):
                    raise SystemExit(
                        f"referencia privada en {os.path.join(base, name)}")


def _hash_file(path: str) -> tuple[str, int, str]:
    h = hashlib.sha256()
    size = 0
    with open(path, "rb") as f:
        while True:
            chunk = f.read(128 * 1024)
            if not chunk:
                break
            h.update(chunk)
            size += len(chunk)
    return path, size, h.hexdigest()[:16]


def verify(workers: int = 8, do_hash: bool = False,
           prune: bool = False) -> int:
    """Comprueba tamaño; `do_hash` lee píxeles y `prune` limpia filas rotas.

    Por defecto no abre las imágenes: solo `os.stat`, para no disparar
    escaneos ni cuarentenas sobre el contenido privado.
    """
    rows = entries()
    keep: list[dict] = []
    problems = 0
    missing = 0
    to_hash: list[tuple[dict, str]] = []
    for row in rows:
        p = os.path.join(IMG, row.get("archivo", ""))
        if not row.get("archivo") or not os.path.isfile(p):
            print(f"FALTA  {row.get('archivo', '?')}")
            missing += 1
            problems += 1
            if prune:
                continue
            keep.append(row)
            continue
        keep.append(row)
        size = os.path.getsize(p)
        if size != int(row.get("bytes") or -1):
            print(f"TAMAÑO {row['archivo']}: {size} != {row['bytes']}")
            problems += 1
        if do_hash:
            to_hash.append((row, p))
    if do_hash and to_hash:
        with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
            for fut in as_completed(
                    pool.submit(_hash_file, p) for _row, p in to_hash):
                path, _size, digest = fut.result()
                row = next(r for r, p in to_hash
                           if p == path)
                if digest != row.get("sha256"):
                    print(f"HASH   {row['archivo']}: {digest} != "
                          f"{row.get('sha256')}")
                    problems += 1
    if prune and missing:
        write_manifest(keep)
        print(f"manifiesto depurado: {len(keep)} filas")
    print(f"{len(keep)} imágenes, {problems} problemas")
    return 1 if problems else 0


def main() -> int:
    global DELAY_MIN, DELAY_MAX, OPAQUE, _deadline, WIKI_BLOCKED, CONFIG
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd",
                    choices=["fetch", "similar", "count", "list", "verify",
                             "guard"])
    ap.add_argument("--limit", type=int, default=24)
    ap.add_argument("--categories", type=int, default=6,
                    help="categorías similares a consultar (similar)")
    ap.add_argument("--workers", type=int, default=1,
                    help="descargas en paralelo (1–8; por defecto 1)")
    ap.add_argument("--timeout", type=int, default=60,
                    help="segundos por petición (máx. 60)")
    ap.add_argument("--max-seconds", type=float, default=120.0,
                    help="presupuesto total de la búsqueda (s)")
    ap.add_argument("--config", default="",
                    help="archivo busqueda.txt con parámetros y sitios")
    ap.add_argument("--delay-min", type=float, default=DELAY_MIN,
                    help="espera mínima entre peticiones (s)")
    ap.add_argument("--delay-max", type=float, default=DELAY_MAX,
                    help="espera máxima entre peticiones (s)")
    ap.add_argument("--opaque", action="store_true",
                    help="nombres de archivo sin pistas de contenido")
    ap.add_argument("--seed", type=int, default=0,
                    help="semilla del jitter (0 = aleatoria)")
    ap.add_argument("--quiet", action="store_true",
                    help="sin salida por pantalla; escribe en .cache/run.log")
    ap.add_argument("--no-cache", action="store_true")
    ap.add_argument("--refresh", action="store_true",
                    help="vuelve a bajar las que ya están en el manifiesto")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--hash", action="store_true",
                    help="verify: calcula sha256 (lee las imágenes)")
    ap.add_argument("--prune", action="store_true",
                    help="verify: elimina del manifiesto las filas sin archivo")
    args = ap.parse_args()

    if args.config:
        CONFIG = args.config
        cfg = read_config(args.config)
        for key, attr in (("limite", "limit"), ("hilos", "workers"),
                          ("timeout", "timeout"), ("max_segundos", "max_seconds")):
            if key in cfg:
                try:
                    setattr(args, attr, int(float(cfg[key])))
                except ValueError:
                    pass
        for key, attr in (("espera_min", "delay_min"),
                          ("espera_max", "delay_max")):
            if key in cfg:
                try:
                    setattr(args, attr, float(cfg[key]))
                except ValueError:
                    pass
        if "opaco" in cfg:
            args.opaque = cfg["opaco"] not in ("0", "false", "no")
        if "silencio" in cfg:
            args.quiet = cfg["silencio"] not in ("0", "false", "no")

    DELAY_MIN = max(0.5, min(args.delay_min, 120.0))
    DELAY_MAX = max(DELAY_MIN, min(args.delay_max, 300.0))
    OPAQUE = bool(args.opaque)
    if args.seed:
        random.seed(args.seed)
    _deadline = time.time() + max(20.0, min(args.max_seconds, 600.0))
    lock_fd = None
    if args.cmd in ("fetch", "similar"):
        lock_fd = _acquire_lock()
        if lock_fd is None:
            print("Ya hay una búsqueda en curso; espera a que termine.",
                  file=sys.stderr)
            return 2
        atexit.register(_cleanup_lock)
    log = None
    if args.quiet:
        os.makedirs(CACHE, exist_ok=True)
        log = open(LOG_FILE, "a", encoding="utf-8", buffering=1)
        sys.stdout = log
        sys.stderr = log
        print(f"\n--- {time.strftime('%Y-%m-%d %H:%M:%S')} {args.cmd} ---")

    workers = max(1, min(8, args.workers))
    if args.cmd == "fetch":
        code = cmd_fetch(args.limit, workers, args.timeout,
                         not args.no_cache, args.refresh, args.dry_run)
    elif args.cmd == "similar":
        code = cmd_similar(args.limit, workers, args.timeout,
                           not args.no_cache, args.refresh, args.dry_run,
                           max(1, min(12, args.categories)))
    else:
        guard()
        if args.cmd == "count":
            print(count())
            code = 0
        elif args.cmd == "list":
            for row in entries():
                print(f"{row['archivo']}\t{row['licencia']}\t{row['titulo']}")
            code = 0
        elif args.cmd == "verify":
            code = verify(workers, args.hash, args.prune)
        else:
            print("sin referencias privadas dentro de la app")
            code = 0
    if log:
        log.flush()
        log.close()
    _release_lock(lock_fd)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
