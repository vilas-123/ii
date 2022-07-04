import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CompetitionMarketPositioningComponent } from './components/competition-market-positioning/competition-market-positioning.component';
import { Routes } from '@angular/router';
import { AuthGuard } from '../home/auth.gaurd';
import { CompetitionMarketPositioningRoutingModule } from './competition-market-positioning-routing.module';
import { SuiModule } from 'ng2-semantic-ui';
import { NgSelectModule } from '@ng-select/ng-select';
import { SharedModule } from '../shared/shared.module';
import { FormsModule } from '@angular/forms';

@NgModule({
  imports: [
    CommonModule,
    CompetitionMarketPositioningRoutingModule,
    SuiModule,
    NgSelectModule,
    SharedModule,
    FormsModule
  ],
  declarations: [CompetitionMarketPositioningComponent]
})
export class CompetitionMarketPositioningModule { }
