import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { AuthGuardHome, AuthGuard } from '../home/auth.gaurd';
import { MarketingDependencyComponent } from './components/marketing-dependency/marketing-dependency.component';

const routes: Routes = [
  {path:"marketing-dependency", component: MarketingDependencyComponent,canActivate: [AuthGuard]}
];

@NgModule({
  imports: [
    CommonModule,
    RouterModule.forRoot(routes,{ useHash: true })
  ],
  exports: [ RouterModule ],
  declarations: []
})
export class MarketingDependencyRoutingModule { }
