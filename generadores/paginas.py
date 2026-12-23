# -*- coding: utf-8 -*-
"""Portal CONVIVE 360° r2 · Páginas. Cada página: PG[clave] = (título, módulo, html)."""
import json
import math

from contenido import *
from contenido import _d

PG = {}
MODULOS = [   # clave, nombre, qué encuentra, páginas hijas (clave, nombre, detalle)
    ("modelo", "El modelo", "Qué es, qué problema resuelve y qué lo respalda.", [
        ("presentacion", "Presentación", "Por qué un modelo de gestión"), ("definicion", "Qué es CONVIVE 360°", "Definición, ciclo, códigos y respaldo"),
        ("diagnostico", "Diagnóstico de Bogotá", "Delitos, convivencia y conflictos, 2018-2026")]),
    ("funciona", "Cómo funciona", "Ocho etapas que llevan cada problema hasta un resultado.", [
        (f"etapa-{j + 1}", f"{ROM[j]}. {NOM[j]['nombre'].split(' (')[0]}", NOM[j]["pregunta"]) for j in range(8)]),
    ("informacion", "Información y resultados", "El Observatorio, los indicadores y lo que ya se puede medir.", [
        ("observatorio", "Observatorio", "Mapa y hallazgos de seguridad y convivencia"), ("resultados", "Resultados y boletines", "Punto de partida, tableros y boletines"),
        ("indicadores", "Catálogo de indicadores", "48 fichas con su cálculo y su lectura")]),
    ("gestion", "Gestión territorial", "Programas, líneas del PISCCJ y los equipos que trabajan en el barrio.", [
        ("programas", "Siete programas", "Según la población o el lugar"), ("lineas", "Líneas y rutas de atención", "PISCCJ, metas locales y a quién acudir")]
     + [(k, v[0], "") for k, v in EQ.items()]),
    ("conocimiento", "Centro de conocimiento", "Planes, normas, guías, formatos y material de formación.", [
        ("biblioteca", "Biblioteca", "Planes, normas, guías y formatos"), ("formacion", "Formación", "Rutas por rol, video y recursos"),
        ("glosario", "Glosario y siglas", "Cada término en una línea"), ("referencias", "Referencias", "Las fuentes del modelo, en APA 7")])]
MN = {m[0]: m[1] for m in MODULOS}
MC = {"modelo": PET, "funciona": "#B5480C", "informacion": "#1F4E68", "gestion": "#2A7248", "conocimiento": "#6B4A7E"}
ZONA = "funcionarios.html"


def ext(u, t, cl="b"): return f'<a class="{cl}" href="{u}" target="_blank" rel="noopener">{t}<span class="sr"> (abre en otra pestaña)</span></a>'
def ir(r, t, cl="b"): return f'<a class="{cl}" href="#{r}">{t}</a>'
def fila(i, t, d, accion="", c="var(--c)"): return f'<li>{I(i, c, 28)}<span><b>{t}</b>{d}</span>{accion}</li>'
def enl(i, t, d, r): return f'<li><a href="#{r}">{I(i, "var(--c)", 28)}<span><b>{t}</b>{d}</span></a></li>'
def buscar_tabla(t): return next(b for b in B if b[0] == "tabla" and b[1].startswith(t))


def cab(t, s, mod=None, col=None):
    m = f' / <a href="#{mod}">{MN[mod]}</a>' if mod else ""
    return (f'<header class="cab" style="--c:{col or PET}"><div class="an"><nav class="miga" aria-label="Ruta"><a href="#inicio">Inicio</a>{m}</nav>'
            f'<h1 tabindex="-1">{tx(t)}</h1><p>{tx(s)}</p></div></header>')


def vecinos(mod, k):
    """Anterior y siguiente dentro del mismo módulo."""
    L = next(m[3] for m in MODULOS if m[0] == mod); q = [x[0] for x in L].index(k); vuelta = f'<a href="#{mod}"><small>Volver a</small>{MN[mod]}</a>'
    a = f'<a href="#{L[q - 1][0]}"><small>Anterior</small>{L[q - 1][1]}</a>' if q else vuelta
    s = f'<a href="#{L[q + 1][0]}"><small>Siguiente</small>{L[q + 1][1]}</a>' if q + 1 < len(L) else vuelta
    return f'<nav class="pn an" aria-label="Páginas de {MN[mod]}">{a}{s}</nav>'


def lectura(k, mod, t, s, R, col=PET, sua="#EEF2F5", antes=""):
    """Página de lectura: índice lateral y secciones."""
    ap = any(r[4] for r in R); H, T = [R[0][3]], []
    for num, t2, a, h, g, baj in R[1:]:
        niv = 2 if (g or not ap) else 3; n = f"<i>{num}</i>" if num else ""; gr = ' class="gr"' if g else ""
        H.append(f'<h{niv} id="{k}--{a}" tabindex="-1"{gr}>{n}{tx(t2)}</h{niv}>' + (f'<p class="bj">{tx(baj)}</p>' if baj else "") + h)
        nb = f"<b>{num}</b>" if num else ""
        if niv == 2: T.append(f'<a href="#{k}/{a}">{nb}<span>{tx(t2)}</span></a>')
    toc = f'<details class="toc" open><summary>En esta página</summary>{"".join(T)}</details>' if len(T) > 1 else ""
    PG[k] = (t, mod, f'<div style="--c:{col};--s:{sua}">{cab(t, s, mod, col)}<div class="an lec{"" if toc else " sola"}">{toc}<div class="cue">{antes}{"".join(H)}</div></div>{vecinos(mod, k)}</div>')


def desple(R, p, abierta=None):
    """Secciones plegables."""
    return "".join(f'<details class="sc" id="{p}--{r[2]}"{" open" if r is abierta else ""}><summary>' + (f"<i>{r[0]}</i>" if r[0] else "")
                   + f'<span>{tx(r[1])}</span></summary><div class="cue">{r[3]}</div></details>' for r in R)


