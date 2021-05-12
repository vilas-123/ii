
import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { ProductPropensityGridComponent } from './components/product-propensity-grid/product-propensity-grid.component';
import { ProductPropensityGridMobileComponent } from './components/product-propensity-grid-mobile/product-propensity-grid.component';
import { PropensityHomeComponent } from './components/propensity-home/propensity-home.component';
import { AuthGuardHome, AuthGuard } from '../home/auth.gaurd';

//for normal
// const routes: Routes = [
//   {path:"propensity_home", component: PropensityHomeComponent},
//   {path:"propensity/:id", component: ProductPropensityGridComponent}
// ];

// only for Propensity
const routes: Routes = [
  {path:"", component: PropensityHomeComponent,canActivate: [AuthGuard]},
  {path:"company-info/:id", component: (( window.innerWidth <= 768 )? ProductPropensityGridMobileComponent: ProductPropensityGridComponent),canActivate: [AuthGuard]}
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
