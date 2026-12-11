import { Routes } from '@angular/router';
import { DetalleRecurso } from './recursos/presentation/detalle-recurso/detalle-recurso';
import { ListaRecursos } from './recursos/presentation/lista-recursos/lista-recursos';
import { Login } from './usuarios/presentation/login/login';
import { conSesionGuard, sinSesionGuard } from './usuarios/presentation/sesion.guards';

export const routes: Routes = [
  { path: 'login', component: Login, canActivate: [sinSesionGuard] },
  // La página de inicio es la lista de recursos.
  { path: '', pathMatch: 'full', redirectTo: 'recursos' },
  { path: 'recursos', component: ListaRecursos, canActivate: [conSesionGuard] },
  { path: 'recursos/:id', component: DetalleRecurso, canActivate: [conSesionGuard] },
  // Cualquier otra ruta va al inicio, que sin sesión lleva al login.
  { path: '**', redirectTo: '' },
];
