import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HeaderComponent } from './components/header/header.component';
import { OpportunitiesComponent } from './components/opportunities/opportunities.component';

@NgModule({
  imports: [
    CommonModule
  ],
  declarations: [HeaderComponent, OpportunitiesComponent],
  exports : [HeaderComponent, OpportunitiesComponent]
})
export class SharedModule { }
