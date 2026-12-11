import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { CrearReservaDTO, Ocupacion, Reserva } from '../model/reserva';

@Injectable({ providedIn: 'root' })
export class ReservasService {
  private readonly http = inject(HttpClient);

  /** La ocupación de un recurso en una fecha (AAAA-MM-DD). */
  ocupacion(idRecurso: number, fecha: string): Observable<Ocupacion> {
    return this.http.get<Ocupacion>(`/api/recursos/${idRecurso}/ocupacion`, {
      params: { fecha },
    });
  }

  crear(datos: CrearReservaDTO): Observable<Reserva> {
    return this.http.post<Reserva>('/api/reservas', datos);
  }
}
