import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { AuthGuardHome, AuthGuard } from '../home/auth.gaurd';
import { MarketingViewComponent } from './components/marketing-view/marketing-view.component';
import { CampaignIntelligenceCenterComponent } from './components/campaign-intelligence-center/campaign-intelligence-center.component';

const routes: Routes = [
  {path:"campaign-builder", component: MarketingViewComponent,canActivate: [AuthGuard]},
  {path:"campaign-builder/:id", component: MarketingViewComponent,canActivate: [AuthGuard]},
  {path:"campaign-intelligence-center", component: CampaignIntelligenceCenterComponent,canActivate: [AuthGuard]},
];

@NgModule({
  imports: [
    CommonModule,
    RouterModule.forRoot(routes,{ useHash: true })
  ],
  exports: [ RouterModule ],
  declarations: []
})
export class MarketingViewRoutingModule { }
