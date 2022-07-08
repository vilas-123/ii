import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { CompetitionMarketPositioningComponent } from './components/competition-market-positioning/competition-market-positioning.component';
import { AuthGuard } from '../home/auth.gaurd';
import { CompanyDetailsComponent } from './components/company-details/company-details.component';
import { LobMessagingComponent } from './components/lob-messaging/lob-messaging.component';

const routes: Routes = [
  { path:"competition-market-positioning", 
    component: CompetitionMarketPositioningComponent,
    // canActivate: [AuthGuard]
  },
  { path:"company-details/:name", 
    component: CompanyDetailsComponent,
    //canActivate: [AuthGuard]
  },
];

@NgModule({
  imports: [
    RouterModule.forRoot(routes,{ useHash: true })
  ],
  declarations: []
})
export class CompetitionMarketPositioningRoutingModule { }
