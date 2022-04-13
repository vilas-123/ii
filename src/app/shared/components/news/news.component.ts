import { Component, OnInit, Input, Output, SimpleChanges, OnChanges } from '@angular/core';
import { map } from 'rxjs/operators';
import { EventEmitter } from '@angular/core';
import { CommonServiceService } from '../../services/common/common-service.service';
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
  categoryArr: any = [];
  categorySelected: any = [];
  recommendationData = {};
  tableLoader: boolean = false;

  constructor(public common: CommonServiceService) { }
  ngOnInit() {

    this.recommendationData ={};
    this.recommendationData['recommendations'] = [];
  }

  displayChange(item){
    this.valueChange = item.statement;
    this.hottipChange.emit(item);
  }

  createNewsArr(data){
    for (const key in data) {
      if (data.hasOwnProperty(key) && key != "analyst_recommendations" && key != "opportunity_id") {
        this.KeyArr.push(key);
        this.ValueArr.push(data[key]);
      }
    }
  }

  createNewsArrOld(){
    this.tableLoader = true;
    this.KeyArr = [];
    this.ValueArr = [];

    if(!this.categorySelected.length){
      console.log("pp1", this.newsData)
      for (let key in this.newsData) {
        if(this.newsData.hasOwnProperty(key) && key != "analyst_recommendations" && key != "opportunity_id" && key != 'filters'){
          console.log("pp12", this.newsData)
          for (let subKey in this.newsData[key]) {
              this.KeyArr.push(subKey);
              this.ValueArr.push(this.newsData[key][subKey]);
              console.log("pp13", this.KeyArr, this.ValueArr)
              console.log("pp14", subKey, this.newsData[key][subKey])
          }
        } else if(key == 'filters'){
          console.log("pp15", this.newsData[key])
          this.createFilters(this.newsData[key]);
        }
      }
      setTimeout(()=>{
        this.tableLoader = false;
      }, 500)
      
    } else {
      for (let key in this.newsData) {
        if(this.newsData.hasOwnProperty(key) && key != "analyst_recommendations" && key != "opportunity_id" && key != 'filters' && this.categorySelected.indexOf(key) != -1){
          for (let subKey in this.newsData[key]) {
              this.KeyArr.push(subKey);
              this.ValueArr.push(this.newsData[key][subKey]);
          }
        }
      }
      setTimeout(()=>{
        this.tableLoader = false;
      }, 500)
    }
  }

  createFilters(data){
    this.categoryArr = [];
    this.categoryArr = data;
  }

  ngOnChanges(changes: SimpleChanges){
    this.createNewsArr(this.newsData);

    this.recommendationData ={};
    this.recommendationData['opportunity_id'] = this.newsData.opportunity_id;
    this.recommendationData['widget_key'] = "recent_news";
    this.recommendationData['recommendations'] = this.newsData.analyst_recommendations;

  }

}
