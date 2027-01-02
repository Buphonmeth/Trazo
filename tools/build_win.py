"""Compila Trazo para Windows, el renderizador de capturas y los tests.

Usa el toolchain mingw-w64 del workspace (hanzi-trazo/.toolchain), sin
descargas.

Uso:
    python tools/build_win.py              # app + preview
    python tools/build_win.py --tests      # compila y ejecuta las pruebas
    python tools/build_win.py --app        # solo la app
    python tools/build_win.py --selftest   # app sin ventana, recorre pantallas
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLCHAIN = os.path.join(ROOT, "..", "hanzi-trazo", ".toolchain")
GCC = os.path.join(TOOLCHAIN, "winlibs", "mingw64", "bin", "gcc.exe")
WINDRES = os.path.join(TOOLCHAIN, "winlibs", "mingw64", "bin", "windres.exe")
SRC = os.path.join(ROOT, "app", "src", "main", "c")
# Motores C propios de Trazo. Al añadir un módulo hay que agregarlo aquí y
# llamar a su autotest en main_win32.c (se ejecuta con TRAZO_SELFTEST=1).
CORE_FILES = [
    "char.c", "method.c", "figure.c", "ink.c", "export.c", "image.c",
    "photo.c", "motor_t3.c", "motor_reticula.c", "motor_medida_triangulos.c",
    "motor_inferencia_morfos.c", "motor_pose_bench.c", "motor_refina_pose.c",
    "motor_ajuste_silueta.c", "motor_registro_reticula.c",
    "motor_blender_sync.c",
]
GUI_FILES = [
    "main_win32.c", "app.c", "ui.c", "font.c", "gfx_soft.c",
    "platform_win32.c", "widgets.c", "brand.c", "aesthetic.c", "tags.c", "library.c", "pro.c", "screens_common.c", "screens_studio.c",
    "screens_gallery.c", "screens_diversity.c", "screens_library.c", "screens_search.c", "screens_variants.c", "screens_poses.c", "screens_ai.c", "pose_db.c", "screens_pro.c", "screens_photo.c", "screens_method.c",
    "screens_sheet.c", "human3d.c", "screens_3d.c", "screens_character.c", "screens_home.c", "screens_modules.c", "screens_avatar2d.c", "screens_atelier.c", "screens_review.c", "screens_catalog.c", "anatomy.c", "avatar2d.c", "ref_style.c", "atelier.c", "fastgen.c", "menu.c", "menu_modules.c",
]
PREVIEW_FILES = [
    "tests/host/preview_main.c", "app.c", "ui.c", "font.c", "gfx_soft.c",
    "tests/host/platform_host.c", "widgets.c", "brand.c", "aesthetic.c", "tags.c", "library.c", "pro.c", "screens_common.c",
    "screens_studio.c", "screens_gallery.c", "screens_diversity.c", "screens_library.c", "screens_search.c", "screens_variants.c", "screens_poses.c", "screens_ai.c", "pose_db.c", "screens_pro.c", "screens_photo.c",
    "screens_method.c", "screens_sheet.c", "human3d.c", "screens_3d.c", "screens_character.c", "screens_home.c", "screens_modules.c", "screens_avatar2d.c", "screens_atelier.c", "screens_review.c", "screens_catalog.c", "anatomy.c", "avatar2d.c", "ref_style.c", "atelier.c", "fastgen.c", "menu.c", "menu_modules.c",
]
BUILD = os.path.join(ROOT, "build")
DIST = os.path.join(ROOT, "dist")


def paths(files: list[str]) -> list[str]:
    out = []
    for f in files:
        if os.path.isabs(f):
            p = f
        elif f.startswith("tests/"):
            p = os.path.join(ROOT, f)
        else:
            p = os.path.join(SRC, f)
        out.append(os.path.normpath(p))
    return out


def compile_(out: str, files: list[str], libs: list[str], console: bool = True,
             extra: list[str] | None = None) -> bool:
    os.makedirs(BUILD, exist_ok=True)
    cmd = [
        GCC, "-std=c11", "-O2", "-Wall", "-Wextra",
        "-Wno-unused-parameter", "-Wno-missing-field-initializers",
        "-Wno-format-truncation",
        "-I", SRC, *paths(files), "-o", out, *libs,
    ]
    if not console:
        cmd.append("-mwindows")
    if extra:
        cmd.extend(extra)
    print(">", os.path.basename(out))
    r = subprocess.run(cmd, cwd=ROOT)
    return r.returncode == 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tests", action="store_true")
    ap.add_argument("--app", action="store_true")
    ap.add_argument("--app-name", default="AvatarTrainingSuite.exe", help="nombre de salida de la app en dist (para compilar una copia si el exe está en uso)")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--avatar2d", action="store_true",
                    help="compila la lámina de muestra del avatar 2D")
    ap.add_argument("--avatar2d-v2", action="store_true",
                    help="compila la lámina del módulo anatómico nuevo")
    ap.add_argument("--avatar-render", action="store_true",
                    help="compila el renderizador BMP para ONNX")
    args = ap.parse_args()
    if not (args.tests or args.app or args.preview or args.selftest or
            args.avatar2d or args.avatar2d_v2 or args.avatar_render):
        args.tests = args.app = args.preview = True

    if not os.path.isfile(GCC):
        print(f"no se encuentra gcc en {GCC}", file=sys.stderr)
        return 1

    ok = True
    if args.app:
        exe = os.path.join(DIST, args.app_name)
        os.makedirs(DIST, exist_ok=True)
        assets_src = os.path.join(ROOT, "app", "src", "main", "assets")
        res_o = os.path.join(BUILD, "app_res.o")
        rc = os.path.join(assets_src, "app.rc")
        if os.path.isfile(WINDRES) and os.path.isfile(rc):
            r = subprocess.run([WINDRES, "-I", assets_src, rc, "-O", "coff",
                                "-o", res_o], cwd=ROOT)
            if r.returncode != 0:
                print("windres: no se pudo compilar app.rc")
        app_files = GUI_FILES + CORE_FILES
        if os.path.isfile(res_o):
            app_files.append(res_o)
        ok &= compile_(exe, app_files,
                       ["-lgdi32", "-lshell32", "-luser32", "-lole32",
                        "-lwindowscodecs", "-lcomdlg32", "-lm"],
                       console=False)
        assets = os.path.join(DIST, "assets")
        os.makedirs(assets, exist_ok=True)
        for name in ("font.bin", "referencia_demo.bmp", "estetica_perfil.txt",
                     "anatomia/humano_anime_esbelta.bmp",
                     "anatomia/humano_anime_natural.bmp",
                     "anatomia/humano_anime_curva.bmp",
                     "anatomia/humano_anime_muy_curva.bmp",
                     "anatomia/vrm_anime.bmp", "anatomia/vrm_comic.bmp",
                     "anatomia/vrm_anime_shape1.bmp",
                     "anatomia/vrm_anime_shape2.bmp",
                     "anatomia/vrm_anime_shape3.bmp",
                     "anatomia/vrm_anime_shape4.bmp",
                     "anatomia/vrm_comic_shape1.bmp",
                     "anatomia/vrm_comic_shape2.bmp",
                     "anatomia/vrm_comic_shape3.bmp",
                     "anatomia/vrm_comic_shape4.bmp",
                     "anatomia/vrm_anime_shape1_waist2.bmp",
                     "anatomia/vrm_anime_shape1_waist3.bmp",
                     "anatomia/vrm_anime_shape1_waist4.bmp",
                     "anatomia/vrm_anime_shape2_waist2.bmp",
                     "anatomia/vrm_anime_shape2_waist3.bmp",
                     "anatomia/vrm_anime_shape2_waist4.bmp",
                     "anatomia/vrm_anime_shape3_waist2.bmp",
                     "anatomia/vrm_anime_shape3_waist3.bmp",
                     "anatomia/vrm_anime_shape3_waist4.bmp",
                     "anatomia/vrm_anime_shape4_waist2.bmp",
                     "anatomia/vrm_anime_shape4_waist3.bmp",
                     "anatomia/vrm_anime_shape4_waist4.bmp",
                     "anatomia/vrm_comic_shape1_waist2.bmp",
                     "anatomia/vrm_comic_shape1_waist3.bmp",
                     "anatomia/vrm_comic_shape1_waist4.bmp",
                     "anatomia/vrm_comic_shape2_waist2.bmp",
                     "anatomia/vrm_comic_shape2_waist3.bmp",
                     "anatomia/vrm_comic_shape2_waist4.bmp",
                     "anatomia/vrm_comic_shape3_waist2.bmp",
                     "anatomia/vrm_comic_shape3_waist3.bmp",
                     "anatomia/vrm_comic_shape3_waist4.bmp",
                     "anatomia/vrm_comic_shape4_waist2.bmp",
                     "anatomia/vrm_comic_shape4_waist3.bmp",
                     "anatomia/vrm_comic_shape4_waist4.bmp",

                     "anatomia/look_elegante.bmp", "anatomia/look_casual.bmp",
                     "anatomia/look_fino.bmp", "anatomia/look_deportivo.bmp"):
            src = os.path.join(ROOT, "app", "src", "main", "assets", name)
            if os.path.isfile(src):
                dst = os.path.join(assets, name)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
        if os.path.isfile(exe):
            print(f"app: {exe} ({os.path.getsize(exe) / 1024:.0f} KiB)")

    if args.preview:
        exe = os.path.join(BUILD, "preview.exe")
        ok &= compile_(exe, PREVIEW_FILES + CORE_FILES, ["-lm", "-lmingwex"])
        if os.path.isfile(exe):
            print(f"preview: {exe}")

    if args.avatar2d:
        exe = os.path.join(BUILD, "avatar2d_preview.exe")
        ok &= compile_(exe,
                       ["tests/host/avatar2d_preview.c", "avatar2d.c", "ui.c",
                        "gfx_soft.c", "font.c", "image.c",
                        "tests/host/platform_host.c"], ["-lm"])
        if os.path.isfile(exe):
            print(f"avatar2d: {exe}")

    if args.avatar2d_v2:
        exe = os.path.join(BUILD, "avatar2d_v2_demo.exe")
        ok &= compile_(exe,
                       ["tests/host/avatar2d_v2_demo.c", "ui.c", "gfx_soft.c",
                        "font.c", "image.c", "tests/host/platform_host.c"],
                       ["-lm"])
        if os.path.isfile(exe):
            print(f"avatar2d-v2: {exe}")

    if args.avatar_render:
        exe = os.path.join(DIST, "avatar_render.exe")
        ok &= compile_(exe,
                       ["tests/host/avatar_render.c", "char.c", "method.c",
                        "figure.c", "ink.c", "fastgen.c", "ui.c", "gfx_soft.c",
                        "font.c", "image.c", "tests/host/platform_host.c"],
                       ["-lm"])
        if os.path.isfile(exe):
            print(f"avatar-render: {exe}")

    if args.selftest:
        exe = os.path.join(BUILD, "trazo_selftest.exe")
        ok &= compile_(exe, GUI_FILES + CORE_FILES,
                       ["-lgdi32", "-lshell32", "-luser32", "-lole32",
                        "-lwindowscodecs", "-lcomdlg32", "-lm"],
                       console=True)
        if os.path.isfile(exe):
            env = os.environ.copy()
            env["TRAZO_SELFTEST"] = "1"
            print("\n=== selftest (sin ventana) ===")
            try:
                r = subprocess.run([exe], cwd=ROOT, env=env, timeout=90)
                ok &= r.returncode == 0
            except subprocess.TimeoutExpired:
                print("selftest: TIMEOUT")
                ok = False

    if args.tests:
        t = os.path.join(BUILD, "test_core.exe")
        ok &= compile_(
            t,
            ["tests/host/test_core.c", "tests/host/platform_host.c",
             "char.c", "method.c", "export.c", "figure.c", "ink.c", "image.c",
             "photo.c", "pose_db.c", "tags.c", "ui.c", "font.c", "gfx_soft.c",
             "human3d.c", "avatar2d.c", "ref_style.c", "atelier.c", "fastgen.c"],
            ["-lm"], console=True,
        )
        if os.path.isfile(t):
            print(f"\n=== {os.path.basename(t)} ===")
            r = subprocess.run([t], cwd=ROOT)
            ok &= r.returncode == 0

    print("\nOK" if ok else "\nCON ERRORES")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
