/** Respuesta de GET /api/salud. */
export interface SaludDTO {
  base_datos: boolean;
}

/** Lo que muestra la página de inicio. */
export interface EstadoSalud {
  api: boolean;
  baseDatos: boolean;
}
