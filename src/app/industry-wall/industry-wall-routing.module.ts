import { NgModule } from '@angular/core';
import { Routes, RouterModule } from '@angular/router';
import { AuthGuard } from '../home/auth.gaurd';
import { IndustryWallLandingComponent } from './components/industry-wall-landing/industry-wall-landing.component';

const routes: Routes = [
  { path:"industry-wall", 
    component: IndustryWallLandingComponent,
    canActivate: [AuthGuard]
  },
];

@NgModule({
  imports: [
    RouterModule.forRoot(routes,{ useHash: true })
  ],
  exports: [RouterModule]
})
export class IndustryWallRoutingModule { }
