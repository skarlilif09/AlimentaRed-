import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import { DISTRITOS } from '../core/config';
import { mensajeError } from '../core/utilidades';
import { AuthService } from '../services/auth';

@Component({
  selector: 'app-acceso',
  imports: [FormsModule],
  templateUrl: './acceso.html',
})
export class Acceso {
  private auth = inject(AuthService);
  private router = inject(Router);

  distritos = DISTRITOS;
  errorIngreso = signal('');
  errorRegistro = signal('');
  verClave = false;

  ingreso = { correo: '', clave: '' };
  nuevo = {
    rol: inject(ActivatedRoute).snapshot.queryParamMap.get('rol') === 'donante' ? 'donante' : 'beneficiario',
    nombre: '', correo: '', telefono: '', distrito: 'Huancayo', clave: '', repetir: '', acepta_datos: false,
  };

  ingresar() {
    this.errorIngreso.set('');
    this.auth.ingresar(this.ingreso.correo, this.ingreso.clave).subscribe({
      next: () => this.router.navigateByUrl(this.auth.inicioDelRol()),
      error: (e) => this.errorIngreso.set(mensajeError(e)),
    });
  }

  registrar() {
    this.errorRegistro.set('');
    const { repetir, ...datos } = this.nuevo;
    if (datos.clave !== repetir) {
      this.errorRegistro.set('Las contraseñas no coinciden.');
      return;
    }
    if (!datos.acepta_datos) {
      this.errorRegistro.set('Debes aceptar el uso de tus datos.');
      return;
    }
    this.auth.registrar(datos).subscribe({
      next: () => {
        this.ingreso = { correo: datos.correo, clave: datos.clave };
        this.ingresar();
      },
      error: (e) => this.errorRegistro.set(mensajeError(e)),
    });
  }
}
