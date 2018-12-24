import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { CompanyinfoComponent } from './components/companyinfo/companyinfo.component';
import { AuthGuard, AuthGuardHome } from '../home/auth.gaurd';
import { HomeComponent } from '../home/components/home/home.component';

const routes: Routes = [
  {path:"", component: HomeComponent, canActivate: [AuthGuardHome]},
  {path:"company-details/:id", component: CompanyinfoComponent, canActivate: [AuthGuard]}
];


@NgModule({
  imports: [
    CommonModule,
    RouterModule.forRoot(routes,{ useHash: true })
  ],
  exports: [ RouterModule ],
  declarations: []
})
export class CompanyDetailsRoutingModule { } 
