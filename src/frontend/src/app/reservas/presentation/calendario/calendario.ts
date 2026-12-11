import { Component, computed, input, output } from '@angular/core';
import { DiaOcupacion } from '../../model/reserva';
import { sumarMeses } from '../formato';

interface Celda {
  fecha: string;
  numero: number;
  /** En plazo: se puede elegir. */
  disponible: boolean;
  ocupado: boolean;
}

const DIAS_SEMANA = ['L', 'M', 'X', 'J', 'V', 'S', 'D'];
const NOMBRE_MES = new Intl.DateTimeFormat('es-ES', { month: 'long', year: 'numeric' });

/**
 * Calendario de un mes. Pinta en rojo los días ocupados del todo y solo deja
 * elegir los días en plazo (los que trae «dias»). No pide nada a la API.
 */
@Component({
  selector: 'app-calendario',
  templateUrl: './calendario.html',
  styleUrl: './calendario.css',
})
export class Calendario {
  /** Mes que se muestra, AAAA-MM. */
  readonly mes = input.required<string>();
  /** Días del mes en plazo, con su ocupación. Vacío mientras se cargan. */
  readonly dias = input.required<DiaOcupacion[]>();
  readonly seleccionada = input.required<string>();
  /** Primer y último mes a los que se puede navegar, AAAA-MM. */
  readonly mesMinimo = input.required<string>();
  readonly mesMaximo = input.required<string>();

  readonly elegirFecha = output<string>();
  readonly cambiarMes = output<string>();

  protected readonly diasSemana = DIAS_SEMANA;

  protected readonly titulo = computed(() => {
    const [anio, mes] = this.mes().split('-').map(Number);
    return NOMBRE_MES.format(new Date(anio, mes - 1, 1));
  });

  protected readonly hayAnterior = computed(() => this.mes() > this.mesMinimo());
  protected readonly haySiguiente = computed(() => this.mes() < this.mesMaximo());

  /** Huecos antes del día 1, para que la semana empiece en lunes. */
  protected readonly huecos = computed(() => {
    const [anio, mes] = this.mes().split('-').map(Number);
    const diaSemana = new Date(anio, mes - 1, 1).getDay(); // 0 = domingo
    return Array.from({ length: (diaSemana + 6) % 7 });
  });

  protected readonly celdas = computed<Celda[]>(() => {
    const [anio, mes] = this.mes().split('-').map(Number);
    const total = new Date(anio, mes, 0).getDate();
    const porFecha = new Map(this.dias().map((dia) => [dia.fecha, dia]));
    return Array.from({ length: total }, (_, i) => {
      const fecha = `${this.mes()}-${String(i + 1).padStart(2, '0')}`;
      const dia = porFecha.get(fecha);
      return { fecha, numero: i + 1, disponible: dia !== undefined, ocupado: dia?.ocupado ?? false };
    });
  });

  protected irAMes(desplazamiento: number): void {
    this.cambiarMes.emit(sumarMeses(this.mes(), desplazamiento));
  }
}
