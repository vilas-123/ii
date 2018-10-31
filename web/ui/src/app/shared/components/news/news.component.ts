import { Component, OnInit, Input, Output, SimpleChanges, OnChanges } from '@angular/core';
import { map } from 'rxjs/operators';
import { EventEmitter } from '@angular/core';

@Component({
  selector: 'app-news',
  templateUrl: './news.component.html',
  styleUrls: ['./news.component.css']
})
export class NewsComponent implements OnInit, OnChanges{
  @Input() newsData:any;
  @Output() valueChange = new EventEmitter();
  @Output() hottipChange = new EventEmitter();
  KeyArr:any = [];
  ValueArr:any = [];
  recommendationData = {};
  constructor() { }
  ngOnInit() {
    this.recommendationData ={};
    this.recommendationData['opportunity_id'] = this.newsData.opportunity_id;
    this.recommendationData['widget_key'] = "recent_news";
    this.recommendationData['recommendations'] = this.newsData.analyst_recommendations;

   
    // console.log('newsData============',this.newsData)
  }

  displayChange(item){
    this.valueChange = item.statement;
    this.hottipChange.emit(item);
  }

  createNewsArr(data){
    // console.log('======data======',data)
    for (const key in data) {
      if (data.hasOwnProperty(key) && key != "analyst_recommendations" && key != "opportunity_id") {
        this.KeyArr.push(key);
        this.ValueArr.push(data[key]);
      }
    }
  }

  ngOnChanges(changes: SimpleChanges){
    // console.log('newsData1111============',this.newsData)
    this.createNewsArr(this.newsData);
  }

}
