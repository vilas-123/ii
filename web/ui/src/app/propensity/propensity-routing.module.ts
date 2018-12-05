
import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { ProductPropensityGridComponent } from './components/product-propensity-grid/product-propensity-grid.component';
import { PropensityHomeComponent } from './components/propensity-home/propensity-home.component';
import { AuthGuardHome, AuthGuard } from '../home/auth.gaurd';
const routes: Routes = [
  {path:"propensity_home", component: PropensityHomeComponent},
  {path:"propensity/:id", component: ProductPropensityGridComponent}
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