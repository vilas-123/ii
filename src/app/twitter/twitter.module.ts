import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { TwitterRoutingModule } from './twitter-routing.module';
import { TwitterComponent } from './components/twitter/twitter.component';
import {SuiModule} from 'ng2-semantic-ui';
import { FormsModule } from '@angular/forms';
import {MatAutocompleteModule} from '@angular/material/autocomplete';
import {MatDatepickerModule} from '@angular/material/datepicker';
import {MatInputModule} from '@angular/material/input';
import {MatNativeDateModule} from '@angular/material/core';
import {DateAdapter} from '@angular/material';
import { DateFormat } from './components/twitter/date-format';
import { SharedModule } from '../shared/shared.module';
import { NgSelectModule } from '@ng-select/ng-select';
import { FilterPipe} from './components/twitter/filter.pipe';
import { LayoutModule } from '@angular/cdk/layout';

@NgModule({
  imports: [
    CommonModule,
    TwitterRoutingModule,
    SuiModule,
    FormsModule,
    MatAutocompleteModule,
    MatInputModule,
    MatDatepickerModule,
    MatNativeDateModule,
    SharedModule,
    NgSelectModule,
    LayoutModule
  ],
  declarations: [TwitterComponent, FilterPipe],
  providers: [
    { provide: DateAdapter, useClass: DateFormat },
  ],
})
export class TwitterModule {
  constructor(private dateAdapter:DateAdapter<Date>) {
		dateAdapter.setLocale('en-in'); // DD/MM/YYYY
	}
}
