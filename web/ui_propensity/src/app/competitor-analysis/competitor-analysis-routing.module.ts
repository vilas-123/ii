import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { CompetitorAnalysisComponent } from './components/competitor-analysis/competitor-analysis.component';
import { AuthGuardHome, AuthGuard } from '../home/auth.gaurd';
import { TwitterComponent } from '../twitter/components/twitter/twitter.component';

const routes: Routes = [
  // {path:"competitor-analysis", component: CompetitorAnalysisComponent,canActivate: [AuthGuard]}
  {path:"competitor-analysis", component: TwitterComponent,canActivate: [AuthGuard]}
];

@NgModule({
  imports: [
    CommonModule,
    RouterModule.forRoot(routes,{ useHash: true })
  ],
  declarations: []
})
export class CompetitorAnalysisRoutingModule { }
