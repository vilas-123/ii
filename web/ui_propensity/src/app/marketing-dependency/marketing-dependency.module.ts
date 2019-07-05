import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MarketingDependencyRoutingModule } from './marketing-dependency-routing.module';
import { MarketingDependencyComponent } from './components/marketing-dependency/marketing-dependency.component';

@NgModule({
  imports: [
    CommonModule,
    MarketingDependencyRoutingModule
  ],
  declarations: [MarketingDependencyComponent]
})
export class MarketingDependencyModule { }
