import { Component, inject, signal } from '@angular/core';
import { Observable } from 'rxjs';
import { mensajeDeError } from '../../../common/data/errores';
import { ReservasService } from '../../data/reservas.service';
import { Pendiente, Reserva } from '../../model/reserva';
import { fechaLegible, horasDe } from '../formato';

type EstadoLista =
  | { estado: 'cargando' }
  | { estado: 'listo'; pendientes: Pendiente[] }
  | { estado: 'error'; mensaje: string };

type Aviso = { tipo: 'exito' | 'error'; texto: string };

/**
 * Las reservas pendientes de todos, para aprobarlas o rechazarlas. Solo para
 * responsables: lo exige la ruta (responsableGuard) y, sobre todo, la API.
 */
@Component({
  selector: 'app-pendientes',
  templateUrl: './pendientes.html',
  styleUrl: './pendientes.css',
})
export class Pendientes {
  private readonly reservasService = inject(ReservasService);

  protected readonly fechaLegible = fechaLegible;
  protected readonly horasDe = horasDe;

  protected readonly lista = signal<EstadoLista>({ estado: 'cargando' });
  protected readonly aviso = signal<Aviso | null>(null);
  /** Id de la reserva sobre la que hay una acción en curso. */
  protected readonly enCurso = signal<number | null>(null);
  /** Id de la reserva cuyo formulario de rechazo está abierto, y su motivo. */
  protected readonly rechazando = signal<number | null>(null);
  protected readonly motivoRechazo = signal('');

  constructor() {
    this.cargar();
  }

  protected aprobar(pendiente: Pendiente): void {
    this.ejecutar(
      pendiente,
      this.reservasService.aprobar(pendiente.id),
      `Reserva de ${pendiente.solicitante_nombre} aprobada.`,
    );
  }

  protected abrirRechazo(pendiente: Pendiente): void {
    this.rechazando.set(pendiente.id);
    this.motivoRechazo.set('');
    this.aviso.set(null);
  }

  protected cerrarRechazo(): void {
    this.rechazando.set(null);
  }

  protected confirmarRechazo(pendiente: Pendiente): void {
    // El motivo lo valida la API; si falta o es largo, se muestra su mensaje.
    this.ejecutar(
      pendiente,
      this.reservasService.rechazar(pendiente.id, this.motivoRechazo()),
      `Reserva de ${pendiente.solicitante_nombre} rechazada.`,
    );
  }

  /** Lanza una acción y, acabe bien o mal, muestra el resultado y refresca la lista. */
  private ejecutar(pendiente: Pendiente, accion: Observable<Reserva>, exito: string): void {
    this.enCurso.set(pendiente.id);
    this.aviso.set(null);
    accion.subscribe({
      next: () => {
        this.aviso.set({ tipo: 'exito', texto: exito });
        this.rechazando.set(null);
        this.enCurso.set(null);
        this.cargar();
      },
      error: (error: unknown) => {
        this.aviso.set({ tipo: 'error', texto: mensajeDeError(error) });
        this.enCurso.set(null);
        this.cargar();
      },
    });
  }

  private cargar(): void {
    this.reservasService.pendientes().subscribe({
      next: (pendientes) => this.lista.set({ estado: 'listo', pendientes }),
      error: (error: unknown) => this.lista.set({ estado: 'error', mensaje: mensajeDeError(error) }),
    });
  }
}
