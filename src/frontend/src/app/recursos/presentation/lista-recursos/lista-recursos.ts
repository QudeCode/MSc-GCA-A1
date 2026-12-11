import { Component, inject, signal } from '@angular/core';
import { toObservable, toSignal } from '@angular/core/rxjs-interop';
import { RouterLink } from '@angular/router';
import { catchError, map, of, startWith, switchMap } from 'rxjs';
import { mensajeDeError } from '../../../common/data/errores';
import { RecursosService } from '../../data/recursos.service';
import { ETIQUETAS_TIPO_RECURSO, Recurso, TIPOS_RECURSO, TipoRecurso } from '../../model/recurso';
import { DatoPropioPipe } from '../dato-propio.pipe';

type EstadoLista =
  | { estado: 'cargando' }
  | { estado: 'listo'; recursos: Recurso[] }
  | { estado: 'error'; mensaje: string };

@Component({
  selector: 'app-lista-recursos',
  imports: [RouterLink, DatoPropioPipe],
  templateUrl: './lista-recursos.html',
  styleUrl: './lista-recursos.css',
})
export class ListaRecursos {
  private readonly recursosService = inject(RecursosService);

  protected readonly tipos = TIPOS_RECURSO;
  protected readonly etiquetasTipo = ETIQUETAS_TIPO_RECURSO;

  /** Tipo elegido en el filtro; null es «todos». */
  protected readonly tipo = signal<TipoRecurso | null>(null);

  // Cada cambio del filtro pide la lista a la API; switchMap descarta la
  // respuesta anterior si aún no había llegado.
  protected readonly lista = toSignal(
    toObservable(this.tipo).pipe(
      switchMap((tipo) =>
        this.recursosService.listar(tipo).pipe(
          map((recursos): EstadoLista => ({ estado: 'listo', recursos })),
          catchError((error: unknown) =>
            of<EstadoLista>({ estado: 'error', mensaje: mensajeDeError(error) }),
          ),
          startWith<EstadoLista>({ estado: 'cargando' }),
        ),
      ),
    ),
    { initialValue: { estado: 'cargando' } as EstadoLista },
  );

  protected cambiarTipo(tipo: TipoRecurso | null): void {
    this.tipo.set(tipo);
  }
}
