#!/usr/bin/env python3
"""Abre el visor local de pose07 de forma robusta en el navegador predeterminado."""
import os,webbrowser
from pathlib import Path
p=Path(__file__).resolve().parent.parent/"docs/review/pose07/index.html"
if not p.exists(): raise SystemExit("visor ausente")
if hasattr(os,"startfile"): os.startfile(str(p))
else: webbrowser.open(p.as_uri())
