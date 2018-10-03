import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HeaderComponent } from './components/header/header.component';
import { OpportunitiesComponent } from './components/opportunities/opportunities.component';
import { WeeklyChartComponent } from '../company-details/components/weekly-chart/weekly-chart.component';
import { NewsComponent } from './components/news/news.component';


@NgModule({
  imports: [
    CommonModule
  ],
  declarations: [HeaderComponent, OpportunitiesComponent, WeeklyChartComponent,NewsComponent],
  exports : [HeaderComponent, OpportunitiesComponent, WeeklyChartComponent,NewsComponent]
})
export class SharedModule { }
