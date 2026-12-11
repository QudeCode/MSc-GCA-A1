import { Component, inject, signal } from '@angular/core';
import { mensajeDeError } from '../../../common/data/errores';
import { ReservasService } from '../../data/reservas.service';
import { ETIQUETAS_ESTADO_RESERVA, Reserva } from '../../model/reserva';
import { fechaLegible, horasDe } from '../formato';

type EstadoLista =
  | { estado: 'cargando' }
  | { estado: 'listo'; reservas: Reserva[] }
  | { estado: 'error'; mensaje: string };

type Aviso = { tipo: 'exito' | 'error'; texto: string };

/** Las reservas del usuario conectado, tal como las ordena la API, con la opción de cancelar. */
@Component({
  selector: 'app-mis-reservas',
  templateUrl: './mis-reservas.html',
  styleUrl: './mis-reservas.css',
})
export class MisReservas {
  private readonly reservasService = inject(ReservasService);

  protected readonly etiquetasEstado = ETIQUETAS_ESTADO_RESERVA;
  protected readonly fechaLegible = fechaLegible;
  protected readonly horasDe = horasDe;

  protected readonly lista = signal<EstadoLista>({ estado: 'cargando' });
  /** Resultado de la última acción. */
  protected readonly aviso = signal<Aviso | null>(null);
  /** Id de la reserva que se está cancelando, para desactivar su botón. */
  protected readonly cancelando = signal<number | null>(null);

  constructor() {
    this.cargar();
  }

  protected cancelar(reserva: Reserva): void {
    this.cancelando.set(reserva.id);
    this.aviso.set(null);
    this.reservasService.cancelar(reserva.id).subscribe({
      next: () => {
        this.aviso.set({ tipo: 'exito', texto: `Reserva de ${reserva.recurso_nombre} cancelada.` });
        this.cancelando.set(null);
        this.cargar();
      },
      error: (error: unknown) => {
        this.aviso.set({ tipo: 'error', texto: mensajeDeError(error) });
        this.cancelando.set(null);
        // La reserva puede haber cambiado (p. ej., ya ha empezado): se refresca igual.
        this.cargar();
      },
    });
  }

  /** Pide la lista. Al refrescar, la tabla anterior sigue a la vista hasta que llega la nueva. */
  private cargar(): void {
    this.reservasService.mias().subscribe({
      next: (reservas) => this.lista.set({ estado: 'listo', reservas }),
      error: (error: unknown) => this.lista.set({ estado: 'error', mensaje: mensajeDeError(error) }),
    });
  }
}
