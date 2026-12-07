// Formulario de nuevo pedido: opciones, validación con mensajes en pantalla y envío.

import { PRODUCTOS, COLORES, calcularTotal } from '../data/catalogo.js';
import { reglas, validarPedido } from '../utils/validacion.js';

// fecha local en formato AAAA-MM-DD (toISOString usaría la hora UTC y podría dar el día siguiente)
const fechaLocal = (d) => new Date(d.getTime() - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10);

const opciones = (lista, seleccionado) =>
  lista.map((x) => `<option value="${x.id}" ${x.id === seleccionado ? 'selected' : ''}>${x.nombre}</option>`).join('');

function leerDatos(form) {
  const datos = Object.fromEntries(new FormData(form));
  return { ...datos, cantidad: Number(datos.cantidad) };
}

function mostrarError(form, campo, mensaje) {
  const input = form.elements[campo];
  const error = form.querySelector(`#error-${campo}`);
  if (error) error.textContent = mensaje;
  if (input) {
    input.classList.toggle('is-invalid', Boolean(mensaje));
    input.setAttribute('aria-invalid', mensaje ? 'true' : 'false');
  }
}

export function iniciarFormulario(form, { alGuardar }) {
  const total = form.querySelector('#total');
  const estado = form.querySelector('#form-status');

  form.elements.producto.innerHTML = opciones(PRODUCTOS, 'llavero');
  form.elements.colorBase.innerHTML = opciones(COLORES, 'naranja');
  form.elements.colorTexto.innerHTML = opciones(COLORES, 'negro');
  // por omisión, entregar en dos días
  const enDosDias = fechaLocal(new Date(Date.now() + 2 * 864e5));
  form.elements.entrega.value = enDosDias;
  form.elements.entrega.min = fechaLocal(new Date());

  const actualizarTotal = () => {
    const { producto, cantidad } = leerDatos(form);
    total.textContent = `$${calcularTotal(producto, cantidad).toLocaleString('es-MX')}`;
  };

  // al salir de un campo se valida solo ese campo; al corregirlo, el error se quita en cuanto escribe
  form.addEventListener('focusout', (e) => {
    const campo = e.target.name;
    if (reglas[campo]) mostrarError(form, campo, reglas[campo](String(e.target.value), leerDatos(form)));
  });
  form.addEventListener('input', (e) => {
    const campo = e.target.name;
    if (e.target.classList.contains('is-invalid')) mostrarError(form, campo, reglas[campo](String(e.target.value), leerDatos(form)));
    if (campo === 'producto' || campo === 'cantidad') actualizarTotal();
    estado.textContent = '';
    estado.className = 'form__status';
  });

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const datos = leerDatos(form);
    const errores = validarPedido(datos);
    Object.keys(reglas).forEach((campo) => mostrarError(form, campo, errores[campo] ?? ''));

    if (Object.keys(errores).length) {
      estado.textContent = `Revisa ${Object.keys(errores).length === 1 ? 'el campo marcado' : 'los campos marcados'} en rojo.`;
      estado.className = 'form__status is-error';
      form.elements[Object.keys(errores)[0]].focus();
      return;
    }

    const pedido = {
      id: crypto.randomUUID(),
      cliente: datos.cliente.trim(),
      telefono: datos.telefono.replace(/\D/g, ''),
      producto: datos.producto,
      cantidad: datos.cantidad,
      personalizado: datos.personalizado.trim(),
      colorBase: datos.colorBase,
      colorTexto: datos.colorTexto,
      entrega: datos.entrega,
      total: calcularTotal(datos.producto, datos.cantidad),
      creado: new Date().toISOString(),
    };
    const ok = alGuardar(pedido);
    estado.textContent = ok ? `Pedido de ${pedido.cliente} guardado.` : 'No se pudo guardar en este navegador. Revisa que el almacenamiento no esté bloqueado.';
    estado.className = `form__status ${ok ? 'is-ok' : 'is-error'}`;
    if (ok) {
      form.reset();
      form.elements.producto.value = 'llavero';
      form.elements.colorBase.value = 'naranja';
      form.elements.colorTexto.value = 'negro';
      form.elements.entrega.value = enDosDias;
      actualizarTotal();
      form.elements.cliente.focus();
    }
  });

  actualizarTotal();
}
