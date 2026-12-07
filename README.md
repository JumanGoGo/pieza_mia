# Pieza Mía · Taller de pedidos

Aplicación web para registrar los pedidos del taller de **Pieza Mía**, un negocio de regalos personalizados impresos en 3D (llaveros, animalitos y esferas navideñas con nombre).

Proyecto final de **Desarrollo de Software FrontEnd 1**, opción B (temática libre). Está hecho con HTML5 semántico, CSS3 y JavaScript ES6+ sin frameworks, empaquetado con Vite.

## Funciones (Avance 1)

- **Formulario de pedido** con 8 campos: cliente, WhatsApp, producto, cantidad, nombre en la pieza, color de base, color de letras y fecha de entrega.
- **Validación en JavaScript** con mensajes dentro de la página, sin `alert()`: campos vacíos, longitud mínima, 10 dígitos, solo letras, colores distintos y fecha no pasada.
- **Total calculado al momento**, con precio de paquete al pedir 3 piezas iguales.
- **Tarjetas generadas con `.map()` y template literals**, ordenadas por fecha de entrega. El nombre se muestra con los colores reales del pedido.
- **Persistencia en `localStorage`**: los pedidos siguen ahí al recargar (F5).
- **Contador de pedidos** en la barra superior, más un resumen de piezas y ventas.
- **Diseño responsivo**: variables en `:root`, Flexbox en la barra y el formulario, CSS Grid `repeat(auto-fill, minmax(240px, 1fr))` en las tarjetas.

## Estructura

```
frontend-taller/
├── index.html              HTML5 semántico: header, nav, main, section, form, footer
├── public/favicon.svg      logo de Pieza Mía
├── src/
│   ├── main.js             punto de entrada: une almacenamiento, formulario y renderizado
│   ├── data/catalogo.js    productos, colores, precios y cálculo del total
│   ├── storage/pedidos.js  leer y guardar en localStorage (con try/catch)
│   ├── ui/formulario.js    opciones del formulario, validación en pantalla y envío
│   ├── ui/render.js        tarjetas con .map() y contador
│   ├── utils/validacion.js reglas de validación (funciones puras)
│   └── styles/main.css     estilos: :root, Flexbox, Grid y media queries
└── docs/capturas/          evidencias del avance
```

## Cómo correrlo

Necesitas Node.js 18 o superior.

```bash
npm install
npm run dev
```

Abre http://localhost:5173. Para generar la versión de producción, usa `npm run build` (el resultado queda en `dist/`).

> **Nota para Windows:** el `package.json` sustituye Rollup por `@rollup/wasm-node` (campo `overrides`). En equipos con *Control inteligente de aplicaciones* activado, Windows bloquea el binario nativo de Rollup; la versión WebAssembly hace lo mismo sin binarios nativos. Por eso el proyecto usa Vite 6: Vite 8 depende de otro binario nativo (rolldown) que también se bloquea.

## Próximos avances

- **Avance 2:** editar y eliminar pedidos, cambiar su estado (nuevo, pagado, en impresión, entregado), búsqueda y filtros con `.filter()`, y carga del catálogo desde un JSON con `fetch`.
- **Final:** pulido visual, pruebas en móvil y tablet, y presentación.
