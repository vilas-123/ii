import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MarketingDependencyRoutingModule } from './marketing-dependency-routing.module';
import { MarketingDependencyComponent } from './components/marketing-dependency/marketing-dependency.component';
import { NgSelectModule } from '@ng-select/ng-select';
import {SuiModule} from 'ng2-semantic-ui';
import { FormsModule } from '@angular/forms';
import { SharedModule } from '../shared/shared.module';

@NgModule({
  imports: [
    CommonModule,
    MarketingDependencyRoutingModule,
    NgSelectModule,
    SuiModule,
    FormsModule,
    SharedModule
  ],
  declarations: [MarketingDependencyComponent]
})
export class MarketingDependencyModule { }
