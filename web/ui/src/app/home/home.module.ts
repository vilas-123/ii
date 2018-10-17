import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AccountNameComponent } from './components/account-name/account-name.component';
import { HomeRoutingModule } from './/home-routing.module';
import { HomeComponent } from './components/home/home.component';
import { SharedModule } from '../shared/shared.module';
import { OpportunitiespageComponent } from './components/opportunitiespage/opportunitiespage.component';
import { FormsModule } from '@angular/forms'
import {SuiModule} from 'ng2-semantic-ui';
import {MatSelectModule} from '@angular/material/select';
import { RemoveUnderscorePipe } from '../shared/pipes/removenderscore.pipe';
import { MapComponent } from '../shared/components/map/map.component';



@NgModule({
  imports: [
    CommonModule,
    HomeRoutingModule,
    SharedModule,
    SuiModule,
    FormsModule,
    MatSelectModule
  ],
  declarations: [AccountNameComponent, HomeComponent, OpportunitiespageComponent,RemoveUnderscorePipe,MapComponent]
})
export class HomeModule { }
