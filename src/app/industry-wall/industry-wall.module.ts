import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';

import { IndustryWallRoutingModule } from './industry-wall-routing.module';
import { IndustryWallLandingComponent } from './components/industry-wall-landing/industry-wall-landing.component';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { NgSelectModule } from '@ng-select/ng-select';
import { SuiModule } from 'ng2-semantic-ui';
import { ValueChainOfIndustryComponent } from './components/value-chain-of-industry/value-chain-of-industry.component';
import { ThematicViewComponent } from './components/thematic-view/thematic-view.component';
import { IctSpendsOfIndustryComponent } from './components/ict-spends-of-industry/ict-spends-of-industry.component';
import { AccountInsightsIndustryComponent } from './components/account-insights-industry/account-insights-industry.component';
import { CustomerRefernceIndustryComponent } from './components/customer-refernce-industry/customer-refernce-industry.component';
import { OwlModule } from 'ngx-owl-carousel';
import { MatButtonToggleModule, MatButtonModule, MatChipsModule } from '@angular/material';
import { ChartsModule } from 'ng2-charts';
import { LayoutModule } from '@angular/cdk/layout';
import { Ng5SliderModule } from 'ng5-slider';
import { SharedModule } from '../shared/shared.module';
import { SocialListeningToolIndustryComponent } from './components/social-listening-tool-industry/social-listening-tool-industry.component';
import { IndustryTabDirective } from './services/industry-tab.directive';
import { V3PropensityModule } from '../v3-propensity/v3-propensity.module';
import {MatFormFieldModule} from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import {MatInputModule} from '@angular/material/input';
import { StarRatingModule } from 'angular-star-rating';
import { RecommendationComponent } from './components/recommendation/recommendation.component';
@NgModule({
  imports: [
    CommonModule,
    FormsModule,
    ReactiveFormsModule,
    SharedModule,
    NgSelectModule,
    SuiModule,
    IndustryWallRoutingModule,
    OwlModule,
    Ng5SliderModule,
    MatChipsModule,
    MatButtonToggleModule,
    MatButtonModule,
    ChartsModule,
    LayoutModule,
    V3PropensityModule,
    MatFormFieldModule,
    MatIconModule,
    StarRatingModule.forRoot(),
    MatInputModule
  ],
  declarations: [IndustryWallLandingComponent, ValueChainOfIndustryComponent, ThematicViewComponent, IctSpendsOfIndustryComponent, AccountInsightsIndustryComponent, CustomerRefernceIndustryComponent, SocialListeningToolIndustryComponent, IndustryTabDirective, RecommendationComponent]
})
export class IndustryWallModule { }
