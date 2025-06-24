import { BrowserModule } from '@angular/platform-browser';
import { NgModule } from '@angular/core';
import * as $ from "jquery";
import { RouterModule } from '@angular/router';
import { AppComponent } from './app.component';
import { SharedModule } from './shared/shared.module';
import { SuiModule } from 'ng2-semantic-ui';
import { AppRoutingModule } from './app-routing.module';
import { HomeModule } from './home/home.module';
import { CompanyDetailsModule } from './company-details/company-details.module';
import { SocketIoModule, SocketIoConfig } from 'ngx-socket-io';
import { environment } from '../environments/environment';
import { BrowserAnimationsModule } from '@angular/platform-browser/animations';
import { AnalystModule } from './analyst/analyst.module';
import { ScrollToModule } from 'ng2-scroll-to-el';
import { PropensityModule } from './propensity/propensity.module';
import { TruncateModule } from 'ng2-truncate';
import { MarketingViewModule } from './marketing-view/marketing-view.module';
import { CompetitorAnalysisModule } from './competitor-analysis/competitor-analysis.module';
import { TwitterModule } from './twitter/twitter.module';
import { MarketingDependencyModule } from './marketing-dependency/marketing-dependency.module';
import { ExportContactsModule } from './export-contacts/export-contacts.module';
import { V3PropensityModule } from './v3-propensity/v3-propensity.module';
import { CampaignAnalyzerModule } from './campaign-analyzer/campaign-analyzer.module';
import { CompetitorDashboardModule } from './competitor-dashboard/competitor-dashboard.module';
import {MatSelectModule} from '@angular/material/select';
import { ToastrModule } from 'ngx-toastr';
import { IndustryWallModule } from './industry-wall/industry-wall.module';
import { HorrizontalQueryModule } from './horrizontal-query/horrizontal-query.module';
import { CompetitionMarketPositioningModule } from './competition-market-positioning/competition-market-positioning.module';
import {WebsiteTrackerModule} from './website-tracker/website-tracker/website-tracker.module'
const config: SocketIoConfig = { url: environment.ws_url, options: { transports: ['websocket'] } };
@NgModule({
  declarations: [
    AppComponent
  ],
  imports: [
    BrowserModule,
    SharedModule,
    SuiModule,
    RouterModule,
    AppRoutingModule,
    HomeModule,
    SocketIoModule.forRoot(config),
    CompanyDetailsModule,
    BrowserAnimationsModule,
    AnalystModule,
    ScrollToModule.forRoot(),
    PropensityModule,
    TruncateModule,
    MarketingViewModule,
    CompetitorAnalysisModule,
    TwitterModule,
    MarketingDependencyModule,
    ExportContactsModule,
    CampaignAnalyzerModule,
    CompetitorDashboardModule,
    MatSelectModule,
    V3PropensityModule,
    IndustryWallModule,
    ToastrModule.forRoot({
      timeOut: 5000,
      positionClass: 'toast-bottom-right',
      preventDuplicates: true,
    }),
    HorrizontalQueryModule,
    CompetitionMarketPositioningModule,
    WebsiteTrackerModule
  ],
  providers: [],
  bootstrap: [AppComponent]
})
export class AppModule { }