# ═════════ Piezas gráficas
def anillo(n=[0]):
    """El ciclo 360°: siete etapas en el anillo y la octava, transversal, como anillo interior."""
    n[0] += 1
    p = lambda r, a: (300 + r * math.cos(math.radians(a - 90)), 300 + r * math.sin(math.radians(a - 90)))
    s = ""
    for j in range(7):
        a0, a1 = j * 360 / 7 + 1.2, (j + 1) * 360 / 7 - 1.2
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p(276, a0), p(276, a1), p(200, a1), p(200, a0); mx, my = p(238, (a0 + a1) / 2)
        s += (f'<a href="#etapa-{j + 1}" data-e="{j}" style="--c:{COL[j]}" aria-label="Etapa {ROM[j]}. {NOM[j]["nombre"]}">'
              f'<path class="arc" d="M{x0:.1f},{y0:.1f} A276,276 0 0 1 {x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f} A200,200 0 0 0 {x3:.1f},{y3:.1f}Z"/>'
              f'<g transform="translate({mx - 17:.1f},{my - 28:.1f})">{I(EIC[j], "#fff", 34)}</g><text x="{mx:.1f}" y="{my + 27:.1f}">{ROM[j]}</text></a>')
    s += (f'<a href="#etapa-8" data-e="7" style="--c:{COL[7]}" aria-label="Etapa VIII. {NOM[7]["nombre"]}"><circle class="tra8" cx="300" cy="300" r="178"/>'
          f'<path id="t8{n[0]}" d="M300,472 A172,172 0 1 1 300.1,472" fill="none"/><text class="t8"><textPath href="#t8{n[0]}" startOffset="50%">VIII · Capacidades institucionales</textPath></text></a>')
    return ('<div class="anillo" data-anillo><svg viewBox="0 0 600 600" role="group" aria-label="Las ocho etapas del ciclo">'
            f'<circle cx="300" cy="300" r="296" class="plato"/>{s}</svg><div class="centro" aria-live="polite"></div></div>')


ETJ = json.dumps([dict(r=ROM[j], n=ETA[j], p=NOM[j]["pregunta"], c=COL[j]) for j in range(8)], ensure_ascii=False)
VB, RUT, TAS = mapa()
MAPAJ = json.dumps({"i": ["Homicidios", "Lesiones personales", "Violencia intrafamiliar", "Delitos sexuales", "Hurto a personas", "Riñas reportadas al 123"], "d": TAS}, ensure_ascii=False)
FTE_MAPA = ("Tasas por cada 100.000 habitantes residentes, enero a octubre de 2026; no son anuales. Cálculos propios con datos abiertos del SIEDCO y el NUSE 123 y proyecciones de "
            "población DANE-SDP. Se excluye Sumapaz. En el centro, la tasa sobrestima el riesgo de los residentes por la población que llega cada día.")


def mapa_html(compacto=False):
    pth = "".join(f'<path d="{d}" data-l="{n}"/>' for n, d in sorted(RUT.items()))
    lista = "" if compacto else '<div class="mr"><table><caption>Tasa por localidad, de mayor a menor</caption><tbody></tbody></table></div>'
    return f'''<div class="mapa{" mini" if compacto else ""}" data-mapa><div class="chips" role="group" aria-label="Indicador"></div>
<div class="mg"><div class="mm"><svg viewBox="{VB}" role="img" aria-label="Mapa de las 19 localidades urbanas de Bogotá">{pth}</svg></div>
<div class="mf"><div class="md" aria-live="polite"></div><ul class="ley"><li style="--k:#DCE6EE">Menos del 80 % de la tasa de Bogotá</li><li style="--k:#F9CFA8">Entre 80 % y 125 %</li><li style="--k:#E36414">Entre 125 % y 200 %</li><li style="--k:#9B3A0E">El doble o más</li></ul></div>{lista}</div></div>'''


def barras():
    return '<div class="kp">' + "".join(
        f'<a href="#indicadores/{d.split(":")[0].lower()}"><span class="t">{t}</span><span class="ba" aria-hidden="true"><i style="width:{v}%"></i></span><b>{str(v).replace(".", ",")} %</b><small>{d}</small></a>'
        for t, v, d in KP) + "</div>"


VID = imagen("video_modelo", RAIZ / "03_correcciones/C-15/img/video_modelo.jpg", 1000)[0]
VIDEO = (f'<div><a class="vid" data-v="nmMTMZn_ric" href="https://www.youtube.com/watch?v=nmMTMZn_ric" target="_blank" rel="noopener" aria-label="Ver el video de presentación del modelo">'
         f'<img src="{VID}" alt="" loading="lazy"><span class="pl"><svg viewBox="0 0 24 24" width="38" aria-hidden="true"><path d="M8 5v14l11-7z" fill="#003049"/></svg></span></a>'
         f'<p class="vt">Conozca CONVIVE 360°</p><p>Video de presentación. {est("hist", "Anterior a la versión 2.0")}</p></div>')

# ═════════ 1. El modelo
lectura("presentacion", "modelo", "Presentación", "Por qué un modelo de gestión para la seguridad y la convivencia.",
        secciones("presentacion", "Presentación", 3, ANX["ANTES DE EMPEZAR"], lambda i, b: ILEE <= i < ILEE + 4))
a = AP_["modelo"]; RDEF = secciones("definicion", "Qué es CONVIVE 360°", a, sig(a))
TRAZA = "definicion/" + next(r[2] for r in RDEF if r[1].startswith("La cadena de trazabilidad"))
lectura("definicion", "modelo", "Qué es CONVIVE 360°", B[a][4][0], RDEF, antes=f"<p>{tx(B[a][4][1])}</p>")
a = AP_["diag"]
lectura("diagnostico", "modelo", "Diagnóstico de Bogotá", B[a][4][0], secciones("diagnostico", "Diagnóstico de Bogotá", a, sig(a)),
        antes=f'<p>{est("real", "Dato real, corte 31 de octubre de 2026")}</p><p>{tx(B[a][4][1])}</p>')

OBJ = [B[tras(lambda b: b[0] == "p" and b[1].startswith("**Objetivo general.**"), AP_[c])][1].replace("**Objetivo general.** ", "") for c in CLE]
DEFI = next(b for b in B if b[0] == "destacado" and b[1].startswith("CONVIVE 360° es un modelo"))[1]
h_ras = "".join(f"<div><dt>{tx(x)}</dt><dd>{tx(y)}</dd></div>" for x, y in buscar_tabla("Rasgos que")[3])
esno = buscar_tabla("Qué es y qué no")[3]
h_si = "".join(f'<li>{I("CheckCircle", "#2A7248", 24)}<span>{tx(x)}</span></li>' for x, _ in esno)
h_no = "".join(f'<li>{I("XCircle", "#B3261E", 24)}<span>{tx(y)}</span></li>' for _, y in esno)
h_obj = "".join(f'<li style="--c:{COL[j]}"><a href="#etapa-{j + 1}"><b>{ROM[j]}</b><span>{tx(OBJ[j])}</span></a></li>' for j in range(8))
PG["modelo"] = ("El modelo", None, f'''<div style="--c:{PET};--s:#EEF2F5">{cab("El modelo", "Un método común para saber qué pasa en el territorio, decidir qué atender primero y comprobar si cambió.")}
<section class="an sec"><p class="lema">{tx(DEFI)}</p></section>
<section class="an sec dosc">{VIDEO}<div><h2>Conózcalo en orden</h2><ul class="lis">{enl("Lightbulb", "Presentación", "Por qué un modelo de gestión", "presentacion")}{enl("ArrowsClockwise", "Qué es CONVIVE 360°", "Definición, ciclo, códigos y respaldo", "definicion")}{enl("ChartBar", "Diagnóstico de Bogotá", "La evidencia que justifica el modelo", "diagnostico")}{enl("Path", "Cómo funciona", "Las ocho etapas, una por una", "funciona")}</ul></div></section>
<section class="an sec"><h2>Rasgos que lo identifican</h2><dl class="ras">{h_ras}</dl></section>
<section class="an sec"><h2>Qué es y qué no es</h2><div class="esno"><ul><li class="tt">CONVIVE 360° es</li>{h_si}</ul><ul><li class="tt">CONVIVE 360° no es</li>{h_no}</ul></div></section>
<section class="an sec"><h2>Un objetivo por etapa</h2><ul class="obj">{h_obj}</ul></section></div>''')

