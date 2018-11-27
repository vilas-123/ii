
import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { ProductPropensityGridComponent } from './components/product-propensity-grid/product-propensity-grid.component';

const routes: Routes = [
  {path:"Propensity/:id", component: ProductPropensityGridComponent}
];

@NgModule({
  imports: [
    CommonModule,
    RouterModule.forRoot(routes,{ useHash: true })
  ],
  exports: [ RouterModule ],
  declarations: []
})
export class PropensityRoutingModule { } 