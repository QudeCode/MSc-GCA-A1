import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { CrearReservaDTO, Ocupacion, OcupacionMes, Reserva } from '../model/reserva';

@Injectable({ providedIn: 'root' })
export class ReservasService {
  private readonly http = inject(HttpClient);

  /** La ocupación de un recurso en una fecha (AAAA-MM-DD). */
  ocupacion(idRecurso: number, fecha: string): Observable<Ocupacion> {
    return this.http.get<Ocupacion>(`/api/recursos/${idRecurso}/ocupacion`, {
      params: { fecha },
    });
  }

  /** Para cada día del mes (AAAA-MM) dentro del plazo, si está ocupado del todo. */
  ocupacionMes(idRecurso: number, mes: string): Observable<OcupacionMes> {
    return this.http.get<OcupacionMes>(`/api/recursos/${idRecurso}/ocupacion/mes`, {
      params: { mes },
    });
  }

  crear(datos: CrearReservaDTO): Observable<Reserva> {
    return this.http.post<Reserva>('/api/reservas', datos);
  }

  /** Las reservas del usuario conectado, de la fecha más reciente a la más antigua. */
  mias(): Observable<Reserva[]> {
    return this.http.get<Reserva[]>('/api/reservas/mias');
  }
}