# ═════════ 2. Cómo funciona
ESC_ = ["comunidad", "analisis", "programacion", "intervencion", "seguimiento", "evaluacion", "educacion", "capacidades"]
GR = [("metodo", "Método y procedimiento", "Path"), ("base", "Fundamentos", "BookOpen"), ("datos", "Herramientas y calidad del dato", "Toolbox"), ("prod", "Productos, indicadores y capacidades", "ChartLineUp")]
INTER = [("Manejo estratégico de la información", "Recurso interactivo", "https://view.genially.com/695ee8c3ba24ef3f7fa2bc32", "CursorClick"),
         ("Fuentes institucionales externas", "Presentación: de dónde salen los datos y cada cuánto", "https://www.canva.com/design/DAG9101eb0Y/BvRheOgneeNK0VmSW8TV-A/view", "Books"),
         ("Metodología de análisis", "Presentación: el proceso en cinco pasos", "https://www.canva.com/design/DAG92EPUKNY/x5Sn76E0SsZIDlt748IA5g/view", "ChartBar"),
         ("Problemáticas típicas monitoreadas", "Presentación: convivencia y seguridad", "https://www.canva.com/design/DAG92MOXoNU/dKqkRycKg_w07DxYQ0yTug/view", "ListChecks")]
def tres(q, n): return [(f"Ficha técnica del {n}", DE + FO[q][6]), ("Presentación", DE + FO[q][7]), ("Diagrama de procesos", DE + DIA[q][3])]
REC = [tres(0, "registro"), [(t, u) for t, _, u, _ in INTER], tres(1, "agendamiento"), tres(2, "reporte"),
       [("Guía del funcionario", DE + "Guia_Seguimiento_Funcionario_CONVIVE360.pdf"), ("Guía del líder de área", DE + "Guia_Seguimiento_Lider_Area_CONVIVE360.pdf"),
        ("Guía de coordinación", DE + "Guia_Seguimiento_Coordinacion_Agendadores_CONVIVE360.pdf"), ("Presentación", DE + DIA[3][1])],
       [("Catálogo de indicadores", "#indicadores"), ("Resultados y boletines", "#resultados")],
       [("Centro de formación", "#formacion"), ("Aprende: rutas por rol", GH + "aprende/")],
       [("Catálogo de indicadores", "#indicadores"), ("Glosario y siglas", "#glosario")]]


def grupo(t):
    q = t.lower()
    if any(x in q for x in ("¿qué es", "objetivos", "¿por qué", "fundamento", "conceptos clave", "leer el territorio", "hechos y percepción")): return "base"
    if any(x in q for x in ("herramientas del", "herramientas de la", "la herramienta:", "calidad del dato", "gobierno del dato", "arquitectura")): return "datos"
    return "prod" if q.startswith("productos") else "metodo"


CAPAC, FORMA = buscar_tabla("Hoja de capacidades del ciclo"), buscar_tabla("Indicadores de formación")   # uso interno / metas sin aval


def relacion(j):
    """De quién recibe y a quién entrega cada etapa."""
    t = lambda q, r: f'<a href="#etapa-{q + 1}" style="--c:{COL[q]}"><small>{r}</small><b>{ROM[q]}. {ETA[q]}</b></a>'
    if j == 0: a = f'<a href="#funciona" style="--c:{COL[5]}"><small>Recibe de</small><b>IV, VI y VII: lo aprendido vuelve</b></a>'
    elif j == 7: a = f'<a href="#funciona" style="--c:{COL[7]}"><small>Sostiene a</small><b>Las siete etapas del ciclo</b></a>'
    else: a = t(j - 1, "Recibe de")
    return f'<div class="rel">{a}{t(j + 1, "Entrega a") if j < 7 else t(0, "Y el ciclo vuelve a")}</div>'


