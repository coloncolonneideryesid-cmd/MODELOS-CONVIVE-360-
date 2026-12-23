# -*- coding: utf-8 -*-
"""Portal CONVIVE 360° r2 · Contenido.
Convierte el documento madre v2.0 (lista de bloques) en HTML y reúne los datos de programas, equipos y biblioteca.
Aquí no hay diseño de páginas: eso está en paginas.py."""
import html
import json
import pathlib
import re
import sys

from PIL import Image

AQ = pathlib.Path(__file__).resolve().parent
SC = AQ.parent                                    # carpeta scripts
RAIZ = SC.parent
SAL = RAIZ / "03_correcciones/C-15/portal_r2"     # salida
IMGD = RAIZ / "03_correcciones/C-14/v2_diseno/imagenes"
(SAL / "img").mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(SC))

# Datos ya revisados de la maqueta r1: programas, equipos, biblioteca, enlaces, iconos e ilustraciones.
_d = {"__file__": str(SC / "WEBS_maqueta.py")}
exec((SC / "WEBS_maqueta.py").read_text(encoding="utf8").split("# ───────── buscador, marco y salida")[0], _d)
COL, SUA, ROM, ETA, EIC, HACE = (_d[k] for k in "COL SUA ROM ETA EIC HACE".split())
COL[1], COL[2], COL[3], COL[7] = "#B8480B", "#1D7283", "#2A7549", "#4F6C8A"   # mismos tonos, algo más oscuros para cumplir contraste AA
PROG, FO, EQ, EC, BI, AP, DIA, KP = (_d[k] for k in "PROG FO EQ EC BI AP DIA KP".split())
GH, DE, I, DR, bu, escena, personas = (_d[k] for k in "GH DE I DR bu escena personas".split())
PET = "#003049"

import DMV_contenido_final as K
B = K.B


# ───────── imágenes
def imagen(nombre, ruta=None, ancho=1500):
    """Guarda la imagen en img/ como WebP (una sola vez) y devuelve su dirección y tamaño."""
    d = SAL / "img" / f"{nombre}.webp"
    if not d.exists():
        r = ruta or IMGD / f"g_{nombre}.png"
        if not r.exists(): r = next(x for x in IMGD.iterdir() if x.stem == nombre)
        im = Image.open(r).convert("RGB")
        if im.width > ancho: im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
        im.save(d, "WEBP", quality=80, method=6)
    return f"img/{nombre}.webp", Image.open(d).size


# ───────── texto
def tx(s):
    """Marcas del documento madre (**negrita**, *cursiva*, `código`, enlaces) → HTML."""
    s = str(s).replace("Este documento madre lo explica", "Este portal lo explica").replace("de este documento", "del modelo")
    s = s.replace("X(95)00023-X", "X(96)00023-X")      # DOI de Ostrom (1996), corregido
    s = html.escape(s, quote=False)
    s = re.sub(r"(https?://[^\s<]+?)(?=[.,]?(?:\s|$))", lambda m: "\x01" + m.group(1).replace("*", "\x02") + "\x01", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s); s = re.sub(r"`(.+?)`", r"<code>\1</code>", s); s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
    return re.sub("\x01(.+?)\x01", lambda m: f'<a href="{m.group(1)}" target="_blank" rel="noopener">{m.group(1)}</a>', s).replace("\x02", "*")


def pl(s): return re.sub(r"[*`]", "", str(s))
def may(s): return re.sub(r"^(\W*)(\w)", lambda m: m.group(1) + m.group(2).upper(), s, count=1)
def fuente(s): return f'<span class="fuente">{tx("Fuente: " + s)}</span>' if s else ""


# ───────── estado de cada información
ESTADO = {"real": ("SealCheck", "Dato real"), "metodo": ("Ruler", "Metodológico"), "hist": ("Archive", "Histórico"),
          "pend": ("Hourglass", "Pendiente"), "prueba": ("Wrench", "Prueba")}
def est(k, t=None): return f'<span class="est {k}">{I(ESTADO[k][0], "currentColor", 16)}{t or ESTADO[k][1]}</span>'


# ───────── bloques → HTML
INDICE = []       # buscador: [título, ruta, detalle]


