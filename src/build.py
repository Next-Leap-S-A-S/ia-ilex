#!/usr/bin/env python3
"""Ensambla las presentaciones (un archivo cada una, funcionan sin conexion) a partir de src/.

Uso:  python3 src/build.py
"""
import base64, itertools, pathlib, re

SRC = pathlib.Path(__file__).resolve().parent
A = SRC / "assets"
MIME = {".jpg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml", ".woff2": "font/woff2"}

def uri(path, data=None):
    data = path.read_bytes() if data is None else data
    return "data:%s;base64,%s" % (MIME[path.suffix], base64.b64encode(data).decode("ascii"))

fonts = "".join(
    "@font-face{font-family:'%s';font-weight:%s;src:url(%s) format('woff2')}\n" % (fam, w, uri(A / fn))
    for fam, w, fn in [("Inter", "300 600", "inter-400.woff2"),
                       ("IBM Plex Mono", "400", "ibmplexmono-400.woff2"),
                       ("IBM Plex Mono", "500", "ibmplexmono-500.woff2")])

# El logo del Externado viene en blanco. En fondos claros se pinta de verde.
logo = A / "externado.svg"
blanco = uri(logo)
verde = uri(logo, logo.read_text(encoding="utf-8").replace("#FFFFFF", "#00522C").encode("utf-8"))

band = ('<div class="band"><img src="%s" alt="Universidad Externado de Colombia">'
        '<span><b>Departamento de Propiedad Intelectual</b>Universidad Externado de Colombia</span></div>') % blanco
power = '<div class="power">Powered by<img src="%s" alt=""><b>Next Leap</b></div>' % uri(A / "nextleap-mark.png")

DECKS = [("intro.html", "introduccion-ia.html", "Introducción a la inteligencia artificial | ILEX"),
         ("hercules.html", "juez-hercules.html", "El juez Hércules y la inteligencia artificial | ILEX"),
         ("reglas.html", "reglas-escritura.html", "Reglas de escritura | ILEX"),
         ("gemini.html", "gemini-workspace.html", "Gemini en el trabajo diario de ILEX | ILEX")]

for fuente, destino, titulo in DECKS:
    slides = (SRC / fuente).read_text(encoding="utf-8")
    numero = itertools.count(1)

    def decorar(m):
        cls, body = m.group(1), m.group(2)
        n = next(numero)
        if "cover" in cls.split():
            extra = band + power
        else:
            logo_pie = blanco if {"green", "game"} & set(cls.split()) else verde
            extra = ('<div class="foot"><img src="%s" alt="Externado">'
                     '<span>ILEX Acción Jurídica · %02d</span></div>') % (logo_pie, n)
        return '<section class="%s">%s\n%s\n</section>' % (cls, body, extra)

    slides = re.sub(r'<section class="([^"]*)">(.*?)\n</section>', decorar, slides, flags=re.S)
    slides = re.sub(r"assets/([\w.-]+)", lambda m: uri(A / m.group(1)), slides)

    html = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title>
<style>
%s%s
%s</style>
</head>
<body>
<div id="progress"></div>
<div id="counter"></div>
<main id="stage">
%s
</main>
<script>
%s</script>
</body>
</html>
""" % (titulo, fonts, (SRC / "deck.css").read_text(), (SRC / "tema.css").read_text(), slides,
           (SRC / "deck.js").read_text())

    out = SRC.parent / destino
    out.write_text(html, encoding="utf-8")
    print(out, next(numero) - 1, "laminas", out.stat().st_size // 1024, "KB")

# Taller de flujos (pagina interactiva)
taller = (SRC / "flujos.html").read_text(encoding="utf-8")
for marca, valor in [("FONTS", fonts), ("EXTERNADO", blanco), ("ILEX", uri(A / "logo_ilex.svg")),
                     ("NEXTLEAP", uri(A / "nextleap-mark.png"))]:
    taller = taller.replace("{{%s}}" % marca, valor)
(SRC.parent / "taller-flujos.html").write_text(taller, encoding="utf-8")
print(SRC.parent / "taller-flujos.html")

# Portada que enlaza las presentaciones
hub = (SRC / "hub.html").read_text(encoding="utf-8")
for marca, valor in [("FONTS", fonts), ("EXTERNADO", blanco), ("ILEX", uri(A / "logo_ilex.svg")),
                     ("NEXTLEAP", uri(A / "nextleap-mark.png")), ("QR", uri(A / "qr-portada.png"))]:
    hub = hub.replace("{{%s}}" % marca, valor)
(SRC.parent / "index.html").write_text(hub, encoding="utf-8")
print(SRC.parent / "index.html")
