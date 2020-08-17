import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AuthGuard } from '../home/auth.gaurd';
import { RouterModule, Routes } from '@angular/router';
import { CompetitorDashboardComponent } from './components/competitor-dashboard/competitor-dashboard.component';
import { CustomerInterfaceComponent } from './components/customer-interface/customer-interface.component';

const routes: Routes = [
  {path:"social-listening-tool", component: CompetitorDashboardComponent,canActivate: [AuthGuard]},
  {path: "customer-interface", component: CustomerInterfaceComponent}
];

@NgModule({
  imports: [
    CommonModule,
    RouterModule.forRoot(routes,{ useHash: true })
  ],
  exports: [ RouterModule ],
  declarations: []
})
export class CompetitorDashboardRoutingModule { }
