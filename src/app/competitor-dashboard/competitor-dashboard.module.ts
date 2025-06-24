import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CompetitorDashboardRoutingModule } from './competitor-dashboard-routing.module';
import { CompetitorDashboardComponent } from './components/competitor-dashboard/competitor-dashboard.component';
import { NgSelectModule } from '@ng-select/ng-select';
import {SuiModule} from 'ng2-semantic-ui';
import { FormsModule } from '@angular/forms';
import { SharedModule } from '../shared/shared.module';
import { Ng5SliderModule } from 'ng5-slider';
import {MatChipsModule} from '@angular/material/chips';
import { ThemesWordcloudComponent } from './components/themes-wordcloud/themes-wordcloud.component';
import { MatButtonToggleModule, MatButtonModule } from '@angular/material';
import { ChartsModule } from 'ng2-charts';
import { CustomerInterfaceComponent } from './components/customer-interface/customer-interface.component';
import { LayoutModule } from '@angular/cdk/layout';
import { SocialListeningG50Component } from './components/social-listening-g50/social-listening-g50.component';
import { ComSocialListeningG50Component } from './components/com-social-listening-g50/com-social-listening-g50.component';
import { ComSocialCompanyDetailsComponent } from './components/com-social-company-details/com-social-company-details.component';
import { ComExecutiveProfilesComponent } from './components/com-executive-profiles/com-executive-profiles.component';

@NgModule({
  imports: [
    CommonModule,
    CompetitorDashboardRoutingModule,
    NgSelectModule,
    FormsModule,
    SharedModule,
    SuiModule,
    Ng5SliderModule,
    MatChipsModule,
    MatButtonToggleModule,
    MatButtonModule,
    ChartsModule,
    LayoutModule
  ],
  declarations: [CompetitorDashboardComponent, ThemesWordcloudComponent, CustomerInterfaceComponent, SocialListeningG50Component,ComSocialListeningG50Component,ComSocialCompanyDetailsComponent,ComExecutiveProfilesComponent]
})
export class CompetitorDashboardModule { }
