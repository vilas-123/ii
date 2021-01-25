import { NgModule } from '@angular/core';
import { Routes, RouterModule } from '@angular/router';
import { TabsComponent } from './componenets/tabs/tabs.component';
import { HomeComponent } from './componenets/home/home.component';
import { CustomerIntentComponent } from './componenets/customer-intent/customer-intent.component';
import { AccountEngagementComponent } from './componenets/account-engagement/account-engagement.component';
import { BusinessPerspectiveComponent } from './componenets/business-perspective/business-perspective.component';
import { ITPerspectiveComponent } from './componenets/itperspective/itperspective.component';
import { PotentialOpportunitiesComponent } from './componenets/potential-opportunities/potential-opportunities.component';
import { ContactsComponent } from './componenets/contacts/contacts.component';
import { AccountOverviewComponent } from './componenets/account-overview/account-overview.component';

const routes: Routes = [{
  path: 'v3-propensity',component: TabsComponent,
  children:[
    { path:':accountId',component: HomeComponent},
    { path: 'customer-intent/:accountId', component: CustomerIntentComponent},
    { path: 'account-engagement/:accountId', component: AccountEngagementComponent},
    { path: 'business-perspective/:accountId', component: BusinessPerspectiveComponent},
    { path: 'it-perspective/:accountId', component: ITPerspectiveComponent},
    { path: 'potential-opportunities/:accountId', component: PotentialOpportunitiesComponent},
    // { path: 'contacts/:accountId', component: ContactsComponent},
    { path: 'account-overview/:accountId', component: AccountOverviewComponent},
  ]
}];

@NgModule({
  imports: [RouterModule.forRoot(routes,{ useHash: true })],
  exports: [RouterModule]
})
export class V3PropensityRoutingModule { }
