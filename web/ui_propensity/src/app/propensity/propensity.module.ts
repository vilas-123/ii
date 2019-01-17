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
import { ChartsModule } from 'ng2-charts/ng2-charts';
import { PropensityHomeComponent } from './components/propensity-home/propensity-home.component';//imported for chart
import { TruncateModule } from 'ng2-truncate';




@NgModule({
  imports: [
    CommonModule,
    PropensityRoutingModule,
    SharedModule,
    SuiModule,
    NgSelectModule,
    FormsModule,
    ChartsModule,
    TruncateModule,
    ReactiveFormsModule
  ],
  declarations: [
    ProductPropensityGridComponent,
    RelationshipComponent,
    VendorLandscapeComponent,
    MarketingCampaignComponent,
    PropensityChartComponent,
    PropensityHomeComponent
  ]
})
export class PropensityModule { } 
