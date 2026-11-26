import { HttpErrorResponse } from '@angular/common/http';
import { Publicacion } from '../interfaces/modelos';
import { API_URL } from './config';

/** Foto subida por el donante o, si no hay, una foto de la categoría. */
export function fotoDe(pub: Publicacion): string {
  return pub.imagen ? `${API_URL}/fotos/${pub.imagen}` : `img/categoria-${pub.categoria_id}.jpg`;
}

const CAMPOS: Record<string, string> = {
  correo: 'correo electrónico',
  clave: 'contraseña',
  telefono: 'celular (9 dígitos, empieza en 9)',
  titulo: 'nombre del alimento (mínimo 3 letras)',
  descripcion: 'descripción (mínimo 10 letras)',
  cantidad_total: 'cantidad',
  fecha_vencimiento: 'fecha de vencimiento',
  limite_recojo: 'hasta cuándo se puede recoger',
  nombre: 'nombre (mínimo 3 letras)',
  conservacion: 'cómo conservarlo',
  direccion_recojo: 'dirección de recojo',
};

/** Convierte un error de la API en un mensaje que se entienda. */
export function mensajeError(error: HttpErrorResponse): string {
  if (error.status === 0) return 'No hay conexión con el servidor.';
  const detalle = error.error?.detail;
  if (typeof detalle === 'string') return detalle;
  if (Array.isArray(detalle) && detalle.length) {
    const primero = detalle[0];
    if (primero.type === 'value_error' && primero.loc.at(-1) !== 'correo') {
      return primero.msg.replace('Value error, ', '');
    }
    const campo = String(primero.loc.at(-1));
    return `Revisa el campo ${CAMPOS[campo] ?? campo}.`;
  }
  return 'Ocurrió un error. Inténtalo otra vez.';
}
