import { Component, input } from '@angular/core';
import { ETIQUETAS_MODALIDAD, ETIQUETAS_TIPO_RECURSO, Recurso } from '../../model/recurso';
import { DatoPropioPipe } from '../dato-propio.pipe';

/** Los datos de un recurso. No los pide a la API: los recibe. */
@Component({
  selector: 'app-ficha-recurso',
  imports: [DatoPropioPipe],
  templateUrl: './ficha-recurso.html',
  styleUrl: './ficha-recurso.css',
})
export class FichaRecurso {
  readonly recurso = input.required<Recurso>();

  protected readonly etiquetasTipo = ETIQUETAS_TIPO_RECURSO;
  protected readonly etiquetasModalidad = ETIQUETAS_MODALIDAD;
}
