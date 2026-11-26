export type Rol = 'donante' | 'beneficiario' | 'administrador';

export interface Usuario {
  id: number;
  nombre: string;
  correo: string;
  rol: Rol;
  telefono: string;
  distrito: string;
  activo: boolean;
}

export interface Categoria {
  id: number;
  nombre: string;
}

export interface Publicacion {
  id: number;
  donante_id: number;
  donante: string;
  categoria_id: number;
  categoria: string;
  titulo: string;
  descripcion: string;
  cantidad_total: number;
  cantidad_disponible: number;
  unidad: string;
  fecha_vencimiento: string;
  limite_recojo: string;
  conservacion: string;
  requiere_refrigeracion: boolean;
  distrito: string;
  direccion_recojo: string | null;
  estado: string;
  imagen: string | null;
}

export interface Pagina {
  items: Publicacion[];
  total: number;
  pagina: number;
  paginas: number;
}

export interface Solicitud {
  id: number;
  publicacion_id: number;
  titulo: string;
  unidad: string;
  donante: string;
  beneficiario: string;
  cantidad: number;
  mensaje: string;
  estado: 'pendiente' | 'aceptada' | 'rechazada' | 'cancelada' | 'entregada';
  respuesta_nueva: boolean;
  creada_en: string;
  limite_recojo: string;
  direccion_recojo: string;
  whatsapp: string | null;
}

export interface Estadisticas {
  alimentos_disponibles: number;
  entregas_completadas: number;
  donantes: number;
}
