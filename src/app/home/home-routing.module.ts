import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { AccountNameComponent } from './components/account-name/account-name.component';
import { HomeComponent } from './components/home/home.component'; 
import {MatrixComponent} from './components/matrix/matrix.component'
import { OpportunitiespageComponent } from './components/opportunitiespage/opportunitiespage.component';
import { AuthGuardHome, AuthGuard } from './auth.gaurd';

// for normal 
// const routes: Routes = [
//   {path:"test", component: HomeComponent, canActivate: [AuthGuardHome]},
//   {path:"home", component: HomeComponent, canActivate: [AuthGuard]},
//   {path:"show-opportunities", component: OpportunitiespageComponent, canActivate: [AuthGuard]},
//   // {path:"show-opportunities/:id", component: OpportunitiespageComponent, canActivate: [AuthGuard]},
//   {path:"show-opportunities/:accId/:oppId", component: OpportunitiespageComponent, canActivate: [AuthGuard]},
// ];

 // only for Propensity
  const routes: Routes = [];


@NgModule({
  imports: [ RouterModule.forRoot(routes,{ useHash: true }) ],
  exports: [ RouterModule ]
})

export class HomeRoutingModule { }
