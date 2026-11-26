import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { DISTRITOS } from '../core/config';
import { mensajeError } from '../core/utilidades';
import { AuthService } from '../services/auth';

@Component({
  selector: 'app-perfil',
  imports: [FormsModule],
  templateUrl: './perfil.html',
})
export class Perfil {
  auth = inject(AuthService);
  distritos = DISTRITOS;
  mensaje = signal('');
  error = signal('');

  datos = {
    nombre: this.auth.usuario()!.nombre,
    telefono: this.auth.usuario()!.telefono,
    distrito: this.auth.usuario()!.distrito,
  };

  guardar() {
    this.mensaje.set('');
    this.error.set('');
    this.auth.actualizarPerfil(this.datos).subscribe({
      next: () => this.mensaje.set('Tus datos se guardaron.'),
      error: (e) => this.error.set(mensajeError(e)),
    });
  }
}
