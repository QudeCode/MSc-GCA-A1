import { Component, computed, inject, input, output, signal } from '@angular/core';
import { NonNullableFormBuilder, ReactiveFormsModule } from '@angular/forms';
import { mensajeDeError } from '../../../common/data/errores';
import { Recurso } from '../../../recursos/model/recurso';
import { ReservasService } from '../../data/reservas.service';
import {
  CrearReservaDTO,
  ETIQUETAS_ESTADO_RESERVA,
  HORA_APERTURA,
  HORA_CIERRE,
  Reserva,
} from '../../model/reserva';
import { horaEnPunto } from '../formato';

/** Formulario para reservar un recurso en una fecha. Avisa con «reservada» al crear la reserva. */
@Component({
  selector: 'app-formulario-reserva',
  imports: [ReactiveFormsModule],
  templateUrl: './formulario-reserva.html',
  styleUrl: './formulario-reserva.css',
})
export class FormularioReserva {
  private readonly reservasService = inject(ReservasService);

  readonly recurso = input.required<Recurso>();
  readonly fecha = input.required<string>();
  readonly reservada = output<Reserva>();

  protected readonly esSala = computed(() => this.recurso().modalidad === 'POR_HORAS');

  protected readonly horasInicio = rango(HORA_APERTURA, HORA_CIERRE - 1).map(horaEnPunto);
  protected readonly horasFin = rango(HORA_APERTURA + 1, HORA_CIERRE).map(horaEnPunto);

  protected readonly formulario = inject(NonNullableFormBuilder).group({
    motivo: '',
    horaInicio: '',
    horaFin: '',
  });

  protected readonly enviando = signal(false);
  protected readonly error = signal<string | null>(null);
  protected readonly exito = signal<string | null>(null);

  protected reservar(): void {
    if (this.enviando()) {
      return;
    }
    this.enviando.set(true);
    this.error.set(null);
    this.exito.set(null);

    // Se envía lo que haya escrito el usuario: las reglas las valida la API
    // y su mensaje se muestra tal cual.
    const { motivo, horaInicio, horaFin } = this.formulario.getRawValue();
    const datos: CrearReservaDTO = {
      recurso_id: this.recurso().id,
      fecha: this.fecha(),
      motivo,
      ...(this.esSala() && horaInicio ? { hora_inicio: horaInicio } : {}),
      ...(this.esSala() && horaFin ? { hora_fin: horaFin } : {}),
    };

    this.reservasService.crear(datos).subscribe({
      next: (reserva) => {
        this.exito.set(`Reserva creada. Estado: ${ETIQUETAS_ESTADO_RESERVA[reserva.estado]}.`);
        this.formulario.reset();
        this.enviando.set(false);
        this.reservada.emit(reserva);
      },
      error: (error: unknown) => {
        this.error.set(mensajeDeError(error));
        this.enviando.set(false);
      },
    });
  }
}

function rango(desde: number, hasta: number): number[] {
  return Array.from({ length: hasta - desde + 1 }, (_, i) => desde + i);
}
