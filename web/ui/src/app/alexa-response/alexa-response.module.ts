import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AlexaResponseRoutingModule } from './alexa-response-routing.module';
import { AlexaResponseComponent } from './components/alexa-response.component';
import { SharedModule } from '../shared/shared.module';
import { FormsModule } from '@angular/forms';
import { SuiModule } from 'ng2-semantic-ui';


@NgModule({
  imports: [
    CommonModule,
    AlexaResponseRoutingModule,
    SharedModule,
    FormsModule,
    SuiModule
  ],
  declarations: [AlexaResponseComponent]
})
export class AlexaResponseModule { }
 