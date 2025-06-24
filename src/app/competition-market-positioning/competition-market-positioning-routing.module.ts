import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { CompetitionMarketPositioningComponent } from './components/competition-market-positioning/competition-market-positioning.component';
import { AuthGuard } from '../home/auth.gaurd';
import { CompanyDetailsComponent } from './components/company-details/company-details.component';
import { CompareComponent } from './components/compare/compare.component';
import { WebTrackingComponent } from './components/web-tracking/web-tracking.component';

const routes: Routes = [ 
  { path:"competition-market-positioning", 
    component: CompetitionMarketPositioningComponent,
    // canActivate: [AuthGuard]
  },
  { path:"company-details/:name", 
    component: CompanyDetailsComponent,
    //canActivate: [AuthGuard]
  },
  { path:"compare/:name", 
    component: CompareComponent,
    //canActivate: [AuthGuard]
  },
  { path:"web-tracking", 
    component: WebTrackingComponent,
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