for j, c in enumerate(CLE):
    k = f"etapa-{j + 1}"; a, z = AP_[c], sig(AP_[c]); t = f"Etapa {ROM[j]}. {NOM[j]['nombre']}"
    con = next(i for i in range(a, z) if B[i][0] == "panel" and ("Conexión con" in B[i][1] or "El ciclo completo" in B[i][1]))
    R = secciones(k, t, a, z, lambda i, b: i == con or b is CAPAC or b is FORMA)[1:]
    if j == 6: next(r for r in R if r[1].startswith("Productos"))[3] += tabla(FORMA, quitar=3)
    prod = next(b for b in B[a:z] if b[0] == "tabla" and b[1].startswith("Productos de la Etapa"))[3]
    esp = next(b for b in B[a:z] if b[0] == "panel" and b[1] == "Objetivos específicos")[2]
    kk = sorted({int(x) for b in B[a:z] if b[0] == "tabla" and b[1].startswith("Indicadores") for f in b[3] for x in re.findall(r"\bK(\d+)\b", f[0])})
    tira = "".join(f'<a href="#etapa-{q + 1}" style="--c:{COL[q]}"{" aria-current=page" if q == j else ""}><b>{ROM[q]}</b><span>{ETA[q]}</span></a>' for q in range(8))
    acc = ""
    for g, gt, gi in GR:
        L = [r for r in R if grupo(r[1]) == g]
        if L: acc += f'<section class="gru"><h3>{I(gi, "var(--c)", 26)}{gt}</h3>{desple(L, k, L[0] if g == "metodo" else None)}</section>'
    h_act = "".join(f'<li><a class="ln" href="#{k}/{r[2]}">{tx(r[1])}</a></li>' for r in R if grupo(r[1]) == "metodo")
    h_rec = "".join(f'<li>{ir(u[1:], n, "ln") if u[0] == "#" else ext(u, n, "ln")}</li>' for n, u in REC[j])
    h_kk = "".join(f'<a href="#indicadores/k{n}">K{n}</a>' for n in kk)
    h_esp = "".join(f"<li>{tx(x)}</li>" for x in esp)
    h_prod = "".join(f"<div><dt>{tx(f[0])}</dt><dd>{tx(f[1])}</dd></div>" for f in prod)
    intro = "".join(f"<p>{tx(x)}</p>" for x in B[a][4] if not x.startswith("Pregunta de la etapa"))
    PG[k] = (t, "funciona", f'''<div style="--c:{COL[j]};--s:{SUA[j]}"><header class="cab et"><div class="an"><div><nav class="miga" aria-label="Ruta"><a href="#inicio">Inicio</a> / <a href="#funciona">Cómo funciona</a></nav>
<h1 tabindex="-1"><small>Etapa {ROM[j]}</small>{NOM[j]["nombre"]}</h1><p>{NOM[j]["pregunta"]}</p></div><div class="esc" aria-hidden="true">{escena(ESC_[j], 420)}</div></div></header>
<nav class="tira" aria-label="Las ocho etapas"><div class="an">{tira}</div></nav>
<section class="an sec obje"><div><h2>Objetivo</h2><p class="lema">{tx(OBJ[j])}</p></div><div><h2>De qué se trata</h2>{intro}</div></section>
<section class="an sec"><h2>De la entrada al resultado</h2><ol class="flu"><li><small>Recibe</small>{HACE[j][0]}</li><li class="mid"><small>Hace</small>{tx(NOM[j]["hace"])}</li><li><small>Entrega</small>{HACE[j][2]}</li></ol></section>
<section class="an sec dosc"><div><h2>Qué busca lograr</h2><ul class="lt">{h_esp}</ul></div><div><h2>Qué produce</h2><dl class="tra">{h_prod}</dl></div></section>
<section class="an sec"><div class="apo"><div><h3>{I("Path", "var(--c)", 24)}Actividades</h3><ul>{h_act}</ul></div><div><h3>{I("Toolbox", "var(--c)", 24)}Herramienta</h3><p>{tx(NOM[j]["herramienta"])}</p><h3>{I("ChartLineUp", "var(--c)", 24)}Indicadores</h3><p class="ks">{h_kk}</p></div><div><h3>{I("FileText", "var(--c)", 24)}Documentos y recursos</h3><ul>{h_rec}</ul></div></div></section>
<section class="an sec"><div class="tit2"><h2>Desarrollo metodológico completo</h2><button type="button" class="ln" data-abrir>Abrir todas las secciones</button></div>{acc}</section>
<section class="an sec"><h2>Cómo se conecta con las demás etapas</h2><p>{tx(B[con][2])}</p>{relacion(j)}</section></div>''')

CAD = [("DT-", "Caso", "Un problema en un lugar", 0), ("SC-", "Actividad", "Lo que se programa", 2), ("RP-", "Reporte", "Lo que se hizo", 3), ("CP-", "Compromiso", "Lo que se prometió", 4)]
h_cad = "".join(f'<li style="--c:{COL[q]}"><b>{a_}</b><span>{n}</span>{d}</li>' for a_, n, d, q in CAD)
h_et8 = "".join(f'<li style="--c:{COL[j]}"><a href="#etapa-{j + 1}"><i>{ROM[j]}</i><span><b>{NOM[j]["nombre"]}</b><em>{NOM[j]["pregunta"]}</em>{tx(NOM[j]["hace"])}</span><span class="en"><small>Entrega</small>{tx(NOM[j]["entrega"])}</span></a></li>' for j in range(8))
PG["funciona"] = ("Cómo funciona", None, f'''<div style="--c:{MC["funciona"]};--s:#FBF1E9">{cab("Cómo funciona", "Siete etapas en ciclo y una transversal. Cada una responde una pregunta y entrega un producto a la siguiente.", col=MC["funciona"])}
<section class="an sec dosc ci"><div>{anillo()}</div><div><h2>El ciclo da la vuelta completa</h2><p>El territorio se lee, la información se analiza, la respuesta se programa y se ejecuta, su cumplimiento se sigue, su resultado se evalúa y lo aprendido se enseña. Las capacidades institucionales sostienen cada paso.</p><p>Recorra el anillo para ver la pregunta de cada etapa. Ábrala para conocerla completa.</p></div></section>
<section class="an sec"><h2>Las ocho etapas</h2><ol class="et8">{h_et8}</ol></section>
<section class="an sec"><h2>Un código une toda la cadena</h2><p>Cada registro recibe un código único que la etapa siguiente reutiliza. Así se puede reconstruir qué se hizo, cuándo y qué cambió.</p><ol class="cad">{h_cad}<li class="fin"><b>{I("SealCheck", "#fff", 30)}</b><span>Verificación</span>En terreno, y cierre del caso</li></ol>{ir(TRAZA, "Leer sobre la trazabilidad", "ln")}</section></div>''')

# ═════════ 3. Información y resultados
VI = MC["informacion"]
h_hal = "".join(f"<li><b>{tx(f[1])}</b>{tx(f[2])}</li>" for f in buscar_tabla("Hallazgos principales")[3])
PG["observatorio"] = ("Observatorio", "informacion", f'''<div style="--c:{VI};--s:#EAF1F5">{cab("Observatorio de seguridad y convivencia", "Dónde se concentran los problemas, cómo cambian y qué dicen las fuentes oficiales.", "informacion", VI)}
<section class="an sec"><div class="tit2"><h2>El riesgo por localidad</h2>{est("real", "Dato real, corte 31 de octubre de 2026")}</div>{mapa_html()}<p class="fuente">{FTE_MAPA}</p></section>
<section class="an sec"><h2>Qué encontró el diagnóstico</h2><ol class="hal">{h_hal}</ol>{ir("diagnostico", "Leer el diagnóstico completo", "b sec2")}</section>
<section class="an sec cue">{panel(next(b for b in B if b[0] == "panel" and b[1].startswith("Ejemplo de lectura local")))}</section>
<section class="an sec cue"><h2>Afectación por delitos y por convivencia</h2>{"".join(figura(b) for b in B if b[0] == "img" and b[1] in ("d_mapa_del", "d_mapa_conv"))}</section>
<section class="an sec cue"><h2>De dónde salen los datos</h2>{tabla(buscar_tabla("Fuentes del diagnóstico"))}</section>{vecinos("informacion", "observatorio")}</div>''')
INDICE.append(["Mapa de tasas por localidad", "#observatorio", "Homicidios, lesiones, violencia intrafamiliar, delitos sexuales, hurto y riñas"])

