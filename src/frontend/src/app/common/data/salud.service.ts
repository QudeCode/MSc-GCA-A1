import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable, catchError, map, of } from 'rxjs';
import { EstadoSalud, SaludDTO } from '../model/salud';

@Injectable({ providedIn: 'root' })
export class SaludService {
  private readonly http = inject(HttpClient);

  consultar(): Observable<EstadoSalud> {
    return this.http.get<SaludDTO>('/api/salud').pipe(
      map((salud) => ({ api: true, baseDatos: salud.base_datos })),
      catchError((error: HttpErrorResponse) => {
        // Con 503 la API responde, pero la base de datos no.
        const apiResponde = error.status === 503 && error.error?.base_datos === false;
        return of({ api: apiResponde, baseDatos: false });
      }),
    );
  }
}
