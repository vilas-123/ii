import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CompetitorDashboardRoutingModule } from './competitor-dashboard-routing.module';
import { CompetitorDashboardComponent } from './components/competitor-dashboard/competitor-dashboard.component';
import { NgSelectModule } from '@ng-select/ng-select';
import {SuiModule} from 'ng2-semantic-ui';
import { FormsModule } from '@angular/forms';
import { TagCloudModule } from 'angular-tag-cloud-module';
import { SharedModule } from '../shared/shared.module';
import { Ng5SliderModule } from 'ng5-slider';
import {MatChipsModule} from '@angular/material/chips';
import { ThemesWordcloudComponent } from './components/themes-wordcloud/themes-wordcloud.component';

@NgModule({
  imports: [
    CommonModule,
    CompetitorDashboardRoutingModule,
    NgSelectModule,
    FormsModule,
    SharedModule,
    SuiModule,
    TagCloudModule,
    Ng5SliderModule,
    MatChipsModule
  ],
  declarations: [CompetitorDashboardComponent, ThemesWordcloudComponent]
})
export class CompetitorDashboardModule { }
