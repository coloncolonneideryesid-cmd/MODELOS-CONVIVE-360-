# -*- coding: utf-8 -*-
"""Portal CONVIVE 360° r2 · Arma el sitio.
Salida (03_correcciones/C-15/portal_r2):
  index.html + funcionarios.html + css/ + js/ + img/      → proyecto para publicar
  un_archivo/PORTAL_CONVIVE360_r2.html y un_archivo/funcionarios.html  → copias sueltas para revisar
Uso: python -X utf8 scripts/portal_r2/construir.py"""
import base64
import shutil

from paginas import *

LOGO = ('<svg viewBox="0 0 34 34" width="32" height="32" aria-hidden="true"><g fill="none" stroke-width="5">'
        + "".join(f'<circle cx="17" cy="17" r="13" stroke="{COL[j]}" stroke-dasharray="9.6 72.1" stroke-dashoffset="{-j * 11.67:.2f}" transform="rotate(-90 17 17)"/>' for j in range(7)) + "</g></svg>")
MARCA = f'{LOGO}<span>CONVIVE <b>360°</b></span>'


def menu():
    h = ""
    for k, n, d, H in MODULOS:
        sub = "".join(f'<a href="#{a}">{b}</a>' for a, b, _ in H)
        h += f'<div class="mn"><button type="button" data-m="{k}" aria-expanded="false" aria-controls="s-{k}">{n}</button><div class="sub" id="s-{k}"><a class="hub" href="#{k}">{n}: ver todo</a>{sub}</div></div>'
    return h


def pie(base=""):
    mods = "".join(f'<li><a href="{base}#{m[0]}">{m[1]}</a></li>' for m in MODULOS)
    return f'''<footer><div class="an"><div class="ft"><div><a class="marca" href="{base}#inicio"><span>CONVIVE <b>360°</b></span></a><p>Modelo para la gestión de la seguridad y la convivencia.</p><p>Gerencia Camina Segura<br>Alcaldía Local de San Cristóbal, Bogotá</p></div>
<div><h2>Portal</h2><ul>{mods}</ul></div><div><h2>Consultas</h2><ul><li><a href="{base}#biblioteca">Biblioteca</a></li><li><a href="{base}#glosario">Glosario</a></li><li><a href="{base}#referencias">Referencias</a></li><li><a href="{base}#herramientas">Herramientas operativas</a></li></ul></div>
<div><h2>Emergencias y datos personales</h2><p>Emergencias: <b>Línea 123</b>.</p><p>Este portal no solicita ni publica datos personales (Ley 1581 de 2012).</p></div></div>
<p class="cre">Contenido: documento madre CONVIVE 360°, versión 2.0. Ilustraciones: pch.vector, johnstocker y Magnific.</p></div></footer>'''


ZOOM = '<dialog id="zo" aria-label="Imagen ampliada"><form method="dialog"><b></b><button class="ln">Cerrar</button></form><div></div></dialog>'
def cabeza(t, d): return f'<!DOCTYPE html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n<meta name="robots" content="noindex,nofollow">\n<title>{t}</title>\n<meta name="description" content="{d}">\n<link rel="stylesheet" href="css/portal.css">\n</head>\n'


PADRE = {h[0]: m[0] for m in MODULOS for h in m[3]}
DATOS_JS = f'window.CV={{etapas:{ETJ},mapa:{MAPAJ},indice:{json.dumps(INDICE, ensure_ascii=False)},padre:{json.dumps(PADRE)}}};'
arts = "\n".join(f'<article id="p-{k}" class="pagina"{"" if k == "inicio" else " hidden"}>{v[2]}</article>' for k, v in sorted(PG.items(), key=lambda x: x[0] != "inicio"))
INDEX = cabeza("CONVIVE 360°", "Modelo para la gestión de la seguridad y la convivencia territorial.") + f'''<body>
<a class="salto" href="#contenido">Saltar al contenido</a>
<header class="top"><div class="an"><a class="marca" href="#inicio" aria-label="CONVIVE 360°, inicio">{MARCA}</a><button type="button" id="hm" aria-expanded="false" aria-controls="nav">Menú</button>
<nav id="nav" aria-label="Principal">{menu()}</nav><button type="button" class="ic" data-buscar aria-label="Buscar en el portal">{I("MagnifyingGlass", PET, 24)}</button><a class="b sec2" href="#herramientas">Funcionarios</a></div></header>
<main id="contenido" tabindex="-1">
{arts}
</main>
{pie()}
<dialog id="bq" aria-label="Buscar en el portal"><form method="dialog"><label for="q" class="sr">Qué busca</label><input id="q" type="search" placeholder="Qué busca" autocomplete="off"><button class="ln">Cerrar</button></form><ul id="rs"></ul></dialog>
{ZOOM}
<script src="js/datos.js"></script>
<script src="js/portal.js"></script>
</body>
</html>
'''
ZF = cabeza("Zona de funcionarios · CONVIVE 360°", "Herramientas operativas. Uso interno.") + f'''<body>
<div class="avp">Uso interno. Esta página todavía no tiene control de acceso: no la publique hasta instalar el ingreso con código.</div>
<header class="top"><div class="an"><a class="marca" href="index.html">{MARCA}</a><a class="b sec2" href="index.html">Volver al portal</a></div></header>
<main id="contenido">{FUNC}</main>
{pie("index.html")}
{ZOOM}
<script src="js/portal.js"></script>
</body>
</html>
'''

for d in ("css", "js", "un_archivo"): (SAL / d).mkdir(exist_ok=True)
shutil.copy(AQ / "portal.css", SAL / "css/portal.css"); shutil.copy(AQ / "portal.js", SAL / "js/portal.js")
(SAL / "js/datos.js").write_text(DATOS_JS, encoding="utf8")
(SAL / "index.html").write_text(INDEX, encoding="utf8"); (SAL / "funcionarios.html").write_text(ZF, encoding="utf8")


def suelto(h, nombre):
    """Versión en un solo archivo: estilos, guion e imágenes por dentro."""
    css, js = (AQ / "portal.css").read_text(encoding="utf8"), (AQ / "portal.js").read_text(encoding="utf8")
    h = h.replace('<link rel="stylesheet" href="css/portal.css">', f"<style>{css}</style>").replace('<script src="js/datos.js"></script>', f"<script>{DATOS_JS}</script>").replace('<script src="js/portal.js"></script>', f"<script>{js}</script>")
    h = re.sub(r'"(img/[\w-]+\.webp)"', lambda m: '"data:image/webp;base64,' + base64.b64encode((SAL / m.group(1)).read_bytes()).decode() + '"', h).replace("index.html", "PORTAL_CONVIVE360_r2.html")
    (SAL / "un_archivo" / nombre).write_text(h, encoding="utf8"); return len(h) // 1024


usadas = set(re.findall(r"img/([\w-]+\.webp)", INDEX + ZF))
print(len(PG), "páginas ·", len(INDICE), "entradas del buscador ·", len(usadas), "imágenes · index", len(INDEX) // 1024, "KB")
print("un archivo:", suelto(INDEX, "PORTAL_CONVIVE360_r2.html"), "KB ·", suelto(ZF, "funcionarios.html"), "KB · sin usar:", sorted({x.name for x in (SAL / "img").iterdir() if x.suffix == ".webp"} - usadas))
