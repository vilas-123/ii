import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CompetitorAnalysisRoutingModule } from './competitor-analysis-routing.module';
import { CompetitorAnalysisComponent } from './components/competitor-analysis/competitor-analysis.component';
import {FormsModule} from "@angular/forms";
import { SharedModule } from '../shared/shared.module';

@NgModule({
  imports: [
    CommonModule,
    CompetitorAnalysisRoutingModule,
    FormsModule,
    SharedModule
  ],
  declarations: [CompetitorAnalysisComponent]
})
export class CompetitorAnalysisModule { }
