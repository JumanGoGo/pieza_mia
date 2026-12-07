// Catálogo de Pieza Mía: mismos productos y precios que el configurador web.

export const PRODUCTOS = [
  { id: 'llavero', nombre: 'Llavero con nombre', corto: 'Llavero', precio: 59 },
  { id: 'animalito', nombre: 'Animalito con nombre', corto: 'Animalito', precio: 69 },
  { id: 'esfera', nombre: 'Esfera navideña', corto: 'Esfera', precio: 89 },
  { id: 'combo', nombre: 'Combo Navidad', corto: 'Combo', precio: 129 },
];

export const COLORES = [
  { id: 'naranja', nombre: 'Naranja', hex: '#FF6A2B' },
  { id: 'negro', nombre: 'Negro', hex: '#1E1C22' },
  { id: 'blanco', nombre: 'Blanco', hex: '#F2F1EE' },
  { id: 'rojo', nombre: 'Rojo', hex: '#D62828' },
  { id: 'verde', nombre: 'Verde', hex: '#2A9D4B' },
  { id: 'azul', nombre: 'Azul', hex: '#1F5FBF' },
  { id: 'rosa', nombre: 'Rosa', hex: '#F28AB2' },
  { id: 'dorado', nombre: 'Dorado', hex: '#C9A227' },
];

export const buscarProducto = (id) => PRODUCTOS.find((p) => p.id === id);
export const buscarColor = (id) => COLORES.find((c) => c.id === id);

// paquete de 3 piezas iguales con precio especial (igual que en el configurador)
const PAQUETE_3 = { llavero: 149, animalito: 179, esfera: 239 };

export function calcularTotal(productoId, cantidad) {
  const producto = buscarProducto(productoId);
  if (!producto || !(cantidad > 0)) return 0;
  const paquetes = PAQUETE_3[productoId] ? Math.floor(cantidad / 3) : 0;
  return paquetes * (PAQUETE_3[productoId] ?? 0) + (cantidad - paquetes * 3) * producto.precio;
}
