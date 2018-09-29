import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { AccountNameComponent } from './components/account-name/account-name.component';
import { HomeComponent } from './components/home/home.component';
import { OpportunitiespageComponent } from './components/opportunitiespage/opportunitiespage.component';


const routes: Routes = [
  {path:"", component: HomeComponent},
  {path:"show-opportunities", component: OpportunitiespageComponent},
  {path:"show-opportunities/:id", component: OpportunitiespageComponent}
];


@NgModule({
  imports: [ RouterModule.forRoot(routes,{ useHash: true }) ],
exports: [ RouterModule ]
})

export class HomeRoutingModule { }
