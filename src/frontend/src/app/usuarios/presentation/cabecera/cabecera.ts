import { Component, inject } from '@angular/core';
import { Router } from '@angular/router';
import { SesionService } from '../../data/sesion.service';
import { ETIQUETAS_ROL } from '../../model/usuario';

@Component({
  selector: 'app-cabecera',
  templateUrl: './cabecera.html',
  styleUrl: './cabecera.css',
})
export class Cabecera {
  private readonly sesion = inject(SesionService);
  private readonly router = inject(Router);

  protected readonly usuario = this.sesion.usuario;
  protected readonly etiquetasRol = ETIQUETAS_ROL;

  protected cerrarSesion(): void {
    this.sesion.cerrarSesion();
    this.router.navigate(['/login']);
  }
}
