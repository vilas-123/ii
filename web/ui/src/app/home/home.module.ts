import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AccountNameComponent } from './components/account-name/account-name.component';
import { HomeRoutingModule } from './/home-routing.module';
import { HomeComponent } from './components/home/home.component';
import { SharedModule } from '../shared/shared.module';



@NgModule({
  imports: [
    CommonModule,
    HomeRoutingModule,
    SharedModule
  ],
  declarations: [AccountNameComponent, HomeComponent]
})
export class HomeModule { }
