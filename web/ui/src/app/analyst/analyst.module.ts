import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnalystRoutingModule } from './/analyst-routing.module';
import { AnalystPageComponent } from './components/analyst-page/analyst-page/analyst-page.component';

@NgModule({
  imports: [
    CommonModule,
    AnalystRoutingModule
  ],
  declarations: [AnalystPageComponent]
})
export class AnalystModule { }
