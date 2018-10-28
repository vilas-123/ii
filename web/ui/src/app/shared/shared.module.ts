import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HeaderComponent } from './components/header/header.component';
import { OpportunitiesComponent } from './components/opportunities/opportunities.component';
import { WeeklyChartComponent } from '../company-details/components/weekly-chart/weekly-chart.component';
import { NewsComponent } from './components/news/news.component';
import {SuiModule} from 'ng2-semantic-ui';
import { FormsModule, ReactiveFormsModule } from '@angular/forms'
import { MapComponent } from './components/map/map.component';
import { RemoveUnderscorePipe } from './pipes/removenderscore.pipe';
import { MailerComponent } from './components/mailer/mailer.component';
import { ModalPopupComponent } from './components/modal-popup/modal-popup.component';
import { RecommendationComponent } from './components/recommendation/recommendation.component';
import { TruncateModule } from 'ng2-truncate';

@NgModule({
  imports: [
    CommonModule,
    SuiModule,
    FormsModule,
    ReactiveFormsModule,
    TruncateModule
  ],
  declarations: [HeaderComponent, OpportunitiesComponent, WeeklyChartComponent, NewsComponent, MapComponent, RemoveUnderscorePipe, MailerComponent, RecommendationComponent, ModalPopupComponent],
  exports: [HeaderComponent, OpportunitiesComponent, WeeklyChartComponent, NewsComponent, MapComponent, RemoveUnderscorePipe, RecommendationComponent, ModalPopupComponent, MailerComponent],
  entryComponents: [ModalPopupComponent]
})
export class SharedModule {
  static forRoot(): any {

  }
}
