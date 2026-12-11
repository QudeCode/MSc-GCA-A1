import { Pipe, PipeTransform } from '@angular/core';
import { Recurso } from '../model/recurso';

/** El dato propio del tipo de recurso, con su etiqueta. */
@Pipe({ name: 'datoPropio' })
export class DatoPropioPipe implements PipeTransform {
  transform(recurso: Recurso): string {
    switch (recurso.tipo) {
      case 'SALA':
        return `Capacidad: ${recurso.capacidad} personas`;
      case 'VEHICULO':
        return `Matrícula: ${recurso.matricula}`;
      case 'EQUIPO':
        return `Número de serie: ${recurso.numero_serie}`;
    }
  }
}
