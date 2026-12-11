export type TipoRecurso = 'SALA' | 'VEHICULO' | 'EQUIPO';

export type Modalidad = 'POR_HORAS' | 'DIA_COMPLETO';

export const TIPOS_RECURSO: TipoRecurso[] = ['SALA', 'VEHICULO', 'EQUIPO'];

export const ETIQUETAS_TIPO_RECURSO: Record<TipoRecurso, string> = {
  SALA: 'Sala',
  VEHICULO: 'Vehículo',
  EQUIPO: 'Equipo',
};

export const ETIQUETAS_MODALIDAD: Record<Modalidad, string> = {
  POR_HORAS: 'Por horas',
  DIA_COMPLETO: 'Día completo',
};

interface RecursoBase {
  id: number;
  nombre: string;
  descripcion: string;
  ubicacion: string;
  modalidad: Modalidad;
}

export interface Sala extends RecursoBase {
  tipo: 'SALA';
  capacidad: number;
}

export interface Vehiculo extends RecursoBase {
  tipo: 'VEHICULO';
  matricula: string;
}

export interface Equipo extends RecursoBase {
  tipo: 'EQUIPO';
  numero_serie: string;
}

/** Respuesta de GET /api/recursos (cada elemento) y de GET /api/recursos/{id}. */
export type Recurso = Sala | Vehiculo | Equipo;
