import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { CompanyinfoComponent } from './components/companyinfo/companyinfo.component';

const routes: Routes = [
  {path:"company-details/:id", component: CompanyinfoComponent}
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