def panel(b):
    claro = len(b) > 3 and b[3] == "crema"; c = b[2]; t = re.sub(r"^\d+\.\d+\. ", "", b[1] or "")
    if not isinstance(c, list): z = f"<p>{tx(c)}</p>"
    else:
        ms = [re.match(r"\*\*([^*]+):\*\*\s*(.*)", x, re.S) for x in c]
        if claro and any(ms): z = "<dl>" + "".join(f"<div><dt>{tx(m.group(1)) if m else ''}</dt><dd>{tx(may(m.group(2)) if m else x)}</dd></div>" for m, x in zip(ms, c)) + "</dl>"
        else: g = "ol" if claro else "ul"; z = f"<{g}>" + "".join(f"<li>{tx(x)}</li>" for x in c) + f"</{g}>"
    return f'<div class="pan{"" if claro else " osc"}">{f"<b>{tx(t)}</b>" if t else ""}{z}</div>'


def figura(b):
    d, (w, h) = imagen(b[1]); a = html.escape(pl(b[4]))
    return (f'<figure><figcaption>{tx(b[4].replace("*", ""))}</figcaption><button type="button" data-z aria-label="Ampliar: {a}">'
            f'<img src="{d}" width="{w}" height="{h}" alt="{a}" loading="lazy"></button>{fuente(b[5] if len(b) > 5 else None)}</figure>')


