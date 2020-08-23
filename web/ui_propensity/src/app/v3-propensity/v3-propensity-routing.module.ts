import { NgModule } from '@angular/core';
import { Routes, RouterModule } from '@angular/router';
import { TabsComponent } from './componenets/tabs/tabs.component';
import { HomeComponent } from './componenets/home/home.component';
import { CustomerIntentComponent } from './componenets/customer-intent/customer-intent.component';
import { AccountEngagementComponent } from './componenets/account-engagement/account-engagement.component';
import { BusinessPerspectiveComponent } from './componenets/business-perspective/business-perspective.component';
import { ITPerspectiveComponent } from './componenets/itperspective/itperspective.component';
import { PotentialOpportunitiesComponent } from './componenets/potential-opportunities/potential-opportunities.component';

const routes: Routes = [{
  path: 'v3-propensity',component: TabsComponent,
  children:[
    { path:'',component: HomeComponent},
    { path: 'customer-intent', component: CustomerIntentComponent},
    { path: 'account-engagement', component: AccountEngagementComponent},
    { path: 'business-perspective', component: BusinessPerspectiveComponent},
    { path: 'it-perspective', component: ITPerspectiveComponent},
    { path: 'potential-opportunities', component: PotentialOpportunitiesComponent},
  ]
}];

@NgModule({
  imports: [RouterModule.forRoot(routes,{ useHash: true })],
  exports: [RouterModule]
})
export class V3PropensityRoutingModule { }
