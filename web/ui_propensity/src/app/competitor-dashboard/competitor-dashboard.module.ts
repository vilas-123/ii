import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CompetitorDashboardRoutingModule } from './competitor-dashboard-routing.module';
import { CompetitorDashboardComponent } from './components/competitor-dashboard/competitor-dashboard.component';
import { NgSelectModule } from '@ng-select/ng-select';
import { FormsModule } from '@angular/forms';
import { SharedModule } from '../shared/shared.module';

@NgModule({
  imports: [
    CommonModule,
    CompetitorDashboardRoutingModule,
    NgSelectModule,
    FormsModule,
    SharedModule
  ],
  declarations: [CompetitorDashboardComponent]
})
export class CompetitorDashboardModule { }
