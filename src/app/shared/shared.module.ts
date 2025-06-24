import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HeaderComponent } from './components/header/header.component';
import { OpportunitiesComponent } from './components/opportunities/opportunities.component';
import { WeeklyChartComponent } from '../company-details/components/weekly-chart/weekly-chart.component';
import { WeeklyChartMobileComponent } from '../company-details/components/weekly-chart-mobile/weekly-chart.component';
import { NewsComponent } from './components/news/news.component';
import {SuiModule} from 'ng2-semantic-ui';
import { FormsModule, ReactiveFormsModule } from '@angular/forms'
import { MapComponent } from './components/map/map.component';
import { MobileMapComponent } from './components/mobile-map/map.component';
import { SortPipe } from './pipes/sort.pipe';
import { RemoveUnderscorePipe } from './pipes/removenderscore.pipe';

import { MailerComponent } from './components/mailer/mailer.component';
import { ModalPopupComponent } from './components/modal-popup/modal-popup.component';
import { RecommendationComponent } from './components/recommendation/recommendation.component';
import { TruncateModule } from 'ng2-truncate';
import {MatChipsModule} from '@angular/material/chips';
// import {MatIconModule} from '@angular/material/icon';
import {MatFormFieldModule} from '@angular/material/form-field';
import {MatInputModule} from '@angular/material/input';
import { NgxTypeaheadModule } from 'ngx-typeahead';
import { NgSelectModule } from '@ng-select/ng-select';
import { PdfViewerComponent } from './components/pdfviewer/pdf-viewer.component';
import { PdfViewerModule } from 'ng2-pdf-viewer';
import { IctComponent } from '../company-details/components/ict/ict.component';
import { ChartsModule } from 'ng2-charts/ng2-charts';//imported for chart
import { MatrixComponent } from "../home/components/matrix/matrix.component";
import { AccountNameComponent } from '../home/components/account-name/account-name.component';
import { PropensityChartComponent } from '../propensity/components/propensity-chart/propensity-chart.component';
import { NotfoundComponent } from './components/notfound/notfound.component';
import { SWOTAnalysiComponent } from '../company-details/components/swotanalysi/swotanalysi.component';
import { OverviewComponent } from '../company-details/components/overview/overview.component';
import { UploadExcelComponent } from './components/upload-excel/upload-excel.component';
import { MatAutocompleteModule, MatDatepickerModule } from '@angular/material';
import { ModalComponent } from './components/modal/modal.component';
import { ModalService } from './services/modal-service/modal.service';
import {MatMenuModule} from '@angular/material/menu';
import {MatButtonModule} from '@angular/material/button';
import { ProductContentComponent } from '../propensity/components/product-content/product-content.component';
import {MatDialogModule} from '@angular/material/dialog';
import { HelpComponent } from './components/help/help.component';
import {MatIconModule} from '@angular/material/icon';
import {MatButtonToggleModule} from '@angular/material/button-toggle';
import { SettingformComponent } from './components/settingform/settingform.component';
import { EventEmitterService } from './services/event-emitter/event-emitter.service';
import { ResearchpptPopupComponent } from './components/researchppt-popup/researchppt-popup.component';
import { NgxExtendedPdfViewerModule } from 'ngx-extended-pdf-viewer';
import { PptdownloadformComponent } from './components/pptdownloadform/pptdownloadform.component';
import { NewRequestFormComponent } from './components/new-request-form/new-request-form.component';
import { NewRequestFormDatabaseComponent } from './components/new-request-database-form/new-request-database-form.component';
import { DownloadUsageReportFormComponent } from './components/download-usage-report-form/download-usage-report-form.component';
import { UploadAsmiDataComponent } from './components/upload-asmi-data/upload-asmi-data.component';
import { LayoutModule } from '@angular/cdk/layout';
import { SemicolonLineBreakPipe } from './pipes/semicolon-line-break.pipe';
import { CharPipe } from './pipes/char.pipe';
import { UploadglobaldataComponent } from './components/uploadglobaldata/uploadglobaldata.component';

@NgModule({
  imports: [
    CommonModule,
    SuiModule,
    FormsModule,
    ReactiveFormsModule,
    TruncateModule,
    MatChipsModule,
    // MatIconModule,
    MatFormFieldModule,
    MatInputModule,
    NgxTypeaheadModule,
    NgSelectModule,
    PdfViewerModule,
    ChartsModule,
    MatMenuModule,
    MatButtonModule,
    MatDialogModule,
    MatIconModule,
    MatButtonToggleModule,
    MatAutocompleteModule,
    NgxExtendedPdfViewerModule,
    MatDatepickerModule,
    LayoutModule
  ],
  declarations: [HeaderComponent, OpportunitiesComponent, WeeklyChartComponent, WeeklyChartMobileComponent, NewsComponent, MapComponent, MobileMapComponent,SortPipe,  RemoveUnderscorePipe, SemicolonLineBreakPipe,MatrixComponent, CharPipe, MailerComponent, RecommendationComponent,AccountNameComponent, ModalPopupComponent,PdfViewerComponent,IctComponent, PropensityChartComponent, NotfoundComponent,SWOTAnalysiComponent, OverviewComponent, UploadExcelComponent, ModalComponent, ProductContentComponent, HelpComponent, SettingformComponent,ResearchpptPopupComponent,PptdownloadformComponent, NewRequestFormComponent,NewRequestFormDatabaseComponent, DownloadUsageReportFormComponent, UploadAsmiDataComponent, UploadglobaldataComponent],
  exports: [HeaderComponent, OpportunitiesComponent, WeeklyChartComponent, WeeklyChartMobileComponent, NewsComponent, MapComponent, MobileMapComponent,SortPipe,  RemoveUnderscorePipe, SemicolonLineBreakPipe, CharPipe, RecommendationComponent, ModalPopupComponent,AccountNameComponent, MailerComponent,PdfViewerComponent,IctComponent, PropensityChartComponent,SWOTAnalysiComponent, OverviewComponent, UploadExcelComponent, MatChipsModule, ModalComponent, ProductContentComponent, HelpComponent, SettingformComponent,ResearchpptPopupComponent,PptdownloadformComponent, NewRequestFormComponent,NewRequestFormDatabaseComponent, DownloadUsageReportFormComponent, UploadAsmiDataComponent,UploadglobaldataComponent],
  entryComponents: [ModalPopupComponent, HelpComponent, SettingformComponent,ResearchpptPopupComponent, PptdownloadformComponent, NewRequestFormComponent,NewRequestFormDatabaseComponent, DownloadUsageReportFormComponent, UploadAsmiDataComponent,UploadglobaldataComponent],
  providers: [
        ModalService,
        EventEmitterService
    ],

})
export class SharedModule {
  static forRoot(): any {

  }
}
