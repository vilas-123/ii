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

@NgModule({
  imports: [
    CommonModule,
    TwitterRoutingModule,
    SuiModule,
    FormsModule,
    MatAutocompleteModule,
    MatInputModule,
    MatDatepickerModule,
    MatNativeDateModule
  ],
  declarations: [TwitterComponent],
  providers: [
    { provide: DateAdapter, useClass: DateFormat },
  ],
})
export class TwitterModule {
  constructor(private dateAdapter:DateAdapter<Date>) {
		dateAdapter.setLocale('en-in'); // DD/MM/YYYY
	}
}
