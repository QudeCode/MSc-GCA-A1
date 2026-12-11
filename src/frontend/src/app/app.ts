import { Component, inject } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { SesionService } from './usuarios/data/sesion.service';
import { Cabecera } from './usuarios/presentation/cabecera/cabecera';

@Component({
  imports: [RouterOutlet, Cabecera],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App {
  private readonly sesion = inject(SesionService);

  protected readonly usuario = this.sesion.usuario;
}
