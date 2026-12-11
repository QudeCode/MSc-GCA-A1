import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { Recurso, TipoRecurso } from '../model/recurso';

@Injectable({ providedIn: 'root' })
export class RecursosService {
  private readonly http = inject(HttpClient);

  /** Los recursos activos, de un tipo o de todos. */
  listar(tipo: TipoRecurso | null): Observable<Recurso[]> {
    return this.http.get<Recurso[]>('/api/recursos', { params: tipo ? { tipo } : {} });
  }

  obtener(id: number): Observable<Recurso> {
    return this.http.get<Recurso>(`/api/recursos/${id}`);
  }
}
