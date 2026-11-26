import { DatePipe } from '@angular/common';
import { Component, OnInit, inject, input, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { fotoDe, mensajeError } from '../core/utilidades';
import { Publicacion } from '../interfaces/modelos';
import { AuthService } from '../services/auth';
import { PublicacionesService } from '../services/publicaciones';
import { SolicitudesService } from '../services/solicitudes';

@Component({
  selector: 'app-detalle',
  imports: [DatePipe, FormsModule, RouterLink],
  templateUrl: './detalle.html',
})
export class Detalle implements OnInit {
  auth = inject(AuthService);
  private publicaciones = inject(PublicacionesService);
  private solicitudes = inject(SolicitudesService);

  id = input.required<string>();
  alimento = signal<Publicacion | null>(null);
  error = signal('');
  errorEnvio = signal('');
  enviada = signal(false);
  foto = fotoDe;

  cantidad = 1;
  mensaje = '';

  ngOnInit() {
    this.publicaciones.ver(this.id()).subscribe({
      next: (datos) => this.alimento.set(datos),
      error: (e) => this.error.set(mensajeError(e)),
    });
  }

  solicitar(alimento: Publicacion) {
    this.errorEnvio.set('');
    this.solicitudes.crear(alimento.id, this.cantidad, this.mensaje).subscribe({
      next: () => this.enviada.set(true),
      error: (e) => this.errorEnvio.set(mensajeError(e)),
    });
  }
}
