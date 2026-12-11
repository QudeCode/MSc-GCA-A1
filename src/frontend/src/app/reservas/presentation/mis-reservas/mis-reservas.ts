import { Component, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { catchError, map, of, startWith } from 'rxjs';
import { mensajeDeError } from '../../../common/data/errores';
import { ReservasService } from '../../data/reservas.service';
import { ETIQUETAS_ESTADO_RESERVA, Reserva } from '../../model/reserva';
import { fechaLegible, horaCorta } from '../formato';

type EstadoLista =
  | { estado: 'cargando' }
  | { estado: 'listo'; reservas: Reserva[] }
  | { estado: 'error'; mensaje: string };

/** Las reservas del usuario conectado, tal como las ordena la API. Sin acciones todavía. */
@Component({
  selector: 'app-mis-reservas',
  templateUrl: './mis-reservas.html',
  styleUrl: './mis-reservas.css',
})
export class MisReservas {
  private readonly reservasService = inject(ReservasService);

  protected readonly etiquetasEstado = ETIQUETAS_ESTADO_RESERVA;
  protected readonly fechaLegible = fechaLegible;
  protected readonly horaCorta = horaCorta;

  protected readonly lista = toSignal(
    this.reservasService.mias().pipe(
      map((reservas): EstadoLista => ({ estado: 'listo', reservas })),
      catchError((error: unknown) =>
        of<EstadoLista>({ estado: 'error', mensaje: mensajeDeError(error) }),
      ),
      startWith<EstadoLista>({ estado: 'cargando' }),
    ),
    { initialValue: { estado: 'cargando' } as EstadoLista },
  );
}
