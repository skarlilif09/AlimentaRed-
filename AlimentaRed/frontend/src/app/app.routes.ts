import { Routes } from '@angular/router';
import { soloRol, conSesion } from './core/guards';
import { Acceso } from './paginas/acceso';
import { Administracion } from './paginas/administracion';
import { Catalogo } from './paginas/catalogo';
import { Detalle } from './paginas/detalle';
import { FormularioAlimento } from './paginas/formulario-alimento';
import { Inicio } from './paginas/inicio';
import { MisSolicitudes } from './paginas/mis-solicitudes';
import { PanelDonante } from './paginas/panel-donante';
import { Perfil } from './paginas/perfil';

export const routes: Routes = [
  { path: '', component: Inicio },
  { path: 'donaciones', component: Catalogo },
  { path: 'donaciones/:id', component: Detalle },
  { path: 'acceso', component: Acceso },
  { path: 'mi-panel', component: PanelDonante, canActivate: [soloRol('donante')] },
  { path: 'mi-panel/publicar', component: FormularioAlimento, canActivate: [soloRol('donante')] },
  { path: 'mi-panel/editar/:id', component: FormularioAlimento, canActivate: [soloRol('donante')] },
  { path: 'mis-solicitudes', component: MisSolicitudes, canActivate: [soloRol('beneficiario')] },
  { path: 'administracion', component: Administracion, canActivate: [soloRol('administrador')] },
  { path: 'perfil', component: Perfil, canActivate: [conSesion] },
  { path: '**', redirectTo: '' },
];
