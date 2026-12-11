import { Component, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { SaludService } from '../../data/salud.service';

@Component({
  selector: 'app-inicio',
  templateUrl: './inicio.html',
  styleUrl: './inicio.css',
})
export class Inicio {
  private readonly saludService = inject(SaludService);

  /** Vale undefined mientras se espera la respuesta. */
  protected readonly estado = toSignal(this.saludService.consultar());
}
