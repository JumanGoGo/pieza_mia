"""Genera el documento de evidencias del Avance 1 (Word) a partir del proyecto real."""
import io, json, os, re
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

PROY = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAP = os.path.join(PROY, "docs", "capturas")
OUT = os.path.join(PROY, "docs", "Avance1_PiezaMia_Taller.docx")

INK = RGBColor(0x1F, 0x1A, 0x2E)
NARANJA = RGBColor(0xC2, 0x41, 0x0C)
GRIS = RGBColor(0x4A, 0x45, 0x60)

def leer(rel):
    return io.open(os.path.join(PROY, rel), encoding="utf-8").read()

def fragmento(rel, inicio, fin=None):
    """Devuelve las líneas del archivo desde la que contiene `inicio` hasta la que contiene `fin` (incluida)."""
    lineas = leer(rel).splitlines()
    i = next(k for k, l in enumerate(lineas) if inicio in l)
    j = i if fin is None else next(k for k in range(i, len(lineas)) if fin in lineas[k])
    return "\n".join(lineas[i:j + 1])

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.59), Cm(27.94)   # carta
for lado in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, lado, Cm(2.2))

st = doc.styles
st["Normal"].font.name = "Calibri"
st["Normal"].font.size = Pt(11)
st["Normal"].paragraph_format.space_after = Pt(6)
st["Normal"].paragraph_format.line_spacing = 1.15
for nombre, tam, color in (("Title", 26, INK), ("Heading 1", 16, INK), ("Heading 2", 13, NARANJA)):
    s = st[nombre]
    s.font.name = "Calibri"
    s.font.size = Pt(tam)
    s.font.bold = True
    s.font.color.rgb = color
    s.paragraph_format.space_before = Pt(14 if nombre != "Title" else 0)
    s.paragraph_format.space_after = Pt(6)
    s.paragraph_format.keep_with_next = True
    rpr = s.element.get_or_add_rPr()
    fuentes = rpr.find(qn("w:rFonts"))
    if fuentes is None:
        fuentes = OxmlElement("w:rFonts"); rpr.append(fuentes)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fuentes.set(qn(a), "Calibri")

TOKENS = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")

def runs(par, texto, negrita=None, italic=False, color=None, tam=None):
    for trozo in TOKENS.split(texto):
        if not trozo:
            continue
        if trozo.startswith("**"):
            r = par.add_run(trozo[2:-2]); r.bold = True
        elif trozo.startswith("`"):
            r = par.add_run(trozo[1:-1]); r.font.name = "Consolas"; r.font.color.rgb = NARANJA
            r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:hAnsi"), "Consolas")
            if tam: r.font.size = Pt(tam - 1)
            else: r.font.size = Pt(10)
        else:
            r = par.add_run(trozo); r.bold = negrita
        r.italic = italic
        if color and not trozo.startswith("`"): r.font.color.rgb = color
        if tam and not trozo.startswith("`"): r.font.size = Pt(tam)

def p(texto="", negrita=None, italic=False, color=None, tam=None, align=None, after=None):
    par = doc.add_paragraph()
    runs(par, texto, negrita, italic, color, tam)
    if align: par.alignment = align
    if after is not None: par.paragraph_format.space_after = Pt(after)
    return par

def vinetas(items):
    for it in items:
        runs(doc.add_paragraph(style="List Bullet"), it)

def sombrear(celda, hexcolor):
    tcpr = celda._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcolor)
    tcpr.append(sh)

def fijar_anchos(t, anchos):
    t.autofit = False
    tblpr = t._tbl.tblPr
    for tag, val in (("w:tblW", str(int(sum(anchos) * 567))), ("w:tblLayout", None)):
        el = tblpr.find(qn(tag))
        if el is None:
            el = OxmlElement(tag); tblpr.append(el)
        if tag == "w:tblW":
            el.set(qn("w:w"), val); el.set(qn("w:type"), "dxa")
        else:
            el.set(qn("w:type"), "fixed")
    grid = t._tbl.tblGrid
    for k, gc in enumerate(grid.findall(qn("w:gridCol"))):
        gc.set(qn("w:w"), str(int(anchos[k] * 567)))
    for fila in t.rows:
        for i, w in enumerate(anchos):
            fila.cells[i].width = Cm(w)

