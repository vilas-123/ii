import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Routes } from '@angular/router';
import { NotfoundComponent } from './shared/components/notfound/notfound.component';
import { Router } from '@angular/router';

const routes: Routes = [
  {path: '404', component: NotfoundComponent}
];

@NgModule({
  imports: [ RouterModule.forRoot(routes,{ useHash: true }) ],
exports: [ RouterModule ]
})
export class AppRoutingModule {
  constructor(private router: Router) {
    //if route not found redirect 404 page
    this.router.errorHandler = (error: any) => {
        this.router.navigate(['404']); // or redirect to default route
    }
  }
}
