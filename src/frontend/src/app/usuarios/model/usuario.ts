export type Rol = 'TRABAJADOR' | 'RESPONSABLE';

export const ETIQUETAS_ROL: Record<Rol, string> = {
  TRABAJADOR: 'Trabajador',
  RESPONSABLE: 'Responsable',
};

/** Respuesta de GET /api/usuarios/yo y parte de la del login. */
export interface Usuario {
  id: number;
  usuario: string;
  nombre: string;
  rol: Rol;
}

/** Cuerpo de POST /api/auth/login. */
export interface LoginDTO {
  usuario: string;
  contrasena: string;
}

/** Respuesta de POST /api/auth/login. */
export interface SesionDTO {
  token: string;
  usuario: Usuario;
}
