#!/usr/bin/env python3
"""Exporta las dos presentaciones a PDF con Chrome (macOS). Uso: python3 src/pdf.py

Chrome en modo headless escribe el archivo pero no siempre se cierra, por eso se detiene aqui.
"""
import os, pathlib, shutil, signal, subprocess, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PDFS = [("introduccion-ia.html", "ILEX 1 - Introduccion a la IA.pdf"),
        ("juez-hercules.html", "ILEX 2 - El juez Hercules y la IA.pdf"),
        ("reglas-escritura.html", "ILEX 3 - Reglas de escritura.pdf"),
        ("gemini-workspace.html", "ILEX 4 - Gemini en el trabajo diario.pdf")]

for html, name in PDFS:
    out = ROOT / name
    out.unlink(missing_ok=True)
    profile = tempfile.mkdtemp()
    p = subprocess.Popen(
        [CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--user-data-dir=" + profile,
         "--virtual-time-budget=8000", "--print-to-pdf=" + str(out), (ROOT / html).as_uri()],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    size = -1
    for _ in range(90):
        time.sleep(1)
        now = out.stat().st_size if out.exists() else 0
        if now and now == size:
            break
        size = now
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    p.wait()
    shutil.rmtree(profile, ignore_errors=True)
    print(name, "OK" if out.exists() else "FALLO")
