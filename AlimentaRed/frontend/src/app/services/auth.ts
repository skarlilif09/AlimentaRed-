import { HttpClient } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { tap } from 'rxjs';
import { API_URL } from '../core/config';
import { Usuario } from '../interfaces/modelos';

interface Sesion {
  token: string;
  usuario: Usuario;
}

@Injectable({ providedIn: 'root' })
export class AuthService {
  private http = inject(HttpClient);
  private router = inject(Router);

  // La sesión se borra al cerrar la pestaña
  private sesion: Sesion | null = JSON.parse(sessionStorage.getItem('sesion') ?? 'null');
  readonly usuario = signal<Usuario | null>(this.sesion?.usuario ?? null);

  token(): string | null {
    return this.sesion?.token ?? null;
  }

  registrar(datos: object) {
    return this.http.post<Usuario>(`${API_URL}/auth/registro`, datos);
  }

  ingresar(correo: string, clave: string) {
    return this.http
      .post<Sesion>(`${API_URL}/auth/login`, { correo, clave })
      .pipe(tap((sesion) => this.guardar(sesion)));
  }

  actualizarPerfil(datos: object) {
    return this.http
      .put<Usuario>(`${API_URL}/auth/yo`, datos)
      .pipe(tap((usuario) => this.guardar({ token: this.token()!, usuario })));
  }

  cerrar(destino = '/') {
    this.sesion = null;
    sessionStorage.removeItem('sesion');
    this.usuario.set(null);
    this.router.navigateByUrl(destino);
  }

  /** Pantalla a la que llega cada rol al ingresar. */
  inicioDelRol(): string {
    const rutas = { donante: '/mi-panel', beneficiario: '/donaciones', administrador: '/administracion' };
    return rutas[this.usuario()!.rol];
  }

  private guardar(sesion: Sesion) {
    this.sesion = sesion;
    sessionStorage.setItem('sesion', JSON.stringify(sesion));
    this.usuario.set(sesion.usuario);
  }
}
