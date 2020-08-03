import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatTabsModule } from '@angular/material/tabs';

import { PropensityRoutingModule } from './propensity-routing.module';
import { TabsComponent } from './components/tabs/tabs.component';
import { HomeComponent } from './components/home/home.component';
import { AccountEngagementsComponent } from './components/account-engagements/account-engagements.component';
import { AccountOverviewComponent } from './components/account-overview/account-overview.component';
import { BusinessPerspectiveComponent } from './components/business-perspective/business-perspective.component';
import { ITPerspectiveComponent } from './components/itperspective/itperspective.component';
import { CustomerIntentComponent } from './components/customer-intent/customer-intent.component';
import { PotentialOpportunitiesComponent } from './components/potential-opportunities/potential-opportunities.component';
import { ContactsComponent } from './components/contacts/contacts.component';

@NgModule({
  declarations: [TabsComponent, HomeComponent, AccountEngagementsComponent, AccountOverviewComponent, BusinessPerspectiveComponent, ITPerspectiveComponent, CustomerIntentComponent, PotentialOpportunitiesComponent, ContactsComponent],
  imports: [
    CommonModule,
    PropensityRoutingModule,
    MatTabsModule
  ]
})
export class PropensityModule { }
