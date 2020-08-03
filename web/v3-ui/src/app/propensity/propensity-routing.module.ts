import { NgModule } from '@angular/core';
import { Routes, RouterModule } from '@angular/router';
import { TabsComponent } from './components/tabs/tabs.component';
import { HomeComponent } from './components/home/home.component';
import { AccountEngagementsComponent } from './components/account-engagements/account-engagements.component';
import { AccountOverviewComponent } from './components/account-overview/account-overview.component';
import { BusinessPerspectiveComponent } from './components/business-perspective/business-perspective.component';
import { ITPerspectiveComponent } from './components/itperspective/itperspective.component';
import { CustomerIntentComponent } from './components/customer-intent/customer-intent.component';
import { PotentialOpportunitiesComponent } from './components/potential-opportunities/potential-opportunities.component';
import { ContactsComponent } from './components/contacts/contacts.component';

const routes: Routes = [{
  path:'propensity', component: TabsComponent,
  children:[
    {
      path: 'home', component: HomeComponent
    },
    {
      path: 'account-engagement', component: AccountEngagementsComponent
    },
    {
      path: 'account-overview', component: AccountOverviewComponent
    },
    {
      path: 'business-perspective', component: BusinessPerspectiveComponent
    },
    {
      path: 'it-perspective', component: ITPerspectiveComponent
    },
    {
      path: 'customer-intent', component: CustomerIntentComponent
    },
    {
      path: 'potential-opportunities', component: PotentialOpportunitiesComponent
    },
    {
      path: 'contacts', component: ContactsComponent
    }

  ]
}];

@NgModule({
  imports: [RouterModule.forChild(routes)],
  exports: [RouterModule]
})
export class PropensityRoutingModule { }
