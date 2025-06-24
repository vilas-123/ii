import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import {WebsiteTrackerComponent} from '../components/website-tracker/website-tracker.component'
// for normal 
// const routes: Routes = [
//   {path:"company-details/:id", component: CompanyinfoComponent, canActivate: [AuthGuard]}
// ];

// only for Propensity
const routes: Routes = [
    { path:"website-tracker", 
    component: WebsiteTrackerComponent,
    // canActivate: [AuthGuard]
  },
]

@NgModule({
  imports: [
    CommonModule,
    RouterModule.forRoot(routes,{ useHash: true })
  ],
  exports: [ RouterModule ],
  declarations: []
})
export class WebsiteTrackerRoutingModule { } 
