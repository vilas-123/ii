import { Component, OnInit } from '@angular/core';
import { map } from 'rxjs/operators';
import { ApiDataService } from '../../services/api-data.service';

@Component({
  selector: 'app-news',
  templateUrl: './news.component.html',
  styleUrls: ['./news.component.css']
})
export class NewsComponent implements OnInit {
  newslist: any = [];
  constructor(private ApiData: ApiDataService) { }

  ngOnInit() {

    this.ApiData.getRecentDevelopmentData().subscribe(
      ( data ) => {
        // console.log('getRecentDevelopmentData',  data['recent_development_data']);
        this.newslist = data['recent_development_data']['company_data']['data']['news of the week'].map( res => res);
        // this.newslist = data['recent_development_data']['company_data']['data']['news of the week'];

      }
    );

  }


}
