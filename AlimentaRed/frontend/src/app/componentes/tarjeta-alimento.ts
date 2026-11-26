import { DatePipe } from '@angular/common';
import { Component, input } from '@angular/core';
import { RouterLink } from '@angular/router';
import { fotoDe } from '../core/utilidades';
import { Publicacion } from '../interfaces/modelos';

@Component({
  selector: 'app-tarjeta-alimento',
  imports: [RouterLink, DatePipe],
  template: `
    @let a = alimento();
    <article class="tarjeta alimento">
      <img [src]="foto(a)" [alt]="a.titulo" />
      <div class="cuerpo">
        <span class="etiqueta">{{ a.categoria }}</span>
        <h3>{{ a.titulo }}</h3>
        <p><strong>{{ a.cantidad_disponible }} {{ a.unidad }}</strong> en {{ a.distrito }}</p>
        <p class="suave">Recoger hasta el {{ a.limite_recojo | date: "d 'de' MMMM, h:mm a" }}</p>
        <a class="boton ancho-total" [routerLink]="['/donaciones', a.id]">Ver detalles</a>
      </div>
    </article>
  `,
})
export class TarjetaAlimento {
  alimento = input.required<Publicacion>();
  foto = fotoDe;
}
