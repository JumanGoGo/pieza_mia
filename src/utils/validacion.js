// Reglas de validación del formulario. Cada regla devuelve el mensaje de error o '' si el valor es válido.

const SOLO_LETRAS = /^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ .'-]+$/;

export const reglas = {
  cliente: (v) => {
    if (!v.trim()) return 'Escribe el nombre del cliente.';
    if (v.trim().length < 3) return 'El nombre debe tener al menos 3 letras.';
    if (!SOLO_LETRAS.test(v.trim())) return 'Usa solo letras y espacios.';
    return '';
  },
  telefono: (v) => {
    const digitos = v.replace(/\D/g, '');
    if (!digitos) return 'Escribe el WhatsApp del cliente.';
    if (digitos.length !== 10) return 'El número debe tener 10 dígitos.';
    return '';
  },
  producto: (v) => (v ? '' : 'Elige un producto.'),
  cantidad: (v) => {
    const n = Number(v);
    if (!Number.isInteger(n) || n < 1 || n > 50) return 'La cantidad va de 1 a 50.';
    return '';
  },
  personalizado: (v) => {
    if (!v.trim()) return 'Escribe el nombre que lleva la pieza.';
    if (v.trim().length > 12) return 'Máximo 12 letras.';
    if (!SOLO_LETRAS.test(v.trim())) return 'Solo letras: la impresora no hace números ni símbolos en este diseño.';
    return '';
  },
  colorTexto: (v, datos) => (v === datos.colorBase ? 'Elige un color distinto al de la base para que se lea.' : ''),
  entrega: (v) => {
    if (!v) return 'Elige la fecha de entrega.';
    const hoy = new Date();
    hoy.setHours(0, 0, 0, 0);
    if (new Date(`${v}T00:00:00`) < hoy) return 'La fecha no puede ser anterior a hoy.';
    return '';
  },
};

// valida todos los campos y devuelve { campo: mensaje } solo con los que tienen error
export function validarPedido(datos) {
  return Object.fromEntries(
    Object.entries(reglas)
      .map(([campo, regla]) => [campo, regla(String(datos[campo] ?? ''), datos)])
      .filter(([, mensaje]) => mensaje),
  );
}
