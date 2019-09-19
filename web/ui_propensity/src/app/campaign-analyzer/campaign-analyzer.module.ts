import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CampaignAnalyzerRoutingModule } from './campaign-analyzer-routing.module';
import { CampaignAnalyzerComponent } from './components/campaign-analyzer/campaign-analyzer.component';
import { SharedModule } from '../shared/shared.module';
import { NgSelectModule } from '@ng-select/ng-select';
import { FormsModule } from '@angular/forms';
import {SuiModule} from 'ng2-semantic-ui';

@NgModule({
  imports: [
    CommonModule,
    CampaignAnalyzerRoutingModule,
    SharedModule,
    NgSelectModule,
    FormsModule,
    SuiModule
  ],
  declarations: [CampaignAnalyzerComponent]
})
export class CampaignAnalyzerModule { }