BOL = DR("1qZfT3nhWA6jiaWRdYlvUU-y3qAD6o7U6")
PG["resultados"] = ("Resultados y boletines", "informacion", f'''<div style="--c:{VI};--s:#EAF1F5">{cab("Resultados y boletines", "El punto de partida de la gestión y lo que se publica cada mes.", "informacion", VI)}
<section class="an sec"><div class="tit2"><h2>Punto de partida</h2>{est("real", "Dato real, corte 21 de noviembre de 2026")}</div><p>Es la línea base: el primer valor medido, con el que se compararán los meses siguientes. Periodo: 1 de abril a 21 de noviembre de 2026.</p>{barras()}<p class="fuente">Fuente: indicadores CONVIVE 360°, San Cristóbal. Abra un indicador para ver cómo se calcula.</p></section>
<section class="an sec dosc"><div><h2>Boletines</h2><ul class="doc">{fila("Newspaper", "Noviembre de 2026, edición 0", "Primera edición del formato nuevo", est("pend", "Por publicar"))}{fila("Archive", "Agosto y septiembre de 2025", "Boletín informativo. " + est("hist"), ext(BOL, "Abrir", "b sec2"))}</ul></div>
<div><h2>Tableros</h2><ul class="doc">{fila("ChartLineUp", "Indicadores CONVIVE 360°", "Se publicará cuando use datos oficiales", est("prueba"))}{fila("Siren", "Delitos de alto impacto", "Llega a 2025", est("pend", "Por actualizar"))}{fila("MapTrifold", "Problemáticas del territorio", "3.832 registros en 59 barrios, sin fecha de corte", est("hist"))}</ul></div></section>
<section class="an sec"><h2>Cómo se siguen y se evalúan</h2><div class="rel"><a href="#etapa-5" style="--c:{COL[4]}"><small>Etapa V</small><b>Seguimiento y control de la ejecución</b></a><a href="#etapa-6" style="--c:{COL[5]}"><small>Etapa VI</small><b>Evaluación de efectividad y aprendizaje</b></a></div></section>{vecinos("informacion", "resultados")}</div>''')

a = AP_["indicadores"]; R = secciones("indicadores", "Catálogo de indicadores", a, sig(a), lambda i, b: IMET <= i < IMET + 4)[1:]
assert B[IMET + 4][0] == "h2"
gru = [r for r in R if 'class="kf"' in r[3]]; met = [r for r in R if r not in gru]
nf = {f: sum(r[3].count(f'data-f="{f}"') for r in gru) for f in ("real", "sin", "dic", "2027", "int")}
FK = (("todo", "Todos", 48), ("real", "Con línea base", nf["real"]), ("sin", "Sin datos aún", nf["sin"]), ("dic", "En medición", nf["dic"]), ("2027", "Desde 2027", nf["2027"]))
h_fk = "".join(f'<button type="button" data-f="{f}" aria-pressed="{"true" if f == "todo" else "false"}">{n} <b>{q}</b></button>' for f, n, q in FK)
h_kg = "".join(f'<section class="kg" id="indicadores--{r[2]}"><h2>{tx(re.sub("^Grupo [A-H] · ", "", r[1]))}</h2>{r[3]}</section>' for r in gru)
PG["indicadores"] = ("Catálogo de indicadores", "informacion", f'''<div style="--c:{VI};--s:#EAF1F5">{cab("Catálogo de indicadores", "48 medidas con la misma estructura: qué preguntan, cómo se calculan y cómo se leen.", "informacion", VI)}
<section class="an sec"><p class="lema">{tx(B[a][4][0])}</p><p style="margin:14px 0 26px">{tx(B[a][4][2])}</p><div class="chips" data-filtro role="group" aria-label="Filtrar indicadores">{h_fk}</div>{h_kg}</section>
<section class="an sec gru"><h2>Cómo leer y usar los indicadores</h2>{desple([["", *r[1:]] for r in met], "indicadores")}</section>{vecinos("informacion", "indicadores")}</div>''')

DATOS = [("real", "Diagnóstico de Bogotá, 2018-2026", "Corte: 31 de octubre de 2026", "diagnostico"), ("real", "Línea base de San Cristóbal", "Corte: 21 de noviembre de 2026", "resultados"),
         ("metodo", "Fichas de los 48 indicadores", "Definen cómo se mide; no son un resultado", "indicadores"), ("hist", "Boletín de agosto y septiembre de 2025", "Anterior a la versión actual del modelo", "resultados"),
         ("hist", "Encuesta de problemáticas", "3.832 registros en 59 barrios, sin fecha de corte", "resultados"), ("pend", "Tablero de delitos de alto impacto", "Llega a 2025; falta actualizarlo", "resultados"),
         ("pend", "Metas de los indicadores", "Falta el aval de la gerencia", "indicadores"), ("prueba", "Formularios y tablero nuevos", "Guardan datos de prueba, fuera de este portal", "herramientas")]
h_dat = "".join(f'<tr><td>{est(e)}</td><td><a href="#{r}">{n}</a></td><td>{d}</td></tr>' for e, n, d, r in DATOS)
PG["informacion"] = ("Información y resultados", None, f'''<div style="--c:{VI};--s:#EAF1F5">{cab("Información y resultados", "Cada cifra tiene fuente, fecha de corte y estado.", col=VI)}
<section class="an sec"><div class="tit2"><h2>Observatorio</h2>{ir("observatorio", "Abrir el Observatorio")}</div>{mapa_html(True)}<p class="fuente">{FTE_MAPA}</p></section>
<section class="an sec dosc"><div><h2>Punto de partida de la gestión</h2>{barras()}<p class="fuente">Línea base de San Cristóbal, corte 21 de noviembre de 2026.</p></div><div><h2>Siga explorando</h2><ul class="lis">{enl("ChartLineUp", "Catálogo de indicadores", "48 fichas: cálculo, lectura y línea base", "indicadores")}{enl("Newspaper", "Resultados y boletines", "Línea base, tableros y ediciones", "resultados")}{enl("BellRinging", "Seguimiento", "Cómo se controla lo programado", "etapa-5")}{enl("Target", "Evaluación", "Cómo se comprueba si funcionó", "etapa-6")}</ul></div></section>
<section class="an sec"><h2>En qué estado está cada información</h2><div class="tw" tabindex="0" role="group" aria-label="Estado de la información"><table class="estt"><thead><tr><th scope="col">Estado</th><th scope="col">Información</th><th scope="col">Qué tener en cuenta</th></tr></thead><tbody>{h_dat}</tbody></table></div></section></div>''')

# ═════════ 4. Gestión territorial
VG = MC["gestion"]
h_prog = "".join(f'<details {"open" if n == 0 else ""}><summary>{I(i, VG, 32)}<span><b>{t}</b>{d}</span></summary><div><p><b>A quién se consulta:</b> {q}</p>'
                 f'{ext(DR(g), "Guía del encuestador", "b sec2") if g else est("pend", "Guía por entregar")}</div></details>' for n, (t, i, d, q, g) in enumerate(PROG))
