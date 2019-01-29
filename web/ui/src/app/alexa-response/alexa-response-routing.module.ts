import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { AlexaResponseComponent } from './components/alexa-response.component';
import { AuthGuardHome } from '../home/auth.gaurd';

const routes: Routes = [
  {path:"alexa-response", component: AlexaResponseComponent}
];

@NgModule({
  imports: [ RouterModule.forRoot(routes,{ useHash: true }) ],
  exports: [ RouterModule ]
})
export class AlexaResponseRoutingModule { }
 