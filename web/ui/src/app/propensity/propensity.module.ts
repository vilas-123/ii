import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { PropensityRoutingModule } from './propensity-routing.module';
import { ProductPropensityGridComponent } from './components/product-propensity-grid/product-propensity-grid.component';
import { RelationshipComponent } from './components/relationship/relationship.component';
import { VendorLandscapeComponent } from './components/vendor-landscape/vendor-landscape.component';
import { MarketingCampaignComponent } from './components/marketing-campaign/marketing-campaign.component';
import { PropensityChartComponent } from './components/propensity-chart/propensity-chart.component';
import { SharedModule } from '../shared/shared.module';
import {SuiModule} from 'ng2-semantic-ui';
import { NgSelectModule } from '@ng-select/ng-select';
import { FormsModule, ReactiveFormsModule } from '@angular/forms'




@NgModule({
  imports: [
    CommonModule,
    PropensityRoutingModule,
    SharedModule,
    SuiModule,
    NgSelectModule,
    FormsModule
  ],
  declarations: [
    ProductPropensityGridComponent,
    RelationshipComponent,
    VendorLandscapeComponent,
    MarketingCampaignComponent,
    PropensityChartComponent
  ]
})
export class PropensityModule { }
