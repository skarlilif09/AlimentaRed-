import { Component, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { TarjetaAlimento } from '../componentes/tarjeta-alimento';
import { mensajeError } from '../core/utilidades';
import { Estadisticas, Publicacion } from '../interfaces/modelos';
import { PublicacionesService } from '../services/publicaciones';

@Component({
  selector: 'app-inicio',
  imports: [RouterLink, TarjetaAlimento],
  templateUrl: './inicio.html',
})
export class Inicio {
  cifras = signal<Estadisticas | null>(null);
  recientes = signal<Publicacion[]>([]);
  error = signal('');

  constructor() {
    const servicio = inject(PublicacionesService);
    servicio.estadisticas().subscribe((datos) => this.cifras.set(datos));
    servicio.buscar({ por_pagina: 3 }).subscribe({
      next: (pagina) => this.recientes.set(pagina.items),
      error: (e) => this.error.set(mensajeError(e)),
    });
  }
}
