import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CompetitionMarketPositioningComponent } from './components/competition-market-positioning/competition-market-positioning.component';
import { Routes } from '@angular/router';
import { AuthGuard } from '../home/auth.gaurd';
import { CompetitionMarketPositioningRoutingModule } from './competition-market-positioning-routing.module';
import { SuiModule } from 'ng2-semantic-ui';
import { NgSelectModule } from '@ng-select/ng-select';
import { SharedModule } from '../shared/shared.module';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { CompanyDetailsComponent } from './components/company-details/company-details.component';
import { LayoutModule } from '@angular/cdk/layout';
import { MatChipsModule, MatButtonToggleModule, MatButtonModule, MatFormFieldModule, MatIconModule, MatInputModule } from '@angular/material';
import { ChartsModule } from 'ng2-charts';
import { Ng5SliderModule } from 'ng5-slider';
// import { NgxSliderModule } from "@angular-slider/ngx-slider";
import { OwlModule } from 'ngx-owl-carousel';
import { IndustryWallRoutingModule } from '../industry-wall/industry-wall-routing.module';
import { V3PropensityModule } from '../v3-propensity/v3-propensity.module';
import { LobMessagingComponent } from './components/lob-messaging/lob-messaging.component';
import { IndustryMessagingComponent } from './components/industry-messaging/industry-messaging.component';
import { CustomerMessagingComponent } from './components/customer-messaging/customer-messaging.component';
import { CXOMappingComponent } from './components/cxo-mapping/cxo-mapping.component';
import { MarketPositioningHighlightsComponent } from './components/market-positioning-highlights/market-positioning-highlights.component';
import { CustomerReferencesComponent } from './components/customer-references/customer-references.component';
import { AnalystRecognitionComponent } from './components/analyst-recognition/analyst-recognition.component';
import { StrategyComponent } from './components/strategy/strategy.component';
import { SocialListeningComponent } from './components/social-listening/social-listening.component';
import { SwitchComponent } from './components/switch/switch.component';
import { CompareComponent } from './components/compare/compare.component'; 
import { CmpNewsComponent } from './components/cmp-news/cmp-news.component';
import { JobAnalyticsComponent } from './components/job-analytics/job-analytics.component';
import { ReadMoreComponent } from './components/read-more/read-more.component';
import { WebTrackingComponent } from './components/web-tracking/web-tracking.component';
@NgModule({
  imports: [
    CommonModule,
    CompetitionMarketPositioningRoutingModule,
    SuiModule,
    NgSelectModule,
    SharedModule,
    FormsModule,
    ReactiveFormsModule,
    SharedModule,
    NgSelectModule,
    SuiModule,
    IndustryWallRoutingModule,
    OwlModule,
    Ng5SliderModule,
    // NgxSliderModule,
    MatChipsModule,
    MatButtonToggleModule,
    MatButtonModule,
    ChartsModule,
    LayoutModule,
    V3PropensityModule,
    MatFormFieldModule,
    MatIconModule,
    MatInputModule
  ],
  declarations: [
    CompetitionMarketPositioningComponent,
    CompanyDetailsComponent,
    LobMessagingComponent,
    IndustryMessagingComponent,
    CustomerMessagingComponent,
    CXOMappingComponent,
    MarketPositioningHighlightsComponent,
    CustomerReferencesComponent,
    AnalystRecognitionComponent,
    StrategyComponent,
    SocialListeningComponent,
    SwitchComponent,
    CompareComponent, 
    CmpNewsComponent,
    JobAnalyticsComponent,
    ReadMoreComponent,
    WebTrackingComponent
  ]
})
export class CompetitionMarketPositioningModule { }
