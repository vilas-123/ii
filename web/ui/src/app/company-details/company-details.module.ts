import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CompanyDetailsComponent } from './components/company-details/company-details.component';
import { CompanyDetailsRoutingModule } from './/company-details-routing.module';

@NgModule({
  imports: [
    CommonModule,
    CompanyDetailsRoutingModule
  ],
  declarations: [CompanyDetailsComponent]
})
export class CompanyDetailsModule { }
