#!/usr/bin/env python3
"""Ensambla prompts.html (biblioteca de prompts para ILEX, un solo archivo) a partir de src/prompts/.

- prompts/template.html     marcado, estilos y lógica
- prompts/libreria/*.js     prompts, un archivo por bloque (los mismos que alimentan el generador)
- prompts/rondas.js         ejercicio por rondas
- prompts/assets/           tipografías y logos, se incrustan en base64

El resultado es ASCII puro: fuera de <script> los caracteres no ASCII van como entidades HTML y dentro
de <script> como \\uXXXX. Uso:  python3 src/build_prompts.py
"""
import base64, json, pathlib, re, subprocess, sys

SRC = pathlib.Path(__file__).resolve().parent / "prompts"
OUT = SRC.parent.parent / "prompts.html"
AREAS = ["litigio", "justicia", "territorio", "desc", "datos", "comunicacion", "gestion"]

def b64(p):
    return base64.b64encode(p.read_bytes()).decode("ascii")

def font_css():
    faces = [("IBM Plex Mono", 400, "ibmplexmono-400.woff2"), ("IBM Plex Mono", 500, "ibmplexmono-500.woff2"),
             ("Inter", 400, "inter-400.woff2"), ("Inter", 500, "inter-500.woff2"), ("Inter", 600, "inter-600.woff2")]
    return "\n".join("@font-face{font-family:'%s';font-style:normal;font-weight:%d;font-display:swap;"
                     "src:url(data:font/woff2;base64,%s) format('woff2');}" % (f, w, b64(SRC / "assets" / n)) for f, w, n in faces)

def prompts_js():
    cuerpo = ",\n".join(p.read_text(encoding="utf-8").strip().rstrip(",") for p in sorted((SRC / "libreria").glob("*.js")))
    r = subprocess.run(["node", "-e", "process.stdout.write(JSON.stringify(eval('['+require('fs').readFileSync(0,'utf8')+']')))"],
                       input=cuerpo, capture_output=True, text=True, check=True)
    items = json.loads(r.stdout)
    for p in items:
        for k in ("a", "s", "t", "r", "c", "i"):
            if not p.get(k, "").strip():
                sys.exit(f"prompt sin {k}: {p.get('t')}")
        if p["a"] not in AREAS:
            sys.exit(f"area desconocida {p['a']}")
    items.sort(key=lambda p: AREAS.index(p["a"]))  # estable: conserva el orden dentro de cada área
    return ",\n".join(json.dumps(p, ensure_ascii=False) for p in items), len(items)

def esc_html(s):
    return "".join(c if ord(c) < 128 else "&#%d;" % ord(c) for c in s)

def esc_js(s):
    out = []
    for c in s:
        o = ord(c)
        if o < 128: out.append(c)
        elif o <= 0xFFFF: out.append("\\u%04x" % o)
        else:
            o -= 0x10000
            out.append("\\u%04x\\u%04x" % (0xD800 + (o >> 10), 0xDC00 + (o & 0x3FF)))
    return "".join(out)

def asciify(html):
    out, pos = [], 0
    for m in re.finditer(r"<script\b[^>]*>.*?</script>", html, flags=re.S):
        out.append(esc_html(html[pos:m.start()])); out.append(esc_js(m.group(0))); pos = m.end()
    out.append(esc_html(html[pos:]))
    return "".join(out)

def main():
    logo = SRC / "assets" / "externado.svg"
    verde = "data:image/svg+xml;base64," + base64.b64encode(logo.read_text(encoding="utf-8").replace("#FFFFFF", "#00522C").encode()).decode()
    prompts, n = prompts_js()
    html = ((SRC / "template.html").read_text(encoding="utf-8")
            .replace("{{FONT_CSS}}", font_css())
            .replace("{{LOGO_PNG}}", "data:image/png;base64," + b64(SRC / "assets" / "nextleap-mark.png"))
            .replace("{{EXT_GREEN}}", verde)
            .replace("{{PROMPTS}}", prompts)
            .replace("{{RONDAS}}", (SRC / "rondas.js").read_text(encoding="utf-8").strip()))
    left = re.findall(r"\{\{[A-Z_]+\}\}", html)
    if left: sys.exit(f"placeholders sin resolver: {left}")
    html = asciify(html)
    assert all(ord(c) < 128 for c in html)
    OUT.write_text(html, encoding="ascii")
    print(f"ok: {OUT} ({OUT.stat().st_size:,} bytes, {n} prompts)")

if __name__ == "__main__":
    main()
