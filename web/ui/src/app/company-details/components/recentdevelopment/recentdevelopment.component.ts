import { ApiDataService } from './../../services/api-data.service';
import { Component, OnInit } from '@angular/core';

@Component({
  selector: 'app-recentdevelopment',
  templateUrl: './recentdevelopment.component.html'
})
export class RecentdevelopmentComponent implements OnInit {
  recentDatas:any;

  constructor(private apidata: ApiDataService) { }

  ngOnInit() {
    this.apidata.getRecentDevelopmentData().subscribe(
      (data) => { 
        this.recentDatas = data;
        console.log(this.recentDatas)
      },
      error => console.log(error),
      () => console.log('Done')
    );
  }

}