def tabla(b, quitar=None):
    enc, fil = b[2], b[3]
    if quitar is not None: enc = enc[:quitar] + enc[quitar + 1:]; fil = [f[:quitar] + f[quitar + 1:] for f in fil]
    return (f'<figure class="dt"><figcaption>{tx(b[1].replace("*", ""))}</figcaption><div class="tw" tabindex="0" role="group" aria-label="{html.escape(pl(b[1]))}"><table style="min-width:{max(300, 150 * len(enc))}px"><thead><tr>'
            + "".join(f'<th scope="col">{tx(x)}</th>' for x in enc) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{tx(x)}</td>" for x in f) + "</tr>" for f in fil) + f"</tbody></table></div>{fuente(b[5] if len(b) > 5 else None)}</figure>")


def estado_k(base):
    """Estado de un indicador según su línea base."""
    if base.startswith("Sin datos"): return "sin", "pend", "Sin datos aún"
    if "2027" in base: return "2027", "pend", "Se mide desde 2027"
    if base.startswith("Se mide"): return "dic", "pend", "En medición"
    return "real", "real", "Con línea base"


TIPO = {"Gestión": "#50698A", "Producto": "#003049", "Resultado": "#B5480C", "Efectividad": "#27834A"}


def ficha(b, clave):
    _, num, nom, tipo, et, pre, cal, lec, fte, des, base, meta = b
    f, e, t = estado_k(base)
    if num == 46: f, e, t, base = "int", "pend", "Uso interno", "Dato de gestión interna"
    mt = "Propuesta, pendiente de aval de la gerencia" if "falta aval" in meta else meta
    corto = re.split(r"[;(]", base)[0].strip() if f == "real" else ""
    INDICE.append([f"K{num} {pl(nom)}", f"#{clave}/k{num}", pl(pre)])
    return (f'<details class="kf" id="{clave}--k{num}" data-f="{f}" style="--k:{TIPO[tipo]}"><summary><b class="kn">K{num}</b><span class="kt"><b>{tx(nom)}</b>{tx(pre)}</span><span class="kv">{corto}</span>{est(e, t)}</summary>'
            f'<dl><div><dt>Cálculo</dt><dd>{tx(cal)}</dd></div><div><dt>Cómo se lee</dt><dd>{tx(lec)}</dd></div><div><dt>Línea base</dt><dd>{tx(base)}</dd></div><div><dt>Meta</dt><dd>{tx(mt)}</dd></div>'
            f'<div><dt>Fuente</dt><dd>{tx(fte)}</dd></div><div><dt>Se desagrega por</dt><dd>{tx(des)}</dd></div><div><dt>Tipo y etapa</dt><dd>{tipo}, etapa {et}</dd></div></dl></details>')


def bloque(b, clave):
    k = b[0]
    if k in ("h3", "circulo"): return f"<h4>{tx(b[1])}</h4>"
    if k == "p": return f"<p>{tx(b[1])}</p>"
    if k == "destacado": return f'<p class="des">{tx(b[1].replace("*", ""))}</p>'
    if k in ("ul", "ol"): return f'<{k} class="lt">' + "".join(f"<li>{tx(x)}</li>" for x in b[1]) + f"</{k}>"
    if k == "panel": return panel(b)
    if k == "img": return figura(b)
    if k == "tabla": return tabla(b)
    if k == "ficha": return ficha(b, clave)
    if k == "etapas": return '<div class="pan"><b>Las ocho etapas</b><p>Cada etapa tiene su página con objetivo, procedimiento, herramientas y productos.</p><a class="b" href="#funciona">Ver cómo funciona</a></div>'
    if k == "refs": return '<ul class="refs">' + "".join(f"<li>{tx(x)}</li>" for x in b[1]) + "</ul>"
    if k in ("cols", "salto", "pagina_foto", "h1", "toc", "portada"): return ""
    raise ValueError(k)


def secciones(clave, titulo, ini, fin, fuera=lambda i, b: False):
    """Parte un rango de bloques en secciones: [número, título, ancla, html, es_apertura, bajada]."""
    R = [["", "", "inicio", "", False, ""]]
    for i in range(ini, fin):
        b = B[i]
        if fuera(i, b): continue
        if b[0] in ("h2", "apertura"):
            t = b[1] if b[0] == "h2" else b[2]
            m = re.match(r"(\d+(?:\.\d+)?)\.\s+(.*)", t); num, t2 = m.groups() if m else ("", t)
            a = num.replace(".", "-") or f"s{len(R)}"
            R.append([num, t2, a, "", b[0] == "apertura", b[3] if b[0] == "apertura" else ""])
            INDICE.append([pl(t2), f"#{clave}/{a}", titulo])
        else: R[-1][3] += bloque(b, clave)
    return R


# ───────── ubicaciones dentro del documento madre
AP_ = {b[1]: i for i, b in enumerate(B) if b[0] == "pagina_foto"}
ANX = {b[1]: i for i, b in enumerate(B) if b[0] == "apertura"}
NOM = next(b for b in B if b[0] == "etapas")[2]
CLE = ["alcaldia", "analisis", "programacion", "intervencion", "seguimiento", "evaluacion", "educacion", "capacidades"]
IREF = next(i for i, b in enumerate(B) if b[0] == "h1" and b[1] == "Referencias")
ILEE = next(i for i, b in enumerate(B) if b[0] == "h2" and b[1].startswith("Cómo leer"))
IMET = next(i for i, b in enumerate(B) if b[0] == "h2" and b[1] == "4. Metas y línea base")
def sig(i): return min(x for x in list(AP_.values()) + [ANX["ANEXO A"]] if x > i)
def tras(p, ini=0): return next(i for i, b in enumerate(B) if i >= ini and p(b))


# ───────── mapa de localidades (tasas por 100.000 habitantes, enero-octubre de 2026)
def mapa():
    an = RAIZ / "03_correcciones/C-14/v2_diseno/analisis_diagnostico"
    svg = json.loads((an / "mapas.json").read_text(encoding="utf8"))["terr_svg"]
    T = json.loads((an / "tasas.json").read_text(encoding="utf8"))["tasas"]
    P = re.findall(r'<path d="([^"]+)"', svg)
    N = [(float(x), float(y), int(t)) for x, y, t in re.findall(r'<text x="([\d.]+)" y="([\d.]+)"[^>]*>(\d+)</text>', svg)]

    def dentro(x, y, d):
        r = False
        for an_ in re.split("Z", d):
            q = [tuple(map(float, p.split(","))) for p in re.findall(r"-?[\d.]+,-?[\d.]+", an_)]
            for (x1, y1), (x2, y2) in zip(q, q[1:] + q[:1]):
                if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: r = not r
        return r
    R = {}
    for x, y, n in N:
        for d in P:
            if dentro(x, y - 4, d): R[n] = d
    assert sorted(R) == list(range(1, 20)), sorted(R)
    filas = {int(t[0]): dict(n=t[1].replace("Bolivar", "Bolívar"), v=t[3:]) for t in T if int(t[0]) <= 19}
    return re.search(r'viewBox="([^"]+)"', svg).group(1), R, filas
