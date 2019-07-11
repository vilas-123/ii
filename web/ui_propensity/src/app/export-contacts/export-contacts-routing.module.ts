import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ExportContactsComponent } from './components/export-contacts/export-contacts.component';
import { AuthGuard } from '../home/auth.gaurd';
import { Routes } from '@angular/router';
import { RouterModule } from '@angular/router';

const routes: Routes = [
  {path:"export-contacts", component: ExportContactsComponent,canActivate: [AuthGuard]}
];

@NgModule({
  imports: [
    CommonModule,
    RouterModule.forRoot(routes,{ useHash: true })
  ],
  declarations: []
})
export class ExportContactsRoutingModule { }
