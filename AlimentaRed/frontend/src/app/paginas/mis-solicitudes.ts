import { DatePipe } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { mensajeError } from '../core/utilidades';
import { Solicitud } from '../interfaces/modelos';
import { SolicitudesService } from '../services/solicitudes';

@Component({
  selector: 'app-mis-solicitudes',
  imports: [DatePipe, RouterLink],
  templateUrl: './mis-solicitudes.html',
})
export class MisSolicitudes {
  private servicio = inject(SolicitudesService);

  lista = signal<Solicitud[]>([]);
  error = signal('');

  constructor() {
    this.cargar();
  }

  cargar() {
    this.servicio.mias().subscribe((datos) => {
      this.lista.set(datos);
      // Al entrar se dan por vistas las respuestas
      this.servicio.marcarVistas().subscribe(() => this.servicio.actualizarAvisos());
    });
  }

  cancelar(solicitud: Solicitud) {
    if (!confirm('¿Cancelar la solicitud?')) return;
    this.servicio.cambiar(solicitud.id, 'cancelada').subscribe({
      next: () => this.cargar(),
      error: (e) => this.error.set(mensajeError(e)),
    });
  }
}
