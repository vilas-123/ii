import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { AuthGuardHome, AuthGuard } from '../home/auth.gaurd';
import { MarketingViewComponent } from './components/marketing-view/marketing-view.component';

const routes: Routes = [
  {path:"campaign-intelligence-center", component: MarketingViewComponent,canActivate: [AuthGuard]},
  {path:"campaign-intelligence-center/:id", component: MarketingViewComponent,canActivate: [AuthGuard]}
];

@NgModule({
  imports: [
    CommonModule,
    RouterModule.forRoot(routes,{ useHash: true })
  ],
  exports: [ RouterModule ],
  declarations: []
})
export class MarketingViewRoutingModule { }
