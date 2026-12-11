import { Modalidad, TipoRecurso } from '../../recursos/model/recurso';

export type EstadoReserva = 'PENDIENTE' | 'APROBADA' | 'RECHAZADA' | 'CANCELADA';

export const ETIQUETAS_ESTADO_RESERVA: Record<EstadoReserva, string> = {
  PENDIENTE: 'Pendiente de aprobación',
  APROBADA: 'Aprobada',
  RECHAZADA: 'Rechazada',
  CANCELADA: 'Cancelada',
};

// Reflejan reglas del backend solo para ofrecer opciones razonables en los
// formularios. Quien decide es la API, que es la que valida.
export const HORA_APERTURA = 8;
export const HORA_CIERRE = 20;
export const DIAS_DE_ANTELACION = 30;

/** Un tramo de una hora en una sala; en vehículos y equipos, el día entero (horas a null). */
export interface Tramo {
  hora_inicio: string | null;
  hora_fin: string | null;
  libre: boolean;
}

/** Respuesta de GET /api/recursos/{id}/ocupacion. */
export interface Ocupacion {
  fecha: string;
  modalidad: Modalidad;
  tramos: Tramo[];
}

/** Un día del mes: ocupado si no le queda ningún tramo libre. */
export interface DiaOcupacion {
  fecha: string;
  ocupado: boolean;
}

/** Respuesta de GET /api/recursos/{id}/ocupacion/mes. Solo trae los días en plazo. */
export interface OcupacionMes {
  mes: string;
  modalidad: Modalidad;
  dias: DiaOcupacion[];
}

/** Cuerpo de POST /api/reservas. Las horas, solo en las salas. */
export interface CrearReservaDTO {
  recurso_id: number;
  fecha: string;
  motivo: string;
  hora_inicio?: string;
  hora_fin?: string;
}

/** Respuesta de POST /api/reservas y de cada elemento de GET /api/reservas/mias. */
export interface Reserva {
  id: number;
  recurso_id: number;
  recurso_nombre: string;
  recurso_tipo: TipoRecurso;
  fecha: string;
  hora_inicio: string | null;
  hora_fin: string | null;
  motivo: string;
  estado: EstadoReserva;
  motivo_rechazo: string | null;
  creada_en: string;
  se_puede_cancelar: boolean;
}

/** Cada elemento de GET /api/reservas/pendientes: la reserva y quién la pidió. */
export interface Pendiente extends Reserva {
  solicitante_id: number;
  solicitante_nombre: string;
}
