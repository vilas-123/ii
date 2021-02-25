import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ExportContactsRoutingModule } from './export-contacts-routing.module';
import { ExportContactsComponent } from './components/export-contacts/export-contacts.component';
import { FormsModule } from '@angular/forms';
import {SuiModule} from 'ng2-semantic-ui';
import { NgSelectModule } from '@ng-select/ng-select';
import { SharedModule } from '../shared/shared.module';

@NgModule({
  imports: [
    CommonModule,
    ExportContactsRoutingModule,
    FormsModule,
    SuiModule,
    NgSelectModule,
    SharedModule
  ],
  declarations: [ExportContactsComponent]
})
export class ExportContactsModule { }