PG["programas"] = ("Siete programas", "gestion", f'<div style="--c:{VG};--s:#EAF4EE">{cab("Siete programas para leer el territorio", "Un mismo método, con una mirada distinta según la población o el lugar.", "gestion", VG)}<section class="an sec prog">{h_prog}</section>{vecinos("gestion", "programas")}</div>')
INDICE.extend(["Programa: " + p[0], "#programas", p[2]] for p in PROG)
lectura("lineas", "gestion", "Líneas y rutas de atención", "Con qué línea del PISCCJ se relaciona cada actividad y a quién acudir en cada caso.",
        secciones("lineas", "Líneas y rutas de atención", ANX["ANEXO B"], ANX["ANEXO D"]), VG, "#EAF4EE")
for k, v in EQ.items():
    dc = "".join(fila("FileText", d, "Documento del equipo", est("pend", "Por conectar")) for d in v[4]) or fila("FolderOpen", "Documentos del equipo", "Los entrega el área", est("pend"))
    h_tra = "".join(f"<div><dt>{a_}</dt><dd>{b_}</dd></div>" for a_, b_ in v[3])
    PG[k] = (v[0], "gestion", f'''<div style="--c:{EC[k]};--s:#F4F1EC">{cab(v[0], v[2], "gestion", EC[k])}<section class="an sec dosc"><div><h2>En qué trabaja</h2><dl class="tra">{h_tra}</dl></div>
<div><h2>Cómo se articula con el modelo</h2><ul class="lis">{enl("CalendarCheck", "Programa sus actividades", "Cada una se liga a un caso y a una línea del PISCCJ", "etapa-3")}{enl("Handshake", "Interviene con otras entidades", "Y reporta lo que hizo y lo que se acordó", "etapa-4")}{enl("ShieldCheck", "Consulta líneas y rutas", "A quién acudir según la problemática", "lineas")}</ul></div></section>
<section class="an sec"><h2>Documentos</h2><ul class="doc dos">{dc}</ul></section>{vecinos("gestion", k)}</div>''')
h_eq = "".join(f'<li style="--c:{EC[k]}"><a href="#{k}">{I(v[1], "#fff", 38)}<b>{v[0]}</b><span>{v[2]}</span></a></li>' for k, v in EQ.items())
h_p7 = "".join(f'<li><a href="#programas">{I(i, VG, 34)}<b>{t}</b></a></li>' for t, i, d, q, g in PROG)
PG["gestion"] = ("Gestión territorial", None, f'''<div style="--c:{VG};--s:#EAF4EE">{cab("Gestión territorial", "Quién trabaja en el territorio, con qué programas y en qué líneas del plan de la ciudad.", col=VG)}
<section class="an sec"><h2>Los equipos</h2><ul class="eq">{h_eq}</ul></section>
<section class="an sec"><div class="tit2"><h2>Los programas</h2>{ir("programas", "Ver los siete programas", "ln")}</div><ul class="pr7">{h_p7}</ul></section>
<section class="an sec dosc"><div><h2>El vínculo con el plan de la ciudad</h2><p>El Plan Integral de Seguridad, Convivencia Ciudadana y Justicia (PISCCJ) 2024-2027 tiene tres estrategias y 31 líneas. Cada actividad se asocia a una, para medir cuánto aporta la localidad.</p>{ir("lineas", "Ver líneas y entidades", "b sec2")}</div><div class="tres"><p><b>15</b>líneas de Seguridad</p><p><b>6</b>líneas de Convivencia</p><p><b>10</b>líneas de Justicia</p></div></section></div>''')

# ═════════ 5. Centro de conocimiento
VC = MC["conocimiento"]
BIB = [x for x in BI if x[1] != "Documento madre CONVIVE 360°"]
BIB += [("mod", "Guía del encuestador: " + p[0].lower(), "Cómo aplicar la encuesta en el programa.", "Guía", p[4], p[1]) for p in PROG if p[4]]
BIB += [("mod", f"Ficha técnica: {f[1]}", "Campo por campo, con ejemplos.", "Manual", DE + f[6], i) for f, i in zip(FO, ("MapPin", "CalendarCheck", "ClipboardText"))]
def ub(x): return x if x.startswith("http") else bu(x)
TIB = [("todo", "Todo"), ("plan", "Planes"), ("inv", "Inversión"), ("mod", "Seguridad y modelo"), ("nor", "Normas"), ("for", "Formatos")]
h_tib = "".join(f'<button type="button" data-f="{a_}" aria-pressed="{"true" if a_ == "todo" else "false"}">{b_}</button>' for a_, b_ in TIB)
h_bib = "".join(f'<li data-f="{t}"><span class="por {t}">{I(i, "#fff", 32)}<small>{k_}</small></span><div><b>{n}</b><p>{d}</p>{ext(ub(u), "Abrir", "ln") if u else est("pend", "Por conectar")}</div></li>' for t, n, d, k_, u, i in BIB)
PG["biblioteca"] = ("Biblioteca", "conocimiento", f'<div style="--c:{VC};--s:#F3EEF6">{cab("Biblioteca", "Los planes de la ciudad y la localidad, las normas y los documentos técnicos del modelo.", "conocimiento", VC)}<section class="an sec"><div class="chips" data-filtro role="group" aria-label="Filtrar documentos">{h_tib}</div><ul class="bib">{h_bib}</ul></section>{vecinos("conocimiento", "biblioteca")}</div>')
INDICE.extend([x[1], ub(x[4]), x[2]] for x in BIB if x[4])
h_ap = "".join(f'<li>{ext(GH + "aprende/" + u, I(i, "#fff", 30) + f"<span><b>{t}</b>{d}</span>", "ru")}</li>' for u, i, t, d in AP)
h_dia = "".join(f'<tr><th scope="row">{t}</th>' + "".join(f"<td>{ext(DE + x, 'Abrir PDF', 'ln') if x else 'No aplica'}</td>" for x in (a_, b_, c_)) + "</tr>" for t, a_, b_, c_ in DIA)
h_int = "".join(fila(i, t, d, ext(u, "Abrir", "b sec2")) for t, d, u, i in INTER)
h_vid = "".join(fila(i, t, "Con el formulario nuevo", est("pend", "Por grabar")) for i, t in (("MapPin", "Registrar un problema"), ("CalendarCheck", "Agendar una actividad"), ("ClipboardText", "Reportar lo realizado")))
PG["formacion"] = ("Formación", "conocimiento", f'''<div style="--c:{VC};--s:#F3EEF6">{cab("Formación", "Aprenda el sistema según su papel, con ejemplos y un repaso corto.", "conocimiento", VC)}
<section class="an sec dosc"><div><h2>Su ruta</h2><ul>{h_ap}</ul></div>{VIDEO}</section>
<section class="an sec"><h2>Material por tema</h2><div class="tw" tabindex="0" role="group" aria-label="Material por tema"><table class="estt"><thead><tr><th scope="col">Tema</th><th scope="col">Presentación</th><th scope="col">Ficha técnica</th><th scope="col">Diagrama</th></tr></thead><tbody>{h_dia}</tbody></table></div></section>
<section class="an sec dosc"><div><h2>Recursos interactivos</h2><ul class="doc">{h_int}</ul></div><div><h2>Videos de los formularios</h2><ul class="doc">{h_vid}</ul></div></section>{vecinos("conocimiento", "formacion")}</div>''')
i0 = ANX["ANTES DE EMPEZAR"]
for b in B[i0:AP_["diag"]]:
    if b[0] == "tabla" and b[1] == "Glosario": INDICE.extend([pl(f[0]), "#glosario", pl(f[1])] for f in b[3])
