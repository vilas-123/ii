import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { AccountNameComponent } from './components/account-name/account-name.component';
import { HomeComponent } from './components/home/home.component'; 
import {MatrixComponent} from './components/matrix/matrix.component'
import { OpportunitiespageComponent } from './components/opportunitiespage/opportunitiespage.component';
import { AuthGuardHome, AuthGuard } from './auth.gaurd';
import { DeepDiveComponent } from './components/deep-dive/deep-dive.component';
import { SummaryViewComponent } from './components/summary-view/summary-view.component';

// for normal 
// const routes: Routes = [
//   {path:"test", component: HomeComponent, canActivate: [AuthGuardHome]},
//   {path:"home", component: HomeComponent, canActivate: [AuthGuard]},
//   {path:"show-opportunities", component: OpportunitiespageComponent, canActivate: [AuthGuard]},
//   // {path:"show-opportunities/:id", component: OpportunitiespageComponent, canActivate: [AuthGuard]},
//   {path:"show-opportunities/:accId/:oppId", component: OpportunitiespageComponent, canActivate: [AuthGuard]},
// ];

 // only for Propensity
  const routes: Routes = [
    {path:"account-deep-dive", component: AccountNameComponent},
    {path:"deep-dive", component: DeepDiveComponent},
    {path:"summary-view", component: SummaryViewComponent},
    {path:"matrix-view", component: MatrixComponent},
  ];


@NgModule({
  imports: [ RouterModule.forRoot(routes,{ useHash: true }) ],
  exports: [ RouterModule ]
})

export class HomeRoutingModule { }
