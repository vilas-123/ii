import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MarketingViewRoutingModule } from './marketing-view-routing.module';
import { MarketingViewComponent } from './components/marketing-view/marketing-view.component';
import { FormsModule } from '@angular/forms';
import {SuiModule} from 'ng2-semantic-ui';
import { NgSelectModule } from '@ng-select/ng-select';
import { SharedModule } from '../shared/shared.module';
import {MatDatepickerModule} from '@angular/material/datepicker';
import {DateAdapter} from '@angular/material';
import { DateFormat } from './components/marketing-view/date-format';
import {MatStepperModule} from '@angular/material/stepper';
import { CampaignIntelligenceCenterComponent } from './components/campaign-intelligence-center/campaign-intelligence-center.component';
import { AccountEnrichmentComponent } from './components/campaign-intelligence-center/account-enrichment/account-enrichment.component';
import { AccountHistoryComponent } from './components/campaign-intelligence-center/account-history/account-history.component';
import { TruncateModule } from 'ng2-truncate';
import { LayoutModule } from '@angular/cdk/layout';

@NgModule({
  imports: [
    CommonModule,
    MarketingViewRoutingModule,
    FormsModule,
    SuiModule,
    NgSelectModule,
    SharedModule,
    MatDatepickerModule,
    MatStepperModule,
    TruncateModule,
    LayoutModule

  ],
  declarations: [MarketingViewComponent, CampaignIntelligenceCenterComponent, AccountEnrichmentComponent, AccountHistoryComponent],
  providers: [
    { provide: DateAdapter, useClass: DateFormat },
  ]
})
export class MarketingViewModule {
  constructor(private dateAdapter:DateAdapter<Date>) {
		dateAdapter.setLocale('en-in'); // DD/MM/YYYY
	}
}
