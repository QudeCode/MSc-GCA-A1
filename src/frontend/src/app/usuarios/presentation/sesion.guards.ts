import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { catchError, map, of } from 'rxjs';
import { SesionService } from '../data/sesion.service';
import { Usuario } from '../model/usuario';

/** Para las rutas que exigen sesión: sin sesión, lleva al login. */
export const conSesionGuard: CanActivateFn = () => {
  const sesion = inject(SesionService);
  const router = inject(Router);

  if (!sesion.haySesion()) {
    return router.createUrlTree(['/login']);
  }
  if (sesion.usuario()) {
    return true;
  }
  // Hay token pero no usuario (se ha recargado la página): se recupera.
  // Si la API responde 401, el interceptor ya ha cerrado la sesión. Con
  // cualquier otro error (por ejemplo, el backend no contesta) se deja pasar.
  return sesion.cargarUsuario().pipe(
    map(() => true),
    catchError(() => of(sesion.haySesion() ? true : router.createUrlTree(['/login']))),
  );
};

/**
 * Para las rutas de responsables: sin sesión, lleva al login; con sesión de
 * trabajador, a la página de inicio. No sustituye a la API, que también lo exige.
 */
export const responsableGuard: CanActivateFn = () => {
  const sesion = inject(SesionService);
  const router = inject(Router);

  if (!sesion.haySesion()) {
    return router.createUrlTree(['/login']);
  }
  const comprobarRol = (usuario: Usuario | null) =>
    usuario?.rol === 'RESPONSABLE' ? true : router.createUrlTree(['/']);

  const usuario = sesion.usuario();
  if (usuario) {
    return comprobarRol(usuario);
  }
  // Tras recargar la página aún no se sabe el rol: se pide el usuario. Si no
  // se puede saber, no se deja pasar.
  return sesion.cargarUsuario().pipe(
    map(comprobarRol),
    catchError(() =>
      of(router.createUrlTree([sesion.haySesion() ? '/' : '/login'])),
    ),
  );
};

/** Para el login: con sesión, lleva a la página de inicio. */
export const sinSesionGuard: CanActivateFn = () => {
  const sesion = inject(SesionService);
  const router = inject(Router);
  return sesion.haySesion() ? router.createUrlTree(['/']) : true;
};
