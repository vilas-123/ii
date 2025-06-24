import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatTabsModule } from '@angular/material/tabs';
import { MatMenuModule } from '@angular/material/menu';
import { MatIconModule } from '@angular/material/icon';
import { MatSelectModule } from '@angular/material/select';
import { MatExpansionModule } from '@angular/material/expansion';
import { ReactiveFormsModule, FormsModule } from '@angular/forms';
import { NgSelectModule } from '@ng-select/ng-select';
import { SuiModule } from 'ng2-semantic-ui';
import { ChartsModule } from 'ng2-charts';
import { HttpClientModule } from '@angular/common/http';

import { OwlModule } from 'ngx-owl-carousel';
import { V3PropensityRoutingModule } from './v3-propensity-routing.module';


import { TabsComponent } from './componenets/tabs/tabs.component';
import { HomeComponent } from './componenets/home/home.component';
import { CustomerIntentComponent } from './componenets/customer-intent/customer-intent.component';
import { PropensityModule } from '../propensity/propensity.module';
import { CompanyDetailsModule } from '../company-details/company-details.module';
import { AccountEngagementComponent } from './componenets/account-engagement/account-engagement.component';
import { BusinessPerspectiveComponent } from './componenets/business-perspective/business-perspective.component';
import { BusinessOverviewComponent } from './componenets/business-overview/business-overview.component';
import { BusinessStrategyComponent } from './componenets/business-strategy/business-strategy.component';
import { BusinessImpactsComponent } from './componenets/business-impacts/business-impacts.component';
import { SwotComponent } from './componenets/swot/swot.component';
import { V3MarketingCampaignComponent } from './componenets/v3-marketing-campaign/v3-marketing-campaign.component';
import { IndustryTrendsComponent } from './componenets/industry-trends/industry-trends.component';
import { ITPerspectiveComponent } from './componenets/itperspective/itperspective.component';
import { ICTVendorLandscapeComponent } from './componenets/itperspective/components/ictvendor-landscape/ictvendor-landscape.component';
import { ITInitiativesComponent } from './componenets/itperspective/components/itinitiatives/itinitiatives.component';
import { ITChallengesComponent } from './componenets/itperspective/components/itchallenges/itchallenges.component';
import { ITChallengesMobileComponent } from './componenets/itperspective/components/itchallenges-mobile/itchallenges.component';
import { PotentialOpportunitiesComponent } from './componenets/potential-opportunities/potential-opportunities.component';
import { StrReplacePipe } from './pipes/str-replace.pipe';
import { FunnelAnalysisComponent } from './componenets/account-engagement/components/funnel-analysis/funnel-analysis.component';
import { ContactsComponent } from './componenets/contacts/contacts.component';
import { AccountOverviewComponent } from './componenets/account-overview/account-overview.component';
import { TruncateModule } from 'ng2-truncate';
import { V3ReadMoreComponent } from './componenets/v3-read-more/v3-read-more.component';
import { StarRatingModule } from 'angular-star-rating';
import { V3NoDataFoundMsgComponent } from './componenets/v3-no-data-found-msg/v3-no-data-found-msg.component';
import { MatAutocompleteModule, MatButtonModule, MatDatepickerModule, MatFormFieldModule, MatInputModule } from '@angular/material';
import { LayoutModule } from '@angular/cdk/layout';
import { SharedModule } from '../shared/shared.module';
@NgModule({
  imports: [
    CommonModule,
    V3PropensityRoutingModule,
    MatTabsModule,
    MatMenuModule,
    MatIconModule,
    MatSelectModule,
    MatExpansionModule,
    PropensityModule,
    CompanyDetailsModule,
    OwlModule,
    FormsModule,
    ReactiveFormsModule,
    NgSelectModule,
    SuiModule,
    ChartsModule,
    TruncateModule,
    HttpClientModule,
    StarRatingModule.forRoot(),
    MatFormFieldModule,
    MatInputModule,
    //MatButtonModule,
    MatDatepickerModule,
    LayoutModule,
    SharedModule
  ],
  declarations: [TabsComponent, HomeComponent, CustomerIntentComponent, AccountEngagementComponent, BusinessPerspectiveComponent, BusinessOverviewComponent, BusinessStrategyComponent, BusinessImpactsComponent, SwotComponent, V3MarketingCampaignComponent, IndustryTrendsComponent, ITPerspectiveComponent, ICTVendorLandscapeComponent, ITInitiativesComponent, ITChallengesMobileComponent, ITChallengesComponent, PotentialOpportunitiesComponent, StrReplacePipe, FunnelAnalysisComponent, ContactsComponent, AccountOverviewComponent,V3ReadMoreComponent, V3NoDataFoundMsgComponent ],
  entryComponents: [],
  exports: [
    V3ReadMoreComponent
  ]
})
export class V3PropensityModule { }
