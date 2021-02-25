import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { CompanyinfoComponent } from './components/companyinfo/companyinfo.component';
import { AuthGuard } from '../home/auth.gaurd';

// for normal 
// const routes: Routes = [
//   {path:"company-details/:id", component: CompanyinfoComponent, canActivate: [AuthGuard]}
// ];

// only for Propensity
const routes: Routes = []

@NgModule({
  imports: [
    CommonModule,
    RouterModule.forRoot(routes,{ useHash: true })
  ],
  exports: [ RouterModule ],
  declarations: []
})
export class CompanyDetailsRoutingModule { } 
