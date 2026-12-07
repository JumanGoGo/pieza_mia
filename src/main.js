// Punto de entrada: une almacenamiento, formulario y renderizado.

import './styles/main.css';
import { cargarPedidos, guardarPedidos } from './storage/pedidos.js';
import { iniciarFormulario } from './ui/formulario.js';
import { renderPedidos, renderContador } from './ui/render.js';

const lista = document.querySelector('#lista-pedidos');
const contador = document.querySelector('#contador');
const resumen = document.querySelector('#resumen');

let pedidos = cargarPedidos();

function pintar() {
  renderPedidos(lista, pedidos);
  renderContador(contador, resumen, pedidos);
}

iniciarFormulario(document.querySelector('#form-pedido'), {
  alGuardar(pedido) {
    const siguiente = [...pedidos, pedido];
    if (!guardarPedidos(siguiente)) return false;
    pedidos = siguiente;
    pintar();
    return true;
  },
});

pintar();
