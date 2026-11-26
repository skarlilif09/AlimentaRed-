import { Component, OnInit, inject, input, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { DISTRITOS, UNIDADES } from '../core/config';
import { mensajeError } from '../core/utilidades';
import { Categoria } from '../interfaces/modelos';
import { AuthService } from '../services/auth';
import { PublicacionesService } from '../services/publicaciones';

@Component({
  selector: 'app-formulario-alimento',
  imports: [FormsModule, RouterLink],
  templateUrl: './formulario-alimento.html',
})
export class FormularioAlimento implements OnInit {
  private servicio = inject(PublicacionesService);
  private router = inject(Router);

  id = input<string>(); // solo existe al editar
  distritos = DISTRITOS;
  unidades = UNIDADES;
  categorias = signal<Categoria[]>([]);
  error = signal('');
  enviando = signal(false);
  cargado = signal(false);

  hoy = new Date().toLocaleDateString('en-CA'); // formato año-mes-día
  archivo: File | null = null;
  datos = {
    titulo: '', categoria_id: 1, descripcion: '', cantidad_total: 1, unidad: 'unidades',
    fecha_vencimiento: '', limite_recojo: '', conservacion: '', requiere_refrigeracion: false,
    distrito: inject(AuthService).usuario()!.distrito, direccion_recojo: '', declara_buen_estado: false,
  };

  ngOnInit() {
    this.servicio.categorias().subscribe((lista) => this.categorias.set(lista));
    const id = this.id();
    if (!id) {
      this.cargado.set(true);
      return;
    }
    this.servicio.ver(id).subscribe({
      next: (a) => {
        this.datos = {
          titulo: a.titulo, categoria_id: a.categoria_id, descripcion: a.descripcion,
          cantidad_total: a.cantidad_total, unidad: a.unidad, fecha_vencimiento: a.fecha_vencimiento,
          limite_recojo: a.limite_recojo.slice(0, 16), conservacion: a.conservacion,
          requiere_refrigeracion: a.requiere_refrigeracion, distrito: a.distrito,
          direccion_recojo: a.direccion_recojo ?? '', declara_buen_estado: false,
        };
        this.cargado.set(true);
      },
      error: (e) => this.error.set(mensajeError(e)),
    });
  }

  elegirFoto(evento: Event) {
    this.archivo = (evento.target as HTMLInputElement).files?.[0] ?? null;
    this.error.set(this.archivo && this.archivo.size > 3 * 1024 * 1024 ? 'La foto no puede pesar más de 3 MB.' : '');
  }

  guardar() {
    this.error.set('');
    if (!this.datos.declara_buen_estado) {
      this.error.set('Debes declarar que el alimento está en buen estado.');
      return;
    }
    this.enviando.set(true);
    const id = this.id();
    const peticion = id ? this.servicio.actualizar(id, this.datos) : this.servicio.crear(this.datos);
    peticion.subscribe({
      next: (alimento) => this.guardarFoto(alimento.id),
      error: (e) => this.fallo(mensajeError(e)),
    });
  }

  private guardarFoto(id: number) {
    if (!this.archivo) {
      this.router.navigateByUrl('/mi-panel');
      return;
    }
    this.servicio.subirFoto(id, this.archivo).subscribe({
      next: () => this.router.navigateByUrl('/mi-panel'),
      // El alimento ya quedó guardado: se pasa a editar para no duplicarlo
      error: (e) => {
        this.fallo(`El alimento se guardó, pero la foto no: ${mensajeError(e)}`);
        this.router.navigate(['/mi-panel/editar', id]);
      },
    });
  }

  private fallo(mensaje: string) {
    this.error.set(mensaje);
    this.enviando.set(false);
  }
}
