import { Component, inject, signal } from '@angular/core';
import { mensajeError } from '../core/utilidades';
import { Publicacion, Usuario } from '../interfaces/modelos';
import { PublicacionesService } from '../services/publicaciones';
import { UsuariosService } from '../services/usuarios';

@Component({
  selector: 'app-administracion',
  templateUrl: './administracion.html',
})
export class Administracion {
  private usuariosApi = inject(UsuariosService);
  private publicacionesApi = inject(PublicacionesService);

  usuarios = signal<Usuario[]>([]);
  publicaciones = signal<Publicacion[]>([]);
  error = signal('');

  constructor() {
    this.cargar();
  }

  cargar() {
    this.usuariosApi.listar().subscribe((lista) => this.usuarios.set(lista));
    this.publicacionesApi.todas().subscribe((lista) => this.publicaciones.set(lista));
  }

  cambiarEstado(usuario: Usuario) {
    this.usuariosApi.cambiarEstado(usuario.id, !usuario.activo).subscribe({
      next: () => this.cargar(),
      error: (e) => this.error.set(mensajeError(e)),
    });
  }

  eliminar(pub: Publicacion) {
    if (!confirm(`¿Eliminar «${pub.titulo}»?`)) return;
    this.publicacionesApi.eliminar(pub.id).subscribe({
      next: () => this.cargar(),
      error: (e) => this.error.set(mensajeError(e)),
    });
  }
}
