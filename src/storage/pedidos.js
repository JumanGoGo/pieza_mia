// Persistencia de los pedidos en localStorage.

const CLAVE = 'piezamia.pedidos';

export function cargarPedidos() {
  try {
    const datos = JSON.parse(localStorage.getItem(CLAVE) ?? '[]');
    return Array.isArray(datos) ? datos : [];
  } catch {
    // datos corruptos o almacenamiento bloqueado: se empieza con la lista vacía
    return [];
  }
}

export function guardarPedidos(pedidos) {
  try {
    localStorage.setItem(CLAVE, JSON.stringify(pedidos));
    return true;
  } catch {
    return false;
  }
}
