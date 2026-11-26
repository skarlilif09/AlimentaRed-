import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { Rol } from '../interfaces/modelos';
import { AuthService } from '../services/auth';

export const conSesion: CanActivateFn = () =>
  inject(AuthService).usuario() ? true : inject(Router).parseUrl('/acceso');

export const soloRol = (rol: Rol): CanActivateFn => () =>
  inject(AuthService).usuario()?.rol === rol ? true : inject(Router).parseUrl('/acceso');
