import { Component, computed, inject, signal } from '@angular/core';
import { toObservable, toSignal } from '@angular/core/rxjs-interop';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { Observable, catchError, map, of, startWith, switchMap } from 'rxjs';
import { mensajeDeError } from '../../../common/data/errores';
import { RecursosService } from '../../../recursos/data/recursos.service';
import { Recurso } from '../../../recursos/model/recurso';
import { FichaRecurso } from '../../../recursos/presentation/ficha-recurso/ficha-recurso';
import { ReservasService } from '../../data/reservas.service';
import { DIAS_DE_ANTELACION, Ocupacion, OcupacionMes } from '../../model/reserva';
import { Calendario } from '../calendario/calendario';
import { FormularioReserva } from '../formulario-reserva/formulario-reserva';
import { VistaOcupacion } from '../ocupacion/ocupacion';
import { fechaIso, mesDe, sumarDias } from '../formato';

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
  imports: [RouterLink, FichaRecurso, Calendario, VistaOcupacion, FormularioReserva],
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
  /** Mes que muestra el calendario, AAAA-MM. Puede no ser el de la fecha elegida. */
  protected readonly mes = signal(mesDe(this.hoy));
  protected readonly mesMinimo = mesDe(this.hoy);
  protected readonly mesMaximo = mesDe(this.ultimoDia);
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

  // Días del mes que muestra el calendario. Se vuelve a pedir al cambiar de
  // mes o tras reservar, porque la reserva puede dejar un día lleno.
  protected readonly ocupacionMes = toSignal(
    toObservable(
      computed(() => ({ id: this.idRecurso(), mes: this.mes(), recarga: this.recargas() })),
    ).pipe(
      switchMap(({ id, mes }) =>
        comoCarga<OcupacionMes>(this.reservasService.ocupacionMes(id, mes)),
      ),
    ),
    { initialValue: CARGANDO as Carga<OcupacionMes> },
  );

  /** Días que recibe el calendario: vacío mientras carga o si falla. */
  protected readonly diasDelMes = computed(() => {
    const carga = this.ocupacionMes();
    return carga.estado === 'listo' ? carga.valor.dias : [];
  });

  protected cambiarFecha(valor: string): void {
    // El calendario solo deja elegir días en plazo; se comprueba por si acaso.
    if (valor >= this.hoy && valor <= this.ultimoDia) {
      this.fecha.set(valor);
    }
  }

  protected cambiarMes(mes: string): void {
    if (mes >= this.mesMinimo && mes <= this.mesMaximo) {
      this.mes.set(mes);
    }
  }

  protected refrescarOcupacion(): void {
    this.recargas.update((n) => n + 1);
  }
}
