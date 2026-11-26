import { DatePipe } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { fotoDe, mensajeError } from '../core/utilidades';
import { Publicacion, Solicitud } from '../interfaces/modelos';
import { AuthService } from '../services/auth';
import { PublicacionesService } from '../services/publicaciones';
import { SolicitudesService } from '../services/solicitudes';

@Component({
  selector: 'app-panel-donante',
  imports: [DatePipe, RouterLink],
  templateUrl: './panel-donante.html',
})
export class PanelDonante {
  auth = inject(AuthService);
  private publicaciones = inject(PublicacionesService);
  private solicitudes = inject(SolicitudesService);

  alimentos = signal<Publicacion[]>([]);
  recibidas = signal<Solicitud[]>([]);
  pestana = signal<'alimentos' | 'solicitudes'>('alimentos');
  error = signal('');
  foto = fotoDe;

  constructor() {
    this.cargar();
  }

  contar(estado: string): number {
    return this.recibidas().filter((s) => s.estado === estado).length;
  }

  activas(): number {
    return this.alimentos().filter((a) => a.estado !== 'entregada').length;
  }

  cargar() {
    this.publicaciones.mias().subscribe((lista) => this.alimentos.set(lista));
    this.solicitudes.recibidas().subscribe((lista) => this.recibidas.set(lista));
    this.solicitudes.actualizarAvisos();
  }

  eliminar(alimento: Publicacion) {
    if (!confirm(`¿Eliminar «${alimento.titulo}»?`)) return;
    this.publicaciones.eliminar(alimento.id).subscribe({
      next: () => this.cargar(),
      error: (e) => this.error.set(mensajeError(e)),
    });
  }

  cambiar(solicitud: Solicitud, estado: string) {
    this.error.set('');
    this.solicitudes.cambiar(solicitud.id, estado).subscribe({
      next: () => this.cargar(),
      error: (e) => this.error.set(mensajeError(e)),
    });
  }
}
