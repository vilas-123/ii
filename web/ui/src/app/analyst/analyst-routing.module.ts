import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnalystPageComponent } from './components/analyst-page/analyst-page.component';
import { RouterModule, Routes } from '@angular/router';

const routes: Routes = [
  {path:"analyst-page", component: AnalystPageComponent}
];

@NgModule({
  imports: [ RouterModule.forRoot(routes,{ useHash: true }) ],
exports: [ RouterModule ]
})
export class AnalystRoutingModule { }
