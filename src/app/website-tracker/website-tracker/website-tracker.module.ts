import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { BrowserModule } from '@angular/platform-browser';
import { BrowserAnimationsModule } from '@angular/platform-browser/animations';
import { TruncateModule } from 'ng2-truncate';
import { SharedModule } from '../../shared/shared.module';
import { NgSelectModule } from '@ng-select/ng-select';

import {SuiModule} from 'ng2-semantic-ui';
import { FormsModule } from '@angular/forms'
import  {WebsiteTrackerComponent} from '../components/website-tracker/website-tracker.component'
import { WebsiteTrackerRoutingModule } from './website-tracker-routing.module';
import { WebsiteTrackerService} from '../services/website-tracker.service';
@NgModule({
  imports: [
    CommonModule,
    BrowserModule,
    BrowserAnimationsModule,
    SharedModule,
    TruncateModule,
    SuiModule,
    FormsModule,
    NgSelectModule,
    WebsiteTrackerRoutingModule
  ],
  declarations: [
    WebsiteTrackerComponent
  ], providers: [
    WebsiteTrackerService
  ]
})
export class WebsiteTrackerModule { }
