import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { TarjetaAlimento } from '../componentes/tarjeta-alimento';
import { DISTRITOS } from '../core/config';
import { mensajeError } from '../core/utilidades';
import { Categoria, Pagina } from '../interfaces/modelos';
import { PublicacionesService } from '../services/publicaciones';

@Component({
  selector: 'app-catalogo',
  imports: [FormsModule, TarjetaAlimento],
  templateUrl: './catalogo.html',
})
export class Catalogo {
  private servicio = inject(PublicacionesService);

  distritos = DISTRITOS;
  categorias = signal<Categoria[]>([]);
  resultado = signal<Pagina | null>(null);
  error = signal('');

  buscar = '';
  categoria_id = 0;
  distrito = '';

  constructor() {
    this.servicio.categorias().subscribe((lista) => this.categorias.set(lista));
    this.cargar(1);
  }

  cargar(pagina: number) {
    const { buscar, categoria_id, distrito } = this;
    this.servicio.buscar({ buscar, categoria_id, distrito, pagina }).subscribe({
      next: (datos) => {
        this.resultado.set(datos);
        this.error.set('');
      },
      error: (e) => this.error.set(mensajeError(e)),
    });
  }

  limpiar() {
    this.buscar = '';
    this.categoria_id = 0;
    this.distrito = '';
    this.cargar(1);
  }
}
