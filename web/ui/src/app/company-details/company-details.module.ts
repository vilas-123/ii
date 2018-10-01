import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CompanyinfoComponent } from './components/companyinfo/companyinfo.component';
import { OverviewComponent } from './components/overview/overview.component';
import { IctComponent } from './components/ict/ict.component';
import { CompanyDetailsRoutingModule } from './/company-details-routing.module';
import { BrowserModule } from '@angular/platform-browser';
import { BrowserAnimationsModule } from '@angular/platform-browser/animations';
import { SharepointAssetsComponent } from './components/sharepoint-assets/sharepoint-assets.component';
import { RecommendationsComponent } from './components/recommendations/recommendations.component';
import { SWOTAnalysiComponent } from './components/swotanalysi/swotanalysi.component';
import { SharedModule } from '../shared/shared.module';
import { ChartsModule } from 'ng2-charts/ng2-charts';//imported for chart
import { TotalRevenueComponent } from './components/total-revenue/total-revenue.component';
import { NewsComponent } from './components/news/news.component';
import { TruncateModule } from 'ng2-truncate';

@NgModule({
  imports: [ 
    CommonModule,
    CompanyDetailsRoutingModule,
    BrowserModule,
    BrowserAnimationsModule,
    SharedModule,
    ChartsModule,
    TruncateModule
  ],
  declarations: [
    CompanyinfoComponent,
    OverviewComponent,
    TotalRevenueComponent,
    IctComponent,
    SharepointAssetsComponent,
    RecommendationsComponent,
    SWOTAnalysiComponent,
    NewsComponent
  ]
})
export class CompanyDetailsModule { }
