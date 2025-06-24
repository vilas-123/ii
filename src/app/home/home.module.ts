import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
// import { AccountNameComponent } from './components/account-name/account-name.component';
import { HomeRoutingModule } from './/home-routing.module';
import { HomeComponent } from './components/home/home.component';
import { SharedModule } from '../shared/shared.module';
import { OpportunitiespageComponent } from './components/opportunitiespage/opportunitiespage.component';
import { FormsModule, ReactiveFormsModule } from '@angular/forms'
import {SuiModule} from 'ng2-semantic-ui';
import {MatSelectModule} from '@angular/material/select';

import { AuthGuardHome, AuthGuard } from './auth.gaurd';
// import { ModalPopupComponent } from '../shared/components/modal-popup/modal-popup.component';
import { MailerComponent } from '../shared/components/mailer/mailer.component';
import { ManageCompetitorComponent } from './components/manage-competitor/manage-competitor.component';
import { DeepDiveComponent } from './components/deep-dive/deep-dive.component';
import { SummaryViewComponent } from './components/summary-view/summary-view.component';
import { NgSelectModule } from '@ng-select/ng-select';
import { from } from 'rxjs';

@NgModule({
  imports: [
    CommonModule,
    HomeRoutingModule,
    SharedModule,
    SuiModule,
    FormsModule,
    ReactiveFormsModule,
    MatSelectModule,
    NgSelectModule
  ],
  declarations: [HomeComponent, OpportunitiespageComponent, ManageCompetitorComponent,DeepDiveComponent,SummaryViewComponent],
  entryComponents: [MailerComponent]
})
export class HomeModule { }