def tabla(encabezado, filas, anchos):
    t = doc.add_table(rows=1, cols=len(encabezado))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(encabezado):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h); r.bold = True; r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF); r.font.size = Pt(10)
        sombrear(c, "1F1A2E")
    for f, fila in enumerate(filas):
        cells = t.add_row().cells
        for i, v in enumerate(fila):
            cells[i].text = ""
            runs(cells[i].paragraphs[0], str(v), tam=10)
            if f % 2: sombrear(cells[i], "F1EEF8")
    fijar_anchos(t, anchos)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def codigo(texto, titulo=None):
    if titulo:
        p(titulo, italic=True, color=GRIS, tam=9.5, after=2)
    t = doc.add_table(rows=1, cols=1)
    fijar_anchos(t, [17.1])
    c = t.rows[0].cells[0]
    sombrear(c, "F5F3FA")
    c.text = ""
    par = c.paragraphs[0]
    par.paragraph_format.space_after = Pt(0)
    par.paragraph_format.line_spacing = 1.0
    for k, linea in enumerate(texto.splitlines()):
        r = par.add_run(linea)
        r.font.name = "Consolas"; r.font.size = Pt(8.5); r.font.color.rgb = INK
        r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:hAnsi"), "Consolas")
        if k < len(texto.splitlines()) - 1:
            r.add_break()
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

def imagen(archivo, pie, ancho=16.5):
    par = doc.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.keep_with_next = True
    par.add_run().add_picture(os.path.join(CAP, archivo), width=Cm(ancho))
    p(pie, italic=True, color=GRIS, tam=9.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=10)

def salto():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ------------------------------------------------------------------ portada
for _ in range(3):
    doc.add_paragraph()
par = doc.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
par.add_run().add_picture(os.path.join(PROY, "docs", "capturas", "logo.png"), width=Cm(3.2))
t = doc.add_paragraph("Pieza Mía · Taller de pedidos", style="Title"); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
p("Proyecto Final de Desarrollo de Software FrontEnd 1", tam=14, align=WD_ALIGN_PARAGRAPH.CENTER, color=GRIS)
p("Avance 1 — Cimentación visual, modularidad y flujo inicial", negrita=True, tam=14, align=WD_ALIGN_PARAGRAPH.CENTER, color=NARANJA, after=36)
for linea in ("Alumno: Alejandro Juarez", "Matrícula: [matrícula]", "Docente: [nombre del docente]",
              "Modalidad: Opción B — Proyecto de temática libre", "Semana 12 · fecha límite: 28 de noviembre de 2026",
              "Repositorio: [enlace al repositorio de GitHub]"):
    p(linea, align=WD_ALIGN_PARAGRAPH.CENTER, after=4)
salto()

# ------------------------------------------------------------------ 1. descripción
doc.add_heading("1. Descripción del proyecto", level=1)
p("**Pieza Mía** es un negocio real de regalos personalizados impresos en 3D: llaveros con nombre, animalitos, esferas navideñas y combos. "
  "Los clientes piden por WhatsApp y, hasta ahora, cada pedido quedaba perdido entre los mensajes del chat.")
p("**Taller de pedidos** es la aplicación web donde el taller registra cada pedido: quién lo pidió, qué producto, qué nombre lleva la pieza, "
  "en qué colores y para cuándo. La aplicación valida los datos, calcula el precio con el catálogo real del negocio, "
  "muestra los pedidos como tarjetas ordenadas por fecha de entrega y los guarda en el navegador para que no se pierdan al recargar.")
p("Se eligió la **Opción B (temática libre)** porque resuelve un problema real del negocio. Además, la aplicación crecerá en los siguientes "
  "avances hasta cubrir el ciclo completo de un pedido: alta, edición, cambio de estado, búsqueda y eliminación.")

doc.add_heading("Cómo cubre la rúbrica del Avance 1", level=2)
tabla(["Criterio", "Qué se implementó", "Sección"], [
    ["Arquitectura y modularidad ES6", "Proyecto Vite (plantilla Vanilla) con 6 módulos separados por responsabilidad, import/export y HTML5 semántico sin errores en consola.", "2 y 3"],
    ["Diseño y maquetación CSS", "Variables en :root, Flexbox en la barra superior y el formulario, CSS Grid auto-fill/minmax para las tarjetas y media queries para tablet y móvil.", "4"],
    ["Formulario y validación", "8 campos, preventDefault, reglas por campo y mensajes visuales dentro de la página (sin alert()).", "5"],
    ["Renderizado y persistencia", "Tarjetas con .map() y template literals, localStorage con JSON y try/catch, y contador de pedidos visible.", "6"],
], [4.2, 10.4, 2.5])

