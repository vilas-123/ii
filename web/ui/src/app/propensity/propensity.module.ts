import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { PropensityRoutingModule } from './propensity-routing.module';
import { ProductPropensityGridComponent } from './components/product-propensity-grid/product-propensity-grid.component';

@NgModule({
  imports: [
    CommonModule,
    PropensityRoutingModule
  ],
  declarations: [ProductPropensityGridComponent]
})
export class PropensityModule { }
