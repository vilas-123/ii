import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { AccountNameComponent } from './components/account-name/account-name.component';
import { HomeComponent } from './components/home/home.component';
import { OpportunitiespageComponent } from './components/opportunitiespage/opportunitiespage.component';
import { AuthGuardHome, AuthGuard } from './auth.gaurd';

const routes: Routes = [
  {path:"", component: HomeComponent, canActivate: [AuthGuardHome]},
  {path:"show-opportunities", component: OpportunitiespageComponent, canActivate: [AuthGuard]},
  {path:"show-opportunities/:id", component: OpportunitiespageComponent, canActivate: [AuthGuard]}
];


@NgModule({
  imports: [ RouterModule.forRoot(routes,{ useHash: true }) ],
exports: [ RouterModule ]
})

export class HomeRoutingModule { }