# ------------------------------------------------------------------ 2. arquitectura
doc.add_heading("2. Arquitectura del proyecto en Vite", level=1)
p("El proyecto se creó con **Vite** usando la plantilla **Vanilla** (`npm create vite@latest -- --template vanilla`). "
  "Se eliminaron los archivos de ejemplo y el código se separó en carpetas por responsabilidad:")
codigo(fragmento("README.md", "frontend-taller/", "docs/capturas/"), "Estructura de carpetas")
tabla(["Módulo", "Responsabilidad", "Exporta"], [
    ["src/main.js", "Punto de entrada. Carga los pedidos guardados, inicia el formulario y vuelve a pintar la lista cuando se guarda uno nuevo.", "—"],
    ["src/data/catalogo.js", "Datos del negocio: productos, colores y precios. Calcula el total, incluido el precio de paquete de 3 piezas.", "PRODUCTOS, COLORES, calcularTotal()"],
    ["src/storage/pedidos.js", "Única parte que toca localStorage: lee y guarda la lista en JSON, protegida con try/catch.", "cargarPedidos(), guardarPedidos()"],
    ["src/utils/validacion.js", "Reglas de validación como funciones puras: reciben un valor y devuelven el mensaje de error o vacío.", "reglas, validarPedido()"],
    ["src/ui/formulario.js", "Llena las opciones del formulario, muestra los errores en pantalla, recalcula el total y arma el pedido al enviarlo.", "iniciarFormulario()"],
    ["src/ui/render.js", "Genera las tarjetas con .map() y template literals, el estado vacío y el contador.", "renderPedidos(), renderContador()"],
], [4.0, 9.0, 4.1])
codigo(leer("src/main.js"), "src/main.js — el punto de entrada solo une los módulos")
p("Así, si mañana los pedidos se guardan en una API en vez de localStorage, solo cambia `storage/pedidos.js`; el formulario y las tarjetas siguen igual.")
p("**Nota técnica sobre Windows.** La computadora de desarrollo tiene activado el *Control inteligente de aplicaciones* de Windows, que bloquea los binarios nativos "
  "sin firma que usa Vite 8. En lugar de desactivar esa protección, el proyecto usa **Vite 6** y sustituye Rollup por su versión oficial en WebAssembly "
  "(`@rollup/wasm-node`, en el campo `overrides` de package.json). Con eso, `npm run dev` y `npm run build` funcionan sin cambiar la seguridad del equipo.")

# ------------------------------------------------------------------ 3. html
doc.add_heading("3. HTML5 semántico", level=1)
p("La página usa etiquetas con significado en lugar de `div` genéricos, lo que mejora la accesibilidad y la lectura del código:")
vinetas([
    "**header** y **nav**: barra superior con el logo, enlaces a las dos secciones y el contador de pedidos.",
    "**main** con dos **section**: «Nuevo pedido» (el formulario) y «Pedidos» (las tarjetas), cada una con su encabezado h1/h2 enlazado por aria-labelledby.",
    "**form** con **label** asociado a cada campo, **output** para el total calculado y un párrafo con role=\"status\" para los mensajes.",
    "**article** para cada tarjeta, con **header**, una lista de definiciones **dl/dt/dd** para los datos y **footer** para el precio.",
    "**footer** de la página.",
])
codigo(fragmento("index.html", "<header class=\"topbar\">", "</header>"), "index.html — barra superior")

# ------------------------------------------------------------------ 4. css
doc.add_heading("4. Diseño y maquetación con CSS", level=1)
doc.add_heading("Variables en :root", level=2)
p("Los colores, radios, espacios y tipografías de la marca están en variables. Así todo el diseño se ajusta desde un solo lugar:")
codigo(fragmento("src/styles/main.css", ":root {", "}"), "src/styles/main.css")
doc.add_heading("Flexbox en la barra superior y el formulario", level=2)
p("La barra superior alinea el logo, la navegación y el contador con `display: flex` y `justify-content: space-between`. "
  "En el formulario, cada campo es una columna flex, y los pares de campos (producto y cantidad, y los dos colores) comparten una fila con `.form__row`.")
