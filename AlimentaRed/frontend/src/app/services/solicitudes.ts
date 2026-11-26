import { HttpClient } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import { API_URL } from '../core/config';
import { Solicitud } from '../interfaces/modelos';
import { AuthService } from './auth';

@Injectable({ providedIn: 'root' })
export class SolicitudesService {
  private http = inject(HttpClient);
  private auth = inject(AuthService);
  private url = `${API_URL}/solicitudes`;

  /** Número que se muestra en el menú. */
  readonly avisos = signal(0);

  actualizarAvisos() {
    if (!this.auth.usuario()) {
      this.avisos.set(0);
      return;
    }
    this.http.get<{ total: number }>(`${this.url}/avisos`).subscribe({
      next: (r) => this.avisos.set(r.total),
      error: () => this.avisos.set(0),
    });
  }

  crear(publicacion_id: number, cantidad: number, mensaje: string) {
    return this.http.post<Solicitud>(this.url, { publicacion_id, cantidad, mensaje });
  }

  mias() {
    return this.http.get<Solicitud[]>(`${this.url}/mias`);
  }

  marcarVistas() {
    return this.http.post(`${this.url}/mias/vistas`, {});
  }

  recibidas() {
    return this.http.get<Solicitud[]>(`${this.url}/recibidas`);
  }

  cambiar(id: number, estado: string) {
    return this.http.patch<Solicitud>(`${this.url}/${id}`, { estado });
  }
}
