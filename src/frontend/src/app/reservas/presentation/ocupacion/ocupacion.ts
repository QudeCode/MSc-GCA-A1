import { Component, input } from '@angular/core';
import { Ocupacion } from '../../model/reserva';
import { horaCorta } from '../formato';

/** Muestra la ocupación que recibe: los tramos de una sala, o el día entero. */
@Component({
  selector: 'app-ocupacion',
  templateUrl: './ocupacion.html',
  styleUrl: './ocupacion.css',
})
export class VistaOcupacion {
  readonly ocupacion = input.required<Ocupacion>();

  protected readonly horaCorta = horaCorta;
}
