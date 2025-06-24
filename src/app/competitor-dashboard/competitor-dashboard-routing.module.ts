import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AuthGuard } from '../home/auth.gaurd';
import { RouterModule, Routes } from '@angular/router';
import { CompetitorDashboardComponent } from './components/competitor-dashboard/competitor-dashboard.component';
import { CustomerInterfaceComponent } from './components/customer-interface/customer-interface.component';
import { SocialListeningG50Component } from './components/social-listening-g50/social-listening-g50.component';
import { ComSocialListeningG50Component } from './components/com-social-listening-g50/com-social-listening-g50.component';
import { ComSocialCompanyDetailsComponent } from './components/com-social-company-details/com-social-company-details.component';
import { ComExecutiveProfilesComponent } from './components/com-executive-profiles/com-executive-profiles.component';

const routes: Routes = [
  {path:"social-listening-tool", component: CompetitorDashboardComponent,canActivate: [AuthGuard]},
  {path:"social-listening-g50", component: SocialListeningG50Component,canActivate: [AuthGuard]},
  {path:"com-social-listening-g50", component: ComSocialListeningG50Component,canActivate: [AuthGuard]},
  {path:"customer-reference", component: CustomerInterfaceComponent},
  {path:"executive-profiles", component: ComExecutiveProfilesComponent,canActivate: [AuthGuard]},
  {path:"social-company-details/:name", component: ComSocialCompanyDetailsComponent}
];

@NgModule({
  imports: [
    CommonModule,
    RouterModule.forRoot(routes,{ useHash: true })
  ],
  exports: [ RouterModule ],
  declarations: []
})
export class CompetitorDashboardRoutingModule { }
