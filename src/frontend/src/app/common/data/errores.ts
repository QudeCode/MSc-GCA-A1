import { HttpErrorResponse } from '@angular/common/http';
import { ErrorDTO } from '../model/error';

/** Mensaje propio para cuando el backend no contesta. */
export const MENSAJE_SIN_CONEXION =
  'No se puede conectar con el servidor. Inténtalo de nuevo más tarde.';

function esErrorDTO(cuerpo: unknown): cuerpo is ErrorDTO {
  return (
    typeof cuerpo === 'object' &&
    cuerpo !== null &&
    typeof (cuerpo as ErrorDTO).codigo === 'string' &&
    typeof (cuerpo as ErrorDTO).mensaje === 'string'
  );
}

/** El mensaje de la API tal cual o, si no contestó, el mensaje genérico. */
export function mensajeDeError(error: unknown): string {
  if (error instanceof HttpErrorResponse && esErrorDTO(error.error)) {
    return error.error.mensaje;
  }
  return MENSAJE_SIN_CONEXION;
}
