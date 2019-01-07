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
import { ModalPopupComponent } from './components/modal-popup/modal-popup.component';
import { RecommendationComponent } from './components/recommendation/recommendation.component';
import { TruncateModule } from 'ng2-truncate';
import { NgxTypeaheadModule } from 'ngx-typeahead';
import { NgSelectModule } from '@ng-select/ng-select';
import { IctComponent } from '../company-details/components/ict/ict.component';
import { ChartsModule } from 'ng2-charts/ng2-charts';//imported for chart
import { AccountNameComponent } from '../home/components/account-name/account-name.component';


@NgModule({
  imports: [
    CommonModule,
    SuiModule,
    FormsModule,
    ReactiveFormsModule,
    TruncateModule,
    NgxTypeaheadModule,
    NgSelectModule,
    ChartsModule
  ],
  declarations: [HeaderComponent, OpportunitiesComponent, WeeklyChartComponent, NewsComponent, MapComponent, RemoveUnderscorePipe, RecommendationComponent,AccountNameComponent, ModalPopupComponent,IctComponent],
  exports: [HeaderComponent, OpportunitiesComponent, WeeklyChartComponent, NewsComponent, MapComponent, RemoveUnderscorePipe, RecommendationComponent, ModalPopupComponent,AccountNameComponent,IctComponent],
  entryComponents: [ModalPopupComponent]
})
export class SharedModule {
  static forRoot(): any {

  }
}
