import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { API_URL } from '../core/config';
import { Categoria, Estadisticas, Pagina, Publicacion } from '../interfaces/modelos';

@Injectable({ providedIn: 'root' })
export class PublicacionesService {
  private http = inject(HttpClient);
  private url = `${API_URL}/publicaciones`;

  categorias() {
    return this.http.get<Categoria[]>(`${API_URL}/categorias`);
  }

  estadisticas() {
    return this.http.get<Estadisticas>(`${API_URL}/estadisticas`);
  }

  buscar(filtros: Record<string, string | number>) {
    let params = new HttpParams();
    for (const [nombre, valor] of Object.entries(filtros)) {
      if (valor) params = params.set(nombre, valor);
    }
    return this.http.get<Pagina>(this.url, { params });
  }

  ver(id: number | string) {
    return this.http.get<Publicacion>(`${this.url}/${id}`);
  }

  mias() {
    return this.http.get<Publicacion[]>(`${this.url}/mias`);
  }

  todas() {
    return this.http.get<Publicacion[]>(`${this.url}/todas`);
  }

  crear(datos: object) {
    return this.http.post<Publicacion>(this.url, datos);
  }

  actualizar(id: number | string, datos: object) {
    return this.http.put<Publicacion>(`${this.url}/${id}`, datos);
  }

  eliminar(id: number) {
    return this.http.delete(`${this.url}/${id}`);
  }

  subirFoto(id: number, archivo: File) {
    const formulario = new FormData();
    formulario.append('archivo', archivo);
    return this.http.post<Publicacion>(`${this.url}/${id}/imagen`, formulario);
  }
}
