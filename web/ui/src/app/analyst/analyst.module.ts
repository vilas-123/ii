import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnalystRoutingModule } from './/analyst-routing.module';
import { AnalystPageComponent } from './components/analyst-page/analyst-page.component';
import { FormsModule } from '@angular/forms'
import {SuiModule} from 'ng2-semantic-ui';
// import { RemoveUnderscorePipe } from '../shared/pipes/removenderscore.pipe';
import { TruncateModule } from 'ng2-truncate';
import { SharedModule } from '../shared/shared.module';


@NgModule({
  imports: [
    CommonModule,
    AnalystRoutingModule,
    FormsModule,
    SuiModule,
    TruncateModule,
    SharedModule
  ],
  declarations: [AnalystPageComponent]
})
export class AnalystModule { }
