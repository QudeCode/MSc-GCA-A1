import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { catchError, throwError } from 'rxjs';
import { SesionService } from './sesion.service';

/**
 * Añade el token a las llamadas a la API. Si la API responde 401 a una
 * llamada con token, cierra la sesión y vuelve al login.
 */
export const sesionInterceptor: HttpInterceptorFn = (peticion, siguiente) => {
  const sesion = inject(SesionService);
  const router = inject(Router);
  const token = sesion.token();

  if (!token || !peticion.url.startsWith('/api/') || peticion.url === '/api/auth/login') {
    return siguiente(peticion);
  }

  const conToken = peticion.clone({ setHeaders: { Authorization: `Bearer ${token}` } });
  return siguiente(conToken).pipe(
    catchError((error: unknown) => {
      if (error instanceof HttpErrorResponse && error.status === 401) {
        sesion.cerrarSesion();
        router.navigate(['/login']);
      }
      return throwError(() => error);
    }),
  );
};
