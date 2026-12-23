# -*- coding: utf-8 -*-
"""Portal r2 · Excel: inventario de cambios, pendientes de validación, pruebas y enlaces externos."""
import json, sys
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "scripts"))
from estilo_excel import guardar_libro
S = R / "03_correcciones/C-15/portal_r2"; P = json.loads((S / "pruebas.json").read_text(encoding="utf8")); X = json.load(open(sys.argv[1]))
H = [("Navegación", "30 páginas con menú por temas", "Cinco módulos con menú desplegable, 32 páginas, ruta de ubicación y página anterior/siguiente", "Reorganizado"),
 ("Inicio", "Portada con accesos", "Frase principal, anillo de las ocho etapas, cuatro respuestas, cinco módulos, cadena de entregas, Observatorio y recursos", "Nuevo"),
 ("Las ocho etapas", "Texto corrido por etapa", "Página uniforme: objetivo, descripción, entrada y resultado, productos, actividades, herramienta, indicadores, documentos, desarrollo completo y relación con las demás. Nombres y contenido metodológico sin cambios", "Rediseñado"),
 ("Observatorio", "Mapas en imagen", "Mapa interactivo con 6 indicadores y 19 localidades, tabla, hallazgos y fuentes", "Nuevo"),
 ("Resultados", "Indicadores sueltos", "Línea base con fecha de corte, boletines y tableros con su estado", "Reorganizado"),
 ("Indicadores", "Fichas en lista", "Catálogo de 48 fichas con filtros; se enlaza desde cada etapa", "Rediseñado"),
 ("Estados de la información", "No se distinguían", "Cinco etiquetas: dato real, metodológico, histórico, pendiente y prueba", "Nuevo"),
 ("Gestión territorial", "Equipos y programas en menús distintos", "Programas, líneas del PISCCJ, rutas de atención y los cinco equipos en un módulo", "Reorganizado"),
 ("Centro de conocimiento", "Biblioteca, formación y glosario separados", "Biblioteca con filtros, formación, glosario con buscador y referencias", "Reorganizado"),
 ("Ingreso con correo", "Pantalla simulada que no validaba", "Se retiró. El ingreso real se construye aparte", "Retirado"),
 ("Formularios, seguimiento y tablero", "Mezclados con la presentación del modelo", "Pasan a una zona de funcionarios en archivo aparte; siguen abriendo los mismos enlaces de prueba", "Separado"),
 ("Metas sin aval, hoja de ruta 2027 y hoja de capacidades", "Visibles en el portal", "Pasan a la zona de funcionarios. Las fichas dicen «Propuesta, pendiente de aval de la gerencia», sin la cifra", "Separado"),
 ("Accesibilidad", "Sin medir", "Contraste AA en todas las páginas, uso con teclado, textos para lector de pantalla y animación reducida si el equipo lo pide. Se oscurecieron un poco cuatro colores de etapa", "Mejorado"),
 ("Pantallas", "Computador y teléfono", "Probado a 1366, 1024, 768 y 390 píxeles", "Mejorado"),
 ("Código", "Un solo archivo", "Estilos, guion, datos e imágenes en carpetas, con versión de un solo archivo para revisar. Generadores en scripts/portal_r2", "Reorganizado"),
 ("Duplicados", "Rasgos, entregas y enlaces repetidos en varias páginas", "Cada documento tiene un lugar principal; las demás páginas lo enlazan", "Depurado"),
 ("No se llevó al portal", "Cómo leer el documento, mapa del documento y Anexo A (versión 1.0 frente a 2.0)", "Solo sirven para leer el documento madre; siguen en el PDF", "Excluido"),
 ("Portal r1", "PORTAL_CONVIVE360_completo_r1.html", "Sin cambios. Copia adicional en 03_correcciones/C-15/respaldo_r1", "Conservado")]
V = [("Alta", "Acceso a la zona de funcionarios", "No tiene control de acceso. No publicar hasta instalar el código al correo", "Administrador del modelo"),
 ("Alta", "Tablero público de cámaras (Power BI)", "Mostraba nombres de personas. No está en el portal. Confirmar que se cerró", "Administrador del modelo"),
 ("Alta", "Metas de los indicadores", "Falta el aval de la gerencia", "Gerencia"),
 ("Alta", "Formularios y tablero", "Trabajan con datos de prueba. Los enlaces siguen abiertos para quien los tenga", "Administrador del modelo"),
 ("Media", "Publicación de la línea base", "Es dato real, corte 21-nov-2026. Confirmar que puede ser pública", "Gerencia"),
 ("Media", "Tablero de delitos de alto impacto", "Llega a 2025", "Administrador del modelo"),
 ("Media", "Encuesta de problemáticas", "3.832 registros en 59 barrios, sin fecha de corte", "Administrador del modelo"),
 ("Media", "Boletín de noviembre de 2026, edición 0", "Falta aprobarlo y publicarlo", "Gerencia"),
 ("Media", "Video de presentación del modelo", "Es anterior a la versión 2.0. Confirmar si sigue vigente", "Administrador del modelo"),
 ("Media", "Video anterior del agendamiento", "Enseña el formulario viejo y deja ver un correo. No está en el portal; conviene ponerlo privado", "Administrador del modelo"),
 ("Media", "Videos de los tres formularios", "Faltan por grabar", "Administrador del modelo"),
 ("Media", "PISCCJ 2024-2027", "Falta el enlace al documento oficial", "Administrador del modelo"),
 ("Media", "Guías de Inspección, vigilancia y control, y de Parques", "Faltan. En el sitio anterior abrían el formulario de Mujeres", "Áreas"),
 ("Media", "Documentos de los equipos", "Faltan los documentos que entrega cada área", "Áreas"),
 ("Media", "Recursos interactivos (Genially y Canva)", "Revisar que su contenido coincida con la versión 2.0", "Administrador del modelo"),
 ("Baja", "Objetivo general de todo el modelo", "El documento madre define un objetivo por etapa, no uno general. El portal muestra los ocho y no redacta uno nuevo", "Administrador del modelo"),
 ("Baja", "Referencia Ostrom (1996)", "El DOI está corregido en el portal; falta corregirlo en el Word y el PDF", "Claude, con su autorización"),
 ("Baja", "Escudo o logo institucional", "El portal usa texto. Falta el archivo oficial autorizado", "Comunicaciones")]
def estado(c): return "Responde" if c == 200 else "Abrir a mano: el sitio no responde a revisiones automáticas"
df = lambda c, f: pd.DataFrame(f, columns=c)
guardar_libro(S / "INVENTARIO_PORTAL_r2.xlsx", [
 ("CAMBIOS", df(["Componente", "Antes (r1)", "Ahora (r2)", "Tipo"], H)), ("PENDIENTES DE VALIDACIÓN", df(["Prioridad", "Contenido", "Qué falta", "Quién lo resuelve"], V)),
 ("PRUEBAS", df(["Prueba", "Resultado", "Detalle"], [[a, b, (d if d not in ("[]", "{}", "set()") else "").replace(" []", "").replace(" {}", "").strip()] for a, b, d in P["pruebas"]])),
 ("ENLACES EXTERNOS", df(["Enlace", "Código", "Estado"], [[u, str(c), estado(c)] for u, c, _ in sorted(X, key=lambda r: r[1] == 200)]))])
print(len(H), len(V), len(P["pruebas"]), len(X))
