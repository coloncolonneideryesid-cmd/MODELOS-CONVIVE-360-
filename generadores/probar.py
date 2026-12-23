# -*- coding: utf-8 -*-
"""Portal CONVIVE 360° r2 · Pruebas automáticas (Playwright con Edge). Guarda pruebas.json y, con --fotos DIR, capturas."""
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

SAL = Path(__file__).resolve().parents[2] / "03_correcciones/C-15/portal_r2"
FOT = Path(sys.argv[sys.argv.index("--fotos") + 1]) if "--fotos" in sys.argv else None
RES, ERR = [], []
def ok(n, v, d=""): RES.append([n, "Pasa" if v else "FALLA", str(d)]); print("OK   " if v else "FALLA", n, d)


ENLACES = """() => { const ids = new Set([...document.querySelectorAll('[id]')].map(e => e.id)), pag = document.querySelector('.pagina'), mal = []; let n = 0;
 for (const a of document.querySelectorAll('a[href^="#"]')) { n++; const h = a.getAttribute('href').slice(1); if (h === 'contenido') continue; const [k, s] = h.split('/');
  if (pag ? !ids.has('p-' + k) || (s && !ids.has(k + '--' + s)) : !ids.has(h)) mal.push(h); } return [n, mal]; }"""
DOBLES = "() => { const v = {}; document.querySelectorAll('[id]').forEach(e => v[e.id] = (v[e.id] || 0) + 1); return Object.keys(v).filter(k => v[k] > 1); }"
DESB = "() => { const w = document.documentElement.clientWidth; return document.documentElement.scrollWidth > w ? [...document.querySelectorAll('main *, header *, footer *')].filter(e => e.offsetParent && e.getBoundingClientRect().right > w + 1 && !e.closest('.tw,.tira')).slice(0, 4).map(e => e.tagName + '.' + e.className) .concat(document.documentElement.scrollWidth) : 0; }"
CORTE = """() => [...document.querySelectorAll('.pagina:not([hidden]) :is(b,span,p,a,button,dd,dt,td,th,h1,h2,h3)')].filter(e => e.offsetParent && !e.closest('.sr,svg,.tw') && !e.classList.contains('sr') && e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).display !== 'inline' && e.clientWidth).slice(0, 4).map(e => e.tagName + ':' + e.textContent.slice(0, 40))"""
CONTR = """() => { const lum = c => { const v = c.map(x => { x /= 255; return x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
 const col = s => { const m = s.match(/[\\d.]+/g).map(Number); return m.length > 3 && m[3] < .99 ? null : m.slice(0, 3); }, mal = {};
 for (const e of document.querySelectorAll('.pagina:not([hidden]) *, header.top *, footer *')) { if (e.closest('svg') || !e.offsetParent || ![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
  let f = e.closest('.centro') ? [255, 255, 255] : null, g = e; while (g && !f) { const b = getComputedStyle(g); if (b.backgroundImage !== 'none') f = [11, 74, 107]; else f = col(b.backgroundColor); g = g.parentElement; } f = f || [255, 255, 255];
  const s = getComputedStyle(e), t = col(s.color); if (!t) continue; const a = lum(t), b = lum(f), r = (Math.max(a, b) + .05) / (Math.min(a, b) + .05), px = parseFloat(s.fontSize), gr = px >= 24 || (px >= 18.6 && +s.fontWeight >= 700);
  if (r < (gr ? 3 : 4.5)) mal[e.tagName + '.' + e.className + ' ' + s.color + '/' + f] = r.toFixed(2); } return mal; }"""