codigo(fragmento("src/styles/main.css", ".topbar {", "}") + "\n\n" + fragmento("src/styles/main.css", ".form { display", ".form__row > .field--small"), "Flexbox")
doc.add_heading("CSS Grid responsivo para las tarjetas", level=2)
p("La lista de pedidos usa `repeat(auto-fill, minmax(240px, 1fr))`: el navegador coloca tantas columnas de al menos 240 px como quepan, sin media queries. "
  "La página completa también es un grid de dos columnas (formulario y pedidos) que pasa a una sola columna en pantallas de 760 px o menos.")
codigo(fragmento("src/styles/main.css", ".cards {") + "\n\n" + fragmento("src/styles/main.css", "@media (max-width: 760px)", ".topbar { position: static; }") + "\n}", "CSS Grid y adaptación a pantallas chicas")
imagen("06-tarjetas-escritorio.png", "Figura 1. Escritorio (1366 px): formulario a la izquierda y tarjetas en un grid de tres columnas.")
imagen("08-tablet.png", "Figura 2. Tablet (820 px): el formulario y los pedidos pasan a una columna y el grid queda en dos columnas.", ancho=11)
par = doc.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER; par.paragraph_format.keep_with_next = True
par.add_run().add_picture(os.path.join(CAP, "09-movil.png"), width=Cm(6.2))
par.add_run("   ")
par.add_run().add_picture(os.path.join(CAP, "10-movil-tarjetas.png"), width=Cm(6.2))
p("Figura 3. Celular (390 px): formulario y tarjetas en una sola columna, sin desbordes horizontales.", italic=True, color=GRIS, tam=9.5, align=WD_ALIGN_PARAGRAPH.CENTER, after=10)

# ------------------------------------------------------------------ 5. formulario
doc.add_heading("5. Formulario y validación", level=1)
p("El formulario captura **8 campos**. La validación se hace en JavaScript (el formulario tiene `novalidate` para que el navegador no muestre sus propios globos) "
  "y cada error aparece debajo de su campo, en rojo y con el borde marcado. Nunca se usa `alert()`.")
tabla(["Campo", "Tipo", "Regla de validación"], [
    ["Cliente", "texto", "Obligatorio, mínimo 3 letras, solo letras y espacios."],
    ["WhatsApp", "tel", "Obligatorio, exactamente 10 dígitos (acepta espacios al escribir)."],
    ["Producto", "select", "Obligatorio; las opciones salen del catálogo."],
    ["Cantidad", "number", "Entero de 1 a 50."],
    ["Nombre en la pieza", "texto", "Obligatorio, máximo 12 letras, sin números ni símbolos (límite del diseño impreso)."],
    ["Color de la base", "select", "Colores de filamento en existencia."],
    ["Color de las letras", "select", "Debe ser distinto al de la base para que el nombre se lea."],
    ["Fecha de entrega", "date", "Obligatoria y no anterior a hoy."],
], [4.2, 2.3, 10.6])
p("Las reglas viven en un módulo aparte como funciones puras. `validarPedido()` las aplica todas con `.map()` y `.filter()` y devuelve solo los campos con error:")
codigo(fragmento("src/utils/validacion.js", "telefono: (v) =>", "  },") + "\n  …\n\n" + fragmento("src/utils/validacion.js", "export function validarPedido", ");") + "\n}", "src/utils/validacion.js")
p("Al enviar, `preventDefault()` evita que la página se recargue. Si hay errores, se muestran todos, aparece un aviso general y el cursor va al primer campo con problema:")
codigo(fragmento("src/ui/formulario.js", "form.addEventListener('submit'", "      return;") + "\n    }\n    // … arma el pedido, lo guarda y limpia el formulario", "src/ui/formulario.js — envío")
p("Además, cada campo se valida al salir de él (evento focusout), y el error se quita en cuanto el usuario lo corrige (evento input).")
imagen("02-validacion-vacio.png", "Figura 4. Envío con el formulario vacío: cada campo obligatorio muestra su mensaje y aparece el aviso general.")
imagen("03-validacion-invalidos.png", "Figura 5. Datos inválidos: nombre muy corto, teléfono incompleto, números en el nombre de la pieza y colores iguales.")
imagen("04-formulario-lleno.png", "Figura 6. Formulario válido: el total se recalcula al cambiar producto o cantidad (3 esferas = $239 con precio de paquete).")

