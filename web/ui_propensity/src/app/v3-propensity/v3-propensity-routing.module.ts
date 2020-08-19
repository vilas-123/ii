import { NgModule } from '@angular/core';
import { Routes, RouterModule } from '@angular/router';
import { TabsComponent } from './componenets/tabs/tabs.component';
import { HomeComponent } from './componenets/home/home.component';
import { CustomerIntentComponent } from './componenets/customer-intent/customer-intent.component';
import { AccountEngagementComponent } from './componenets/account-engagement/account-engagement.component';
import { BusinessPerspectiveComponent } from './componenets/business-perspective/business-perspective.component';
import { ITPerspectiveComponent } from './componenets/itperspective/itperspective.component';
import { AuthGuard } from '../home/auth.gaurd';


const routes: Routes = [{
  path: 'v3-propensity',component: TabsComponent,
  children:[
    { path:':accountId',component: HomeComponent, canActivate: [AuthGuard]},
    { path: 'customer-intent/:accountId', component: CustomerIntentComponent, canActivate: [AuthGuard]},
    { path: 'account-engagement/:accountId', component: AccountEngagementComponent, canActivate: [AuthGuard]},
    { path: 'business-perspective/:accountId', component: BusinessPerspectiveComponent, canActivate: [AuthGuard]},
    { path: 'it-perspective/:accountId', component: ITPerspectiveComponent, canActivate: [AuthGuard]}
  ]
}];

@NgModule({
  imports: [RouterModule.forRoot(routes,{ useHash: true })],
  exports: [RouterModule]
})
export class V3PropensityRoutingModule { }
