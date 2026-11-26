import { Component, DestroyRef, inject, signal } from '@angular/core';
import { NavigationEnd, Router, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { AuthService } from './services/auth';
import { SolicitudesService } from './services/solicitudes';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, RouterLink, RouterLinkActive],
  templateUrl: './app.html',
})
export class App {
  auth = inject(AuthService);
  solicitudes = inject(SolicitudesService);
  menuAbierto = signal(false);

  constructor() {
    // Los avisos se revisan al cambiar de pantalla y cada 30 segundos
    inject(Router).events.subscribe((evento) => {
      if (evento instanceof NavigationEnd) {
        this.menuAbierto.set(false);
        this.solicitudes.actualizarAvisos();
      }
    });
    const reloj = setInterval(() => this.solicitudes.actualizarAvisos(), 30000);
    inject(DestroyRef).onDestroy(() => clearInterval(reloj));
  }

  saltar(contenido: HTMLElement, evento: Event) {
    evento.preventDefault();
    contenido.focus();
  }
}
