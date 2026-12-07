// Renderizado de las tarjetas de pedidos y del contador.

import { buscarProducto, buscarColor } from '../data/catalogo.js';

const pesos = (n) => `$${n.toLocaleString('es-MX')}`;
const fechaCorta = (iso) =>
  new Date(`${iso}T00:00:00`).toLocaleDateString('es-MX', { day: 'numeric', month: 'short' });

// escapa lo que escribió el usuario antes de meterlo en el HTML
const seguro = (texto) =>
  String(texto).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

function tarjeta(pedido) {
  const producto = buscarProducto(pedido.producto);
  const base = buscarColor(pedido.colorBase);
  const texto = buscarColor(pedido.colorTexto);
  return `
    <article class="card">
      <header class="card__head">
        <span class="badge">${seguro(producto?.corto ?? pedido.producto)}</span>
        <span class="card__date">Entrega ${fechaCorta(pedido.entrega)}</span>
      </header>
      <p class="card__name" style="--base:${base?.hex}; --text:${texto?.hex}">${seguro(pedido.personalizado)}</p>
      <dl class="card__data">
        <div><dt>Cliente</dt><dd>${seguro(pedido.cliente)}</dd></div>
        <div><dt>WhatsApp</dt><dd>${seguro(pedido.telefono)}</dd></div>
        <div><dt>Colores</dt><dd>${base?.nombre ?? '—'} / ${texto?.nombre ?? '—'}</dd></div>
        <div><dt>Cantidad</dt><dd>${pedido.cantidad}</dd></div>
      </dl>
      <footer class="card__foot">${pesos(pedido.total)}</footer>
    </article>`;
}

export function renderPedidos(contenedor, pedidos) {
  if (!pedidos.length) {
    contenedor.innerHTML = `
      <div class="empty">
        <p class="empty__title">Todavía no hay pedidos</p>
        <p>Captura el primero con el formulario y aparecerá aquí.</p>
      </div>`;
    return;
  }
  // los más próximos a entregarse primero
  const ordenados = [...pedidos].sort((a, b) => a.entrega.localeCompare(b.entrega));
  contenedor.innerHTML = ordenados.map(tarjeta).join('');
}

export function renderContador(contador, resumen, pedidos) {
  const n = pedidos.length;
  const piezas = pedidos.reduce((s, p) => s + p.cantidad, 0);
  const total = pedidos.reduce((s, p) => s + p.total, 0);
  contador.textContent = `${n} ${n === 1 ? 'pedido' : 'pedidos'}`;
  resumen.textContent = n ? `${piezas} piezas · ${pesos(total)} en ventas` : '';
}
