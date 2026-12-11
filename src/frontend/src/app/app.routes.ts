import { Routes } from '@angular/router';
import { Inicio } from './common/presentation/inicio/inicio';
import { Login } from './usuarios/presentation/login/login';
import { conSesionGuard, sinSesionGuard } from './usuarios/presentation/sesion.guards';

export const routes: Routes = [
  { path: 'login', component: Login, canActivate: [sinSesionGuard] },
  { path: '', component: Inicio, canActivate: [conSesionGuard] },
  // Cualquier otra ruta va al inicio, que sin sesión lleva al login.
  { path: '**', redirectTo: '' },
];
