import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnalystRoutingModule } from './/analyst-routing.module';
import { AnalystPageComponent } from './components/analyst-page/analyst-page.component';
import { FormsModule } from '@angular/forms'
import {SuiModule} from 'ng2-semantic-ui';

@NgModule({
  imports: [
    CommonModule,
    AnalystRoutingModule,
    FormsModule,
    SuiModule
  ],
  declarations: [AnalystPageComponent]
})
export class AnalystModule { }
