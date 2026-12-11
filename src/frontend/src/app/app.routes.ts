import { Routes } from '@angular/router';
import { ListaRecursos } from './recursos/presentation/lista-recursos/lista-recursos';
import { MisReservas } from './reservas/presentation/mis-reservas/mis-reservas';
import { PaginaRecurso } from './reservas/presentation/pagina-recurso/pagina-recurso';
import { Pendientes } from './reservas/presentation/pendientes/pendientes';
import { Login } from './usuarios/presentation/login/login';
import {
  conSesionGuard,
  responsableGuard,
  sinSesionGuard,
} from './usuarios/presentation/sesion.guards';

export const routes: Routes = [
  { path: 'login', component: Login, canActivate: [sinSesionGuard] },
  // La página de inicio es la lista de recursos.
  { path: '', pathMatch: 'full', redirectTo: 'recursos' },
  { path: 'recursos', component: ListaRecursos, canActivate: [conSesionGuard] },
  // La página de un recurso vive en reservas: compone su ficha, la ocupación y el formulario.
  { path: 'recursos/:id', component: PaginaRecurso, canActivate: [conSesionGuard] },
  { path: 'mis-reservas', component: MisReservas, canActivate: [conSesionGuard] },
  // Solo responsables: a un trabajador que escriba la ruta lo devuelve al inicio.
  { path: 'pendientes', component: Pendientes, canActivate: [responsableGuard] },
  // Cualquier otra ruta va al inicio, que sin sesión lleva al login.
  { path: '**', redirectTo: '' },
];
