import { NgModule } from '@angular/core';
import { Routes, RouterModule } from '@angular/router';
import { TabsComponent } from './componenets/tabs/tabs.component';
import { HomeComponent } from './componenets/home/home.component';
import { CustomerIntentComponent } from './componenets/customer-intent/customer-intent.component';
import { AccountEngagementComponent } from './componenets/account-engagement/account-engagement.component';


const routes: Routes = [{
  path: 'v3-propensity',component: TabsComponent,
  children:[
    { path:'',component: HomeComponent},
    { path: 'customer-intent', component: CustomerIntentComponent},
    { path: 'account-engagement', component: AccountEngagementComponent}

  ]
}];

@NgModule({
  imports: [RouterModule.forRoot(routes,{ useHash: true })],
  exports: [RouterModule]
})
export class V3PropensityRoutingModule { }