lectura("glosario", "conocimiento", "Glosario y siglas", "Las palabras del modelo, explicadas en una línea.",
        secciones("glosario", "Glosario y siglas", i0, AP_["diag"], lambda i, b: b[0] == "apertura" or (b[0] == "img" and b[1] == "n_mapa")), VC, "#F3EEF6",
        antes='<p><label class="sr" for="fg">Buscar un término</label><input id="fg" type="search" data-glosario placeholder="Escriba un término o una sigla" autocomplete="off"></p>')
lectura("referencias", "conocimiento", "Referencias", "Las fuentes que respaldan el modelo, en formato APA 7.", secciones("referencias", "Referencias", IREF, len(B)), VC, "#F3EEF6")
PG["conocimiento"] = ("Centro de conocimiento", None, f'''<div style="--c:{VC};--s:#F3EEF6">{cab("Centro de conocimiento", "Lo que hay que leer, consultar o aprender para aplicar el modelo.", col=VC)}
<section class="an sec dosc"><div><h2>Consulte</h2><ul class="lis">{enl("Books", "Biblioteca", f"{len(BIB)} documentos: planes, normas, guías y formatos", "biblioteca")}{enl("BookOpen", "Glosario y siglas", "Cada término en una línea", "glosario")}{enl("Scroll", "Referencias", "Normas, métodos y estudios", "referencias")}</ul></div><div><h2>Aprenda</h2><ul class="lis">{enl("GraduationCap", "Formación", "Rutas por rol, video y recursos interactivos", "formacion")}{enl("ChalkboardTeacher", "Educación para la convivencia", "Etapa VII: cómo se forma a la comunidad", "etapa-7")}{enl("Path", "Las ocho etapas", "El método, paso a paso", "funciona")}</ul></div></section>
<section class="an sec"><h2>Busque en todo el portal</h2><button type="button" class="bus" data-buscar>{I("MagnifyingGlass", PET, 22)}<span>Escriba un tema, un indicador o un documento</span></button></section>
<section class="an sec cue">{tabla(buscar_tabla("Material disponible del modelo"))}</section></div>''')

# ═════════ Herramientas operativas (explica y conduce; no da acceso directo)
h_her = "".join(f'<li style="--c:{c_}"><i>{n}</i><div><h2>{t}</h2><p>{q}</p></div><p><small>Entrega</small>Un código <b>{k_}</b></p></li>' for n, t, q, k_, m_, u, f_, p_, c_ in FO)
PG["herramientas"] = ("Herramientas operativas", None, f'''<div style="--c:{PET};--s:#EEF2F5">{cab("Herramientas operativas", "Con ellas el equipo registra, agenda, reporta y hace seguimiento. Son de uso de los funcionarios.")}
<section class="an sec"><ol class="her">{h_her}</ol></section>
<section class="an sec dosc"><div><h2>Entrar a las herramientas</h2><p>Los formularios, el seguimiento y el tablero de trabajo están en la zona de funcionarios, separados de este portal.</p><a class="b" href="{ZONA}">Ir a la zona de funcionarios</a></div><div><h2>Si hay riesgo inminente</h2><p>Este portal no recibe denuncias ni emergencias. Llame a la <b>Línea 123</b>.</p></div></section></div>''')


# ═════════ Inicio
def mini(k):
    """Dibujo propio de cada módulo."""
    v = '<svg viewBox="0 0 200 110">'
    if k == "modelo": return v + "".join(f'<circle cx="{60 + 40 * q}" cy="55" r="38" fill="none" stroke="#fff" stroke-width="3" opacity="{.5 + .25 * q}"/>' for q in range(3)) + '<circle cx="100" cy="55" r="9" fill="#FFC000"/></svg>'
    if k == "funciona": return v + "".join(f'<rect x="{4 + 24 * q}" y="{88 - 11 * q}" width="20" height="{18 + 11 * q}" rx="2" fill="{"#FFC000" if q == 7 else "#fff"}" opacity="{1 if q == 7 else .45 + .07 * q}"/>' for q in range(8)) + "</svg>"
    if k == "informacion": return f'<svg viewBox="{VB}">' + "".join(f'<path d="{d}" fill="{"#FFC000" if n == 4 else "#fff"}" opacity="{1 if n == 4 else .45}" stroke="#1F4E68" stroke-width="2"/>' for n, d in RUT.items()) + "</svg>"
    if k == "gestion":
        pts = ((30, 22), (170, 22), (30, 90), (170, 90))
        return v + '<path d="M100 55 30 22M100 55 170 22M100 55 30 90M100 55 170 90" stroke="#fff" stroke-width="3" opacity=".7"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="14" fill="#fff"/>' for x, y in pts) + '<circle cx="100" cy="55" r="20" fill="#FFC000"/></svg>'
    lomos = ((20, 20, 24, .9), (48, 8, 18, .6), (70, 28, 30, .8), (104, 14, 22, 1), (130, 34, 18, .6), (152, 18, 28, .85))
    return v + "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{104 - y}" rx="3" fill="{"#FFC000" if q == 3 else "#fff"}" opacity="{o}"/>' for q, (x, y, w, o) in enumerate(lomos)) + "</svg>"


PQ = [("Qué es", "Un modelo de gestión pública territorial, basado en evidencia, para las alcaldías locales.", "definicion"),
      ("Para qué sirve", "Para identificar las problemáticas de seguridad y convivencia, priorizarlas y responder de forma articulada.", "presentacion"),
      ("Cómo funciona", "En un ciclo de ocho etapas. Un código único sigue cada caso desde que se detecta hasta que se cierra.", "funciona"),
      ("Qué busca", "Comprobar en el terreno si el problema cambió, y aprender de cada resultado.", "etapa-6")]
