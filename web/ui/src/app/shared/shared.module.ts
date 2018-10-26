import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HeaderComponent } from './components/header/header.component';
import { OpportunitiesComponent } from './components/opportunities/opportunities.component';
import { WeeklyChartComponent } from '../company-details/components/weekly-chart/weekly-chart.component';
import { NewsComponent } from './components/news/news.component';
import {SuiModule} from 'ng2-semantic-ui';
import { FormsModule } from '@angular/forms'
import { MapComponent } from './components/map/map.component';
import { RemoveUnderscorePipe } from './pipes/removenderscore.pipe';
import { MailerComponent } from './components/mailer/mailer.component';
import { ModalPopupComponent } from './components/modal-popup/modal-popup.component';

@NgModule({
  imports: [
    CommonModule,
    SuiModule,
    FormsModule

  ],
  declarations: [HeaderComponent, OpportunitiesComponent, WeeklyChartComponent,NewsComponent,MapComponent,RemoveUnderscorePipe, MailerComponent, ModalPopupComponent],
  exports : [HeaderComponent, OpportunitiesComponent, WeeklyChartComponent,NewsComponent,MapComponent, RemoveUnderscorePipe, ModalPopupComponent],
  entryComponents: [ModalPopupComponent]
})
export class SharedModule { }
