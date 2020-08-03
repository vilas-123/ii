import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatTabsModule } from '@angular/material/tabs';

import { V3PropensityRoutingModule } from './v3-propensity-routing.module';
import { TabsComponent } from './componenets/tabs/tabs.component';
import { HomeComponent } from './componenets/home/home.component';

@NgModule({
  imports: [
    CommonModule,
    V3PropensityRoutingModule,
    MatTabsModule
  ],
  declarations: [TabsComponent, HomeComponent]
})
export class V3PropensityModule { }
