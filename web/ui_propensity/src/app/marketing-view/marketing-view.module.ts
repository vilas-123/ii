import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MarketingViewRoutingModule } from './marketing-view-routing.module';
import { MarketingViewComponent } from './components/marketing-view/marketing-view.component';
import { FormsModule } from '@angular/forms';
import {SuiModule} from 'ng2-semantic-ui';
import { NgSelectModule } from '@ng-select/ng-select';
import { SharedModule } from '../shared/shared.module';

@NgModule({
  imports: [
    CommonModule,
    MarketingViewRoutingModule,
    FormsModule,
    SuiModule,
    NgSelectModule,
    SharedModule,
  ],
  declarations: [MarketingViewComponent]
})
export class MarketingViewModule { }
