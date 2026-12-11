import { Component, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { catchError, map, of, startWith, switchMap } from 'rxjs';
import { mensajeDeError } from '../../../common/data/errores';
import { RecursosService } from '../../data/recursos.service';
import { ETIQUETAS_MODALIDAD, ETIQUETAS_TIPO_RECURSO, Recurso } from '../../model/recurso';
import { DatoPropioPipe } from '../dato-propio.pipe';

type EstadoDetalle =
  | { estado: 'cargando' }
  | { estado: 'listo'; recurso: Recurso }
  | { estado: 'error'; mensaje: string };

@Component({
  selector: 'app-detalle-recurso',
  imports: [RouterLink, DatoPropioPipe],
  templateUrl: './detalle-recurso.html',
  styleUrl: './detalle-recurso.css',
})
export class DetalleRecurso {
  private readonly recursosService = inject(RecursosService);
  private readonly ruta = inject(ActivatedRoute);

  protected readonly etiquetasTipo = ETIQUETAS_TIPO_RECURSO;
  protected readonly etiquetasModalidad = ETIQUETAS_MODALIDAD;

  protected readonly detalle = toSignal(
    this.ruta.paramMap.pipe(
      switchMap((parametros) =>
        this.recursosService.obtener(Number(parametros.get('id'))).pipe(
          map((recurso): EstadoDetalle => ({ estado: 'listo', recurso })),
          catchError((error: unknown) =>
            of<EstadoDetalle>({ estado: 'error', mensaje: mensajeDeError(error) }),
          ),
          startWith<EstadoDetalle>({ estado: 'cargando' }),
        ),
      ),
    ),
    { initialValue: { estado: 'cargando' } as EstadoDetalle },
  );
}
