import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HeaderComponent } from './components/header/header.component';
import { OpportunitiesComponent } from './components/opportunities/opportunities.component';
import { WeeklyChartComponent } from '../company-details/components/weekly-chart/weekly-chart.component';

@NgModule({
  imports: [
    CommonModule
  ],
  declarations: [HeaderComponent, OpportunitiesComponent, WeeklyChartComponent],
  exports : [HeaderComponent, OpportunitiesComponent, WeeklyChartComponent]
})
export class SharedModule { }
