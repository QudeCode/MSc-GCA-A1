import { HttpClient } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import { Observable, map, tap } from 'rxjs';
import { LoginDTO, SesionDTO, Usuario } from '../model/usuario';

const CLAVE_TOKEN = 'reservas.token';

@Injectable({ providedIn: 'root' })
export class SesionService {
  private readonly http = inject(HttpClient);
  private readonly usuarioActual = signal<Usuario | null>(null);

  /** El usuario conectado, o null si no hay sesión o aún no se ha cargado. */
  readonly usuario = this.usuarioActual.asReadonly();

  token(): string | null {
    return localStorage.getItem(CLAVE_TOKEN);
  }

  haySesion(): boolean {
    return this.token() !== null;
  }

  iniciarSesion(datos: LoginDTO): Observable<Usuario> {
    return this.http.post<SesionDTO>('/api/auth/login', datos).pipe(
      tap((sesion) => {
        localStorage.setItem(CLAVE_TOKEN, sesion.token);
        this.usuarioActual.set(sesion.usuario);
      }),
      map((sesion) => sesion.usuario),
    );
  }

  /** Recupera el usuario del token guardado, por ejemplo al recargar la página. */
  cargarUsuario(): Observable<Usuario> {
    return this.http
      .get<Usuario>('/api/usuarios/yo')
      .pipe(tap((usuario) => this.usuarioActual.set(usuario)));
  }

  cerrarSesion(): void {
    localStorage.removeItem(CLAVE_TOKEN);
    this.usuarioActual.set(null);
  }
}