# ------------------------------------------------------------------ 6. render + persistencia
doc.add_heading("6. Renderizado dinámico y persistencia", level=1)
doc.add_heading("Tarjetas con .map() y template literals", level=2)
p("Cada pedido se convierte en un `article` con un template literal. La lista se ordena por fecha de entrega y se arma con `.map(tarjeta).join('')`. "
  "Lo que escribe el usuario pasa por una función `seguro()` que escapa el HTML, para que un nombre con `<` o comillas no rompa la página. "
  "El nombre se pinta con los colores reales del pedido mediante variables CSS en línea.")
codigo(fragmento("src/ui/render.js", "export function renderPedidos", "contenedor.innerHTML = ordenados.map") + "\n}", "src/ui/render.js")
p("Cuando no hay pedidos se muestra un **estado vacío** con instrucciones en lugar de una lista en blanco:")
imagen("01-estado-vacio.png", "Figura 7. Estado vacío y contador en «0 pedidos».")
doc.add_heading("Guardado en localStorage", level=2)
p("Toda la lectura y escritura está en `storage/pedidos.js`. Los datos se guardan como JSON bajo la clave `piezamia.pedidos`. "
  "Si el contenido está dañado o el navegador bloquea el almacenamiento, `try/catch` evita que la aplicación falle: se empieza con la lista vacía, "
  "y el formulario avisa en pantalla si no se pudo guardar.")
codigo(leer("src/storage/pedidos.js"), "src/storage/pedidos.js")
imagen("05-pedido-guardado.png", "Figura 8. Pedido guardado: mensaje de confirmación, tarjeta nueva y contador en «1 pedido».")
imagen("07-despues-de-recargar.png", "Figura 9. Después de recargar la página (F5): los 5 pedidos siguen ahí porque se leen de localStorage.")
pedidos = json.load(io.open(os.path.join(CAP, "localStorage.json"), encoding="utf-8"))
codigo(json.dumps(pedidos[0], ensure_ascii=False, indent=2), "Así queda guardado un pedido en localStorage (clave piezamia.pedidos)")
doc.add_heading("Contador de registros", level=2)
p("La barra superior muestra el número de pedidos y, sobre las tarjetas, un resumen con el total de piezas y de ventas, calculados con `.reduce()`. "
  "Los dos se actualizan cada vez que se guarda un pedido y al cargar la página.")

# ------------------------------------------------------------------ 7. pruebas
doc.add_heading("7. Pruebas realizadas", level=1)
tabla(["Prueba", "Resultado esperado", "Resultado"], [
    ["Enviar el formulario vacío", "Mensajes en los 3 campos obligatorios de texto, sin recargar la página", "Correcto (figura 4)"],
    ["Datos inválidos", "Un mensaje específico por cada error", "Correcto (figura 5)"],
    ["3 esferas", "Total $239 (paquete) en vez de $267", "Correcto (figura 6)"],
    ["Guardar 5 pedidos", "5 tarjetas ordenadas por fecha y contador en «5 pedidos»", "Correcto (figura 1)"],
    ["Recargar con F5", "Los pedidos siguen en pantalla", "Correcto (figura 9)"],
    ["Escritorio, tablet y celular", "Sin desbordes horizontales", "Correcto (figuras 1 a 3)"],
    ["Consola del navegador", "Sin errores", "Correcto"],
    ["npm run build", "Compila para producción", "Correcto: 9 módulos en dist/"],
], [4.6, 7.6, 4.9])

# ------------------------------------------------------------------ 8. ejecutar + siguientes
doc.add_heading("8. Cómo ejecutar el proyecto", level=1)
codigo("git clone [enlace al repositorio]\ncd frontend-taller\nnpm install\nnpm run dev      # http://localhost:5173\nnpm run build    # versión de producción en dist/")
doc.add_heading("9. Siguiente avance", level=1)
vinetas([
    "**Editar y eliminar** pedidos desde su tarjeta, y cambiar su **estado** (nuevo, pagado, en impresión, entregado) con badges de color.",
    "**Búsqueda** por cliente o nombre, y **filtros** por producto y estado con `.filter()`, con mensaje cuando no hay coincidencias.",
    "**Catálogo desde un JSON local** cargado con `fetch` y async/await, con estados de carga y error.",
])

doc.save(OUT)
print("ok", OUT)
