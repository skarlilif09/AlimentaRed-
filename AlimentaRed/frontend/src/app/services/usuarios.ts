import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { API_URL } from '../core/config';
import { Usuario } from '../interfaces/modelos';

@Injectable({ providedIn: 'root' })
export class UsuariosService {
  private http = inject(HttpClient);

  listar() {
    return this.http.get<Usuario[]>(`${API_URL}/usuarios`);
  }

  cambiarEstado(id: number, activo: boolean) {
    return this.http.patch<Usuario>(`${API_URL}/usuarios/${id}/estado`, { activo });
  }
}
