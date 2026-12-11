import { Component, computed, inject, signal } from '@angular/core';
import { toObservable, toSignal } from '@angular/core/rxjs-interop';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { Observable, catchError, map, of, startWith, switchMap } from 'rxjs';
import { mensajeDeError } from '../../../common/data/errores';
import { RecursosService } from '../../../recursos/data/recursos.service';
import { Recurso } from '../../../recursos/model/recurso';
import { FichaRecurso } from '../../../recursos/presentation/ficha-recurso/ficha-recurso';
import { ReservasService } from '../../data/reservas.service';
import { DIAS_DE_ANTELACION, Ocupacion } from '../../model/reserva';
import { FormularioReserva } from '../formulario-reserva/formulario-reserva';
import { VistaOcupacion } from '../ocupacion/ocupacion';
import { fechaIso, sumarDias } from '../formato';

type Carga<T> =
  | { estado: 'cargando' }
  | { estado: 'listo'; valor: T }
  | { estado: 'error'; mensaje: string };

const CARGANDO = { estado: 'cargando' } as const;

/** Convierte una petición en su estado de carga: cargando, listo o error con su mensaje. */
function comoCarga<T>(peticion: Observable<T>): Observable<Carga<T>> {
  return peticion.pipe(
    map((valor): Carga<T> => ({ estado: 'listo', valor })),
    catchError((error: unknown) => of<Carga<T>>({ estado: 'error', mensaje: mensajeDeError(error) })),
    startWith<Carga<T>>(CARGANDO),
  );
}

/**
 * Página de /recursos/:id. Vive en reservas porque compone la ficha del
 * recurso (de recursos) con la ocupación y el formulario (de reservas).
 */
@Component({
  selector: 'app-pagina-recurso',
  imports: [RouterLink, FichaRecurso, VistaOcupacion, FormularioReserva],
  templateUrl: './pagina-recurso.html',
  styleUrl: './pagina-recurso.css',
})
export class PaginaRecurso {
  private readonly recursosService = inject(RecursosService);
  private readonly reservasService = inject(ReservasService);
  private readonly ruta = inject(ActivatedRoute);

  /** Fechas que se pueden elegir: de hoy a dentro de 30 días, según el reloj del navegador. */
  protected readonly hoy = fechaIso(new Date());
  protected readonly ultimoDia = fechaIso(sumarDias(new Date(), DIAS_DE_ANTELACION));

  protected readonly fecha = signal(this.hoy);
  private readonly recargas = signal(0);

  private readonly idRecurso = toSignal(
    this.ruta.paramMap.pipe(map((parametros) => Number(parametros.get('id')))),
    { requireSync: true },
  );

  protected readonly recurso = toSignal(
    toObservable(this.idRecurso).pipe(
      switchMap((id) => comoCarga<Recurso>(this.recursosService.obtener(id))),
    ),
    { initialValue: CARGANDO as Carga<Recurso> },
  );

  // Se vuelve a pedir al cambiar el recurso, la fecha o tras reservar.
  protected readonly ocupacion = toSignal(
    toObservable(
      computed(() => ({ id: this.idRecurso(), fecha: this.fecha(), recarga: this.recargas() })),
    ).pipe(
      switchMap(({ id, fecha }) =>
        comoCarga<Ocupacion>(this.reservasService.ocupacion(id, fecha)),
      ),
    ),
    { initialValue: CARGANDO as Carga<Ocupacion> },
  );

  protected cambiarFecha(valor: string): void {
    // El navegador deja escribir fechas fuera de min y max: se ignoran.
    if (valor && valor >= this.hoy && valor <= this.ultimoDia) {
      this.fecha.set(valor);
    }
  }

  protected refrescarOcupacion(): void {
    this.recargas.update((n) => n + 1);
  }
}