with sync_playwright() as p:
    nv = p.chromium.launch(channel="msedge")
    def abrir(arch, w, h):
        pg = nv.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce").new_page()
        pg.on("pageerror", lambda e: ERR.append(f"{arch} {w}: {e}")); pg.on("requestfailed", lambda r: ERR.append("no cargó " + r.url[:90]) if r.url.startswith("file") else None)
        pg.goto((SAL / arch).as_uri()); return pg
    def foto(pg, n):
        if not FOT: return
        pg.evaluate("async () => { const v = [...document.images].filter(i => i.offsetParent); v.forEach(i => i.loading = 'eager'); await Promise.all(v.map(i => i.decode().catch(() => 0))); }")
        FOT.mkdir(parents=True, exist_ok=True); pg.screenshot(path=str(FOT / (n + ".png")), full_page=True)

    externos = set()
    for arch in ("index.html", "un_archivo/PORTAL_CONVIVE360_r2.html"):
        pg = abrir(arch, 1366, 800); n, mal = pg.evaluate(ENLACES); corto = "carpeta" if arch[0] == "i" else "un solo archivo"
        ok(f"Enlaces internos ({corto})", not mal, f"{n} revisados {mal[:5]}"); ok(f"Identificadores sin repetir ({corto})", not (d := pg.evaluate(DOBLES)), d)
        rotas = pg.evaluate("async () => { const v = [...document.images]; v.forEach(i => i.loading = 'eager'); const r = await Promise.all(v.map(i => i.decode().then(() => 0, () => i.src.slice(0, 80)))); return [v.length, r.filter(Boolean)]; }")
        ok(f"Imágenes cargan ({corto})", not rotas[1], f"{rotas[0]} revisadas {rotas[1][:3]}")
        externos |= set(pg.evaluate("() => [...document.querySelectorAll('a[href^=http]')].map(a => a.href)"))
    ids = pg.evaluate("() => [...document.querySelectorAll('.pagina')].map(p => p.id.slice(2))"); ok("Páginas del portal", len(ids) == 32, len(ids))
    ok("Índice del buscador apunta a destinos que existen", not (m := pg.evaluate("() => CV.indice.filter(x => x[1][0] === '#').filter(x => { const [k, s] = x[1].slice(1).split('/'); return !document.getElementById('p-' + k) || (s && !document.getElementById(k + '--' + s)); }).map(x => x[1])")), m[:4])

    for w, h in ((1366, 800), (1024, 768), (768, 1024), (390, 844)):
        pg = abrir("index.html", w, h); des, cor, con = {}, {}, {}
        for k in ids:
            pg.evaluate(f"location.hash = '{k}'"); pg.wait_for_timeout(60)
            if pg.evaluate("document.querySelector('.pagina:not([hidden])').id") != "p-" + k: des[k] = "no abre"
            foto(pg, f"{w}_{k}") if w in (1366, 390, 768) else None
            pg.evaluate("document.querySelectorAll('.pagina:not([hidden]) details').forEach(d => d.open = true)")
            if d := pg.evaluate(DESB): des[k] = d
            if c := pg.evaluate(CORTE): cor[k] = c
            if w == 1366 and (c := pg.evaluate(CONTR)): con[k] = c
        ok(f"Sin desborde horizontal a {w} px", not des, f"32 páginas {des}"); ok(f"Textos sin recorte a {w} px", not cor, cor)
        if w == 1366: ok("Contraste de texto (WCAG AA)", not con, con)

    # ── Interacción en escritorio
    pg = abrir("index.html", 1366, 800); vis = lambda s: pg.locator(s).first.is_visible(); ruta = lambda: pg.evaluate("location.hash")
    for m in ("modelo", "funciona", "informacion", "gestion", "conocimiento"):
        pg.click(f".mn button[data-m={m}]"); a = vis(f"#s-{m}"); L = pg.locator(f"#s-{m} a"); n = L.count(); r = L.nth(n - 1).bounding_box(); L.nth(n - 1).click(); pg.wait_for_timeout(50)
        ok(f"Menú «{m}» abre, navega y se cierra", a and not vis(f"#s-{m}") and r["x"] + r["width"] <= 1366 and r["y"] + r["height"] <= 800, f"{n} opciones → {ruta()}")
    pg.click(".mn button[data-m=modelo]"); pg.keyboard.press("Escape"); ok("Escape cierra el menú", not vis("#s-modelo"))
    pg.goto(pg.url.split("#")[0] + "#inicio"); pg.wait_for_timeout(80)
    v = []
    for j in range(8):
        pg.locator("#p-inicio [data-e]").nth(j).focus(); v.append(pg.inner_text("#p-inicio .centro b").split(".")[0])
    ok("Anillo muestra las ocho etapas", v == ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"], v)
    pg.keyboard.press("Enter"); pg.wait_for_timeout(80); ok("Anillo abre la etapa con el teclado", ruta() == "#etapa-8", ruta())
    pg.goto(pg.url.split("#")[0] + "#observatorio"); pg.wait_for_timeout(80); R = "#p-observatorio "
    c = []
    for q in range(6): pg.locator(R + ".chips button").nth(q).click(); c.append(pg.inner_text(R + ".cif"))
    ok("Mapa: seis indicadores de San Cristóbal", c == ["11,6", "289,5", "716,7", "105,4", "618,1", "5.092"], c)
    pg.locator(R + ".mr button").first.click(); ok("Mapa: la tabla cambia la localidad", pg.inner_text(R + ".md h3") == pg.locator(R + ".mr button").first.inner_text(), pg.inner_text(R + ".md h3")); ok("Mapa: 19 localidades en la tabla", pg.locator(R + ".mr tbody tr").count() == 19)
    pg.evaluate("location.hash='indicadores'"); pg.wait_for_timeout(80); f = {}
    for q in range(5): b = pg.locator("#p-indicadores [data-filtro] button").nth(q); b.click(); f[b.inner_text()] = pg.locator("#p-indicadores .kf:visible").count()
    ok("Filtros de indicadores cuentan bien", all(k.split()[-1] == str(n) for k, n in f.items()), f)
    pg.evaluate("location.hash='indicadores/k1'"); pg.wait_for_timeout(120); ok("Enlace directo a una ficha, aun con filtro", vis("#indicadores--k1 dl"))
    pg.evaluate("location.hash='biblioteca'"); pg.wait_for_timeout(80); f = {}
    for q in range(6): b = pg.locator("#p-biblioteca [data-filtro] button").nth(q); b.click(); f[b.inner_text()] = pg.locator("#p-biblioteca .bib li:visible").count()
    L = list(f.values()); ok("Filtros de la biblioteca", L[0] == sum(L[1:]) and min(L) > 0, f)
    pg.evaluate("location.hash='glosario'"); pg.wait_for_timeout(80); n0 = pg.locator("#p-glosario .dt tbody tr:visible").count(); pg.fill("#fg", "compromiso"); n1 = pg.locator("#p-glosario .dt tbody tr:visible").count(); ok("Buscador del glosario", 0 < n1 < n0, f"{n0} → {n1}")
    pg.evaluate("location.hash='etapa-4'"); pg.wait_for_timeout(80); pg.click("#p-etapa-4 [data-abrir]"); n = pg.locator("#p-etapa-4 .sc").count(); a = pg.locator("#p-etapa-4 .sc[open]").count(); pg.click("#p-etapa-4 [data-abrir]"); ok("Abrir y cerrar todas las secciones", a == n and pg.locator("#p-etapa-4 .sc[open]").count() == 0, n)
    pg.locator("#p-etapa-4 .apo a.ln").first.click(); pg.wait_for_timeout(80); ok("Actividad de la ficha abre su sección", pg.locator("#p-etapa-4 .sc[open]").count() == 1, ruta())
    f = {}
    for t in ("hurto", "compromiso", "K28", "policia", "agendar", "zzzz"):
        pg.click(".top [data-buscar]"); pg.fill("#q", t); f[t] = pg.locator("#rs a").count(); pg.keyboard.press("Escape")
    ok("Buscador general", all(v > 0 for k, v in f.items() if k != "zzzz") and f["zzzz"] == 0 and not pg.evaluate("document.getElementById('bq').open"), f)
    pg.click(".top [data-buscar]"); pg.fill("#q", "diagnostico"); pg.keyboard.press("Enter"); pg.wait_for_timeout(80); ok("Buscador: Intro abre el primer resultado", ruta().startswith("#diagnostico"), ruta())
    pg.evaluate("location.hash='diagnostico'"); pg.wait_for_timeout(80); pg.locator("#p-diagnostico [data-z]").first.click(); a = pg.evaluate("document.getElementById('zo').open"); pg.click("#zo form button"); ok("Ampliar imagen y cerrar", a and not pg.evaluate("document.getElementById('zo').open"))
    pg.evaluate("location.hash='no-existe'"); pg.wait_for_timeout(80); ok("Dirección desconocida lleva al inicio", vis("#p-inicio"))
    pg.evaluate("location.hash='herramientas'"); pg.wait_for_timeout(80); pg.click("#p-herramientas a[href='funcionarios.html']"); ok("Acceso a la zona de funcionarios", pg.url.endswith("funcionarios.html")); pg.click(".top .b"); ok("Regreso al portal", pg.url.endswith("index.html"))

    # ── Teléfono
    pg = abrir("index.html", 390, 844); pg.click("#hm"); pg.click(".mn button[data-m=funciona]"); foto(pg, "390_menu"); pg.click("#s-funciona a >> nth=3"); pg.wait_for_timeout(80); ok("Menú en teléfono", pg.evaluate("location.hash") == "#etapa-3" and not pg.locator("#nav").is_visible(), pg.evaluate("location.hash"))

    # ── Zona de funcionarios
    for w in (1366, 390):
        pg = abrir("funcionarios.html", w, 800); n, mal = pg.evaluate(ENLACES); foto(pg, f"{w}_zona"); d = pg.evaluate(DESB); dd = pg.evaluate(DOBLES); ok(f"Zona de funcionarios a {w} px", not mal and not d and not dd, f"{n} enlaces {mal} {d} {dd}")
        externos |= set(pg.evaluate("() => [...document.querySelectorAll('a[href^=http]')].map(a => a.href)"))

    # ── Separación y datos personales
    t = (SAL / "index.html").read_text(encoding="utf8") + (SAL / "js/datos.js").read_text(encoding="utf8")
    cor = set(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", t)); ok("Portal sin correos personales", not cor, cor)
    forms = [x for x in externos if re.search(r"convive360/(agendamiento/|reporte/|tablero/)?$", x)]
    ok("Portal sin enlaces a formularios ni tablero de prueba", not [x for x in forms if f'href="{x}"' in t], f"{len(forms)} están solo en la zona de funcionarios")
    ok("Portal sin ingreso simulado", not re.search(r"type=.password|iniciar sesi|ingresar con", t, re.I))
    ok("Portal sin claves ni metas internas", "CLAVES DE SEGURIDAD" not in t and "n_metas" not in t)
    ok("Errores del navegador", not ERR, ERR[:5]); nv.close()

(SAL / "pruebas.json").write_text(json.dumps({"pruebas": RES, "externos": sorted(externos)}, ensure_ascii=False, indent=1), encoding="utf8")
print(sum(r[1] == "Pasa" for r in RES), "de", len(RES), "·", len(externos), "enlaces externos")
