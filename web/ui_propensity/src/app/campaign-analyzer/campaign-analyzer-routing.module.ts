import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CampaignAnalyzerComponent } from './components/campaign-analyzer/campaign-analyzer.component';
import { AuthGuard } from '../home/auth.gaurd';
import { Routes, RouterModule } from '@angular/router';

const routes: Routes = [
  {path: "campaign-analyzer", component: CampaignAnalyzerComponent, canActivate: [AuthGuard]}
];

@NgModule({
  imports: [
    CommonModule,
    RouterModule.forRoot(routes, {useHash: true})
  ],
  declarations: []
})
export class CampaignAnalyzerRoutingModule { }
