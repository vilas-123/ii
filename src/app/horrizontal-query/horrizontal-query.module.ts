import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HorrizontalQueryRoutingModule } from './horrizontal-query-routing.module';
import { HorrizontalQueryComponent } from './components/horrizontal-query/horrizontal-query.component';

@NgModule({
  imports: [
    CommonModule,
    HorrizontalQueryRoutingModule
  ],
  declarations: [HorrizontalQueryComponent]
})
export class HorrizontalQueryModule { }
