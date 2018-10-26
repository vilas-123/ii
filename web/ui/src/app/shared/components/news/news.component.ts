import { Component, OnInit, Input } from '@angular/core';
import { map } from 'rxjs/operators';

@Component({
  selector: 'app-news',
  templateUrl: './news.component.html',
  styleUrls: ['./news.component.css']
})
export class NewsComponent implements OnInit {
  @Input() newsData:any;
  KeyArr:any = [];
  ValueArr:any = [];
  recommendationData = {};
  constructor() { }
  ngOnInit() {
    console.log("news data",this.newsData);
    this.recommendationData ={};
    this.recommendationData['opportunity_id'] = this.newsData.opportunity_id;
    this.recommendationData['widget_key'] = "recent_news";
    this.recommendationData['recommendations'] = this.newsData.analyst_recommendations;

    this.createNewsArr(this.newsData);
  }

  createNewsArr(data){
    for (const key in data) {
      if (data.hasOwnProperty(key) && key != "analyst_recommendations" && key != "opportunity_id") {
        this.KeyArr.push(key);
        this.ValueArr.push(data[key]);
      }
    }
  }

}