h_pq = "".join(f'<a href="#{r}"><h2>{t}</h2><p>{d}</p></a>' for t, d, r in PQ)
h_mod = "".join(f'<a class="m-{m[0]}" href="#{m[0]}" style="--c:{MC[m[0]]}"><span class="mi" aria-hidden="true">{mini(m[0])}</span><b>{m[1]}</b><span>{m[2]}</span></a>' for m in MODULOS)
h_ocho = "".join(f'<li style="--c:{COL[j]}"><a href="#etapa-{j + 1}"><i>{I(EIC[j], "#fff", 26)}</i><b>{ROM[j]}. {ETA[j]}</b><span>{HACE[j][2]}</span></a></li>' for j in range(8))
PG["inicio"] = ("Inicio", None, f'''<section class="hero"><div class="an"><div class="ht"><h1 tabindex="-1">Convierte la información en acción, conectando personas, instituciones y resultados</h1>
<p>CONVIVE 360° es el modelo para la gestión de la seguridad y la convivencia en el territorio. Su primera implementación está en San Cristóbal, Bogotá.</p><div class="bt">{ir("funciona", "Ver cómo funciona", "b am")}{ir("modelo", "Conocer el modelo", "b cl")}</div></div>{anillo()}</div></section>
<section class="an sec pq">{h_pq}</section>
<section class="an sec"><h2 class="gh">Explore el portal</h2><div class="mod5">{h_mod}</div></section>
<section class="sec et-ini"><div class="an"><div class="tit2"><h2 class="gh">De un problema a un resultado</h2>{ir("funciona", "Ver las ocho etapas", "ln")}</div><p>Esto entrega cada etapa a la siguiente.</p><ol class="ocho">{h_ocho}</ol></div></section>
<section class="obs"><div class="an"><div class="tit2"><h2 class="gh">Observatorio: dónde está el riesgo</h2>{ir("observatorio", "Abrir el Observatorio", "b am")}</div>{mapa_html(True)}<p class="fuente">{FTE_MAPA}</p></div></section>
<section class="an sec dosc"><div><h2 class="gh">Punto de partida en San Cristóbal</h2>{barras()}<p class="fuente">Línea base de la gestión, corte 21 de noviembre de 2026. {ir("resultados", "Ver resultados", "ln")}</p></div>
<div><h2 class="gh">Recursos de consulta</h2><ul class="lis" style="--c:{MC["funciona"]}">{enl("Books", "Planes, normas y guías", "Plan Distrital, Plan Local y formatos", "biblioteca")}{enl("ChartLineUp", "Catálogo de indicadores", "48 fichas para medir la gestión", "indicadores")}{enl("GraduationCap", "Formación", "Rutas según su papel", "formacion")}{enl("BookOpen", "Glosario", "Los términos del modelo, en una línea", "glosario")}</ul></div></section>
<section class="an sec"><div class="ban"><div><h2>¿Trabaja en el territorio?</h2><p>Registre, agende y reporte con las herramientas del equipo.</p></div>{ir("herramientas", "Herramientas operativas")}</div></section>''')
INDICE[:0] = [[v[0], "#" + k, MN.get(v[1], "Portal")] for k, v in PG.items() if k != "inicio"]

# ═════════ Zona de funcionarios (archivo aparte)
a = AP_["ruta"]; n_ind = len(INDICE)
RU = secciones("ruta", "Hoja de ruta 2027", a, ANX["ANEXO A"])[1:]; METAS = secciones("metas", "Metas", IMET, IMET + 4)[1:]
del INDICE[n_ind:]                                  # lo interno no entra al buscador del portal
PRU = est("prueba")
SEG = _d["pg"]["seguimiento"][1].split("</header>", 1)[1]
for x, y in (("b sec", "b sec2"), ("<h2>", "<h3>"), ("</h2>", "</h3>"), ('class="an sec dosc"', 'class="sec dosc"'), ('class="an sec"', 'class="sec"')): SEG = SEG.replace(x, y)
h_fo = "".join(f'<article class="fo" style="--c:{c_}"><div class="num">{n}</div><div><h3>{t} {PRU}</h3><p>{q}</p><dl><div><dt>Tenga a la mano</dt><dd>{m_}</dd></div><div><dt>Le entrega</dt><dd>Un código <b>{k_}</b></dd></div></dl></div>'
               f'<div class="fa">{ext(u, "Abrir formulario")}{ext(DE + f_, "Ficha técnica", "ln")}{ext(DE + p_, "Presentación", "ln")}</div></article>' for n, t, q, k_, m_, u, f_, p_, c_ in FO)
FUNC = f'''<header class="cab" style="--c:{PET}"><div class="an"><nav class="miga" aria-label="Ruta"><a href="index.html">← Portal CONVIVE 360°</a></nav><h1 tabindex="-1">Zona de funcionarios</h1><p>Registrar, agendar, reportar y hacer seguimiento.</p></div></header>
<nav class="tira zf" aria-label="Secciones"><div class="an"><a href="#formularios">Formularios</a><a href="#seguimiento">Seguimiento</a><a href="#tablero">Tablero</a><a href="#metas">Metas</a><a href="#ruta">Hoja de ruta 2027</a></div></nav>
<div style="--c:{PET};--s:#EEF2F5"><section class="an sec" id="formularios"><h2 class="gh">Formularios</h2><p class="avi">{I("Wrench", PET, 22)}<span><b>Versión de prueba.</b> Lo que registre va a las hojas de prueba, no a las oficiales.</span></p>{h_fo}
<div class="cin"><div><h3>Nunca registre</h3><p>Nombres, teléfonos, correos, documentos ni direcciones de vivienda. Tampoco fotos con rostros, placas o menores de edad.</p></div><div><h3>Si hay riesgo inminente</h3><p>Primero la vida: llame al <b>123</b>. El registro va después.</p></div></div></section>
<div class="an" id="seguimiento"><h2 class="gh">Seguimiento de actividades y compromisos</h2>{SEG}</div>
<section class="an sec" id="tablero"><h2 class="gh">Tablero de indicadores {PRU}</h2><p>Se actualiza cada noche con datos de prueba. No cite sus cifras como resultados.</p>{ext(GH + "tablero/", "Abrir el tablero")}</section>
<section class="an sec gru" id="metas"><h2 class="gh">Metas propuestas {est("pend", "Falta el aval de la gerencia")}</h2><div class="cue">{"".join(r[3] for r in METAS)}{tabla(FORMA)}</div></section>
<section class="an sec gru" id="ruta"><h2 class="gh">Hoja de ruta 2027 {est("pend", "Propuesta")}</h2>{"".join(f"<p>{tx(x)}</p>" for x in B[a][4])}{desple(RU, "ruta")}<div class="cue">{tabla(CAPAC)}</div></section></div>'''
