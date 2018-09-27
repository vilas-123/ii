import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CompanyinfoComponent } from './components/companyinfo/companyinfo.component';
import { OverviewComponent } from './components/overview/overview.component';
import { IctComponent } from './components/ict/ict.component';
import { CompanyDetailsRoutingModule } from './/company-details-routing.module';
import { BrowserModule } from '@angular/platform-browser';
import { BrowserAnimationsModule } from '@angular/platform-browser/animations';

@NgModule({
  imports: [
    CommonModule,
    CompanyDetailsRoutingModule,
    BrowserModule,
    BrowserAnimationsModule
  ],
  declarations: [CompanyinfoComponent, OverviewComponent, IctComponent]
})
export class CompanyDetailsModule { }
