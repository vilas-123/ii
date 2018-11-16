import { Component } from '@angular/core';
import { CommonServiceService } from './shared/services/common/common-service.service';

@Component({
  selector: 'app-root',
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.css']
})
export class AppComponent {
  title = 'app';
  test = "";
  constructor(public common: CommonServiceService ){

  }
}
