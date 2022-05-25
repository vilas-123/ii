import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HorrizontalQueryComponent } from './components/horrizontal-query/horrizontal-query.component';
import { AuthGuard } from '../home/auth.gaurd';
import { RouterModule, Routes } from '@angular/router';

const routes: Routes = [
  { path:"horrizontal-query", 
    component: HorrizontalQueryComponent,
    canActivate: [AuthGuard]
  },
];

@NgModule({
  imports: [
    RouterModule.forRoot(routes,{ useHash: true })
  ],
  exports: [RouterModule]
})
export class HorrizontalQueryRoutingModule { }
