import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { AccountNameComponent } from './components/account-name/account-name.component';
import { HomeComponent } from './components/home/home.component';


const routes: Routes = [
  {path:"", component: HomeComponent}
];


@NgModule({
  imports: [ RouterModule.forRoot(routes,{ useHash: true }) ],
exports: [ RouterModule ]
})

export class HomeRoutingModule { }
