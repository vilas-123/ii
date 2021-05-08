import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CompanyinfoComponent } from './components/companyinfo/companyinfo.component';
import { CompanyDetailsRoutingModule } from './/company-details-routing.module';
import { BrowserModule } from '@angular/platform-browser';
import { BrowserAnimationsModule } from '@angular/platform-browser/animations';
import { SharepointAssetsComponent } from './components/sharepoint-assets/sharepoint-assets.component';
import { RecommendationsComponent } from './components/recommendations/recommendations.component';
// import { SWOTAnalysiComponent } from './components/swotanalysi/swotanalysi.component';
import { SharedModule } from '../shared/shared.module';
import { ChartsModule } from 'ng2-charts/ng2-charts';//imported for chart
import { TotalRevenueComponent } from './components/total-revenue/total-revenue.component';
import { TruncateModule } from 'ng2-truncate';
import {SuiModule} from 'ng2-semantic-ui';
import { FormsModule } from '@angular/forms'
import { WeeklyChartComponent } from './components/weekly-chart/weekly-chart.component';
import { WeeklyChartMobileComponent } from './components/weekly-chart-mobile/weekly-chart.component';

@NgModule({
  imports: [
    CommonModule,
    CompanyDetailsRoutingModule,
    BrowserModule,
    BrowserAnimationsModule,
    SharedModule,
    ChartsModule,
    TruncateModule,
    SuiModule,
    FormsModule
  ],
  declarations: [
    CompanyinfoComponent,
    TotalRevenueComponent,
    SharepointAssetsComponent,
    RecommendationsComponent,
    // SWOTAnalysiComponent,
  ],
  exports: [WeeklyChartComponent, WeeklyChartMobileComponent]
})
export class CompanyDetailsModule { }
