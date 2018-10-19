import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HeaderComponent } from './components/header/header.component';
import { OpportunitiesComponent } from './components/opportunities/opportunities.component';
import { WeeklyChartComponent } from '../company-details/components/weekly-chart/weekly-chart.component';
import { NewsComponent } from './components/news/news.component';
import {SuiModule} from 'ng2-semantic-ui';
import { FormsModule } from '@angular/forms'
import { MapComponent } from './components/map/map.component';

@NgModule({
  imports: [
    CommonModule,
    SuiModule,
    FormsModule
  ],
  declarations: [HeaderComponent, OpportunitiesComponent, WeeklyChartComponent,NewsComponent,MapComponent],
  exports : [HeaderComponent, OpportunitiesComponent, WeeklyChartComponent,NewsComponent,MapComponent]
})
export class SharedModule { }
