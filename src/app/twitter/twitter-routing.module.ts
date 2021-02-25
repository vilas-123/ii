import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { AuthGuardHome, AuthGuard } from '../home/auth.gaurd';
import { TwitterComponent } from './components/twitter/twitter.component';

const routes: Routes = [
  {path:"twitter", component: TwitterComponent,canActivate: [AuthGuard]}
];

@NgModule({
  imports: [
    CommonModule,
    RouterModule.forRoot(routes,{ useHash: true })
  ],
  exports: [ RouterModule ],
  declarations: []
})
export class TwitterRoutingModule { }
