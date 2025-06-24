import { Component, EventEmitter, Input, OnInit, Output, SimpleChanges } from '@angular/core'; 
import { Subscription } from 'rxjs';
import { CompetitorDashboardService } from 'src/app/competitor-dashboard/services/competitor-dashboard.service';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { CompanyDetailsService } from '../../services/company-details.service';

@Component({
  selector: 'app-cmp-news',
  templateUrl: './cmp-news.component.html',
  styleUrls: ['./cmp-news.component.css']
})
export class CmpNewsComponent implements OnInit {
  @Input() newsData:any;
  @Input() newsData1:any;
  selectedWidgetTabIndex: number = 0;
  @Output() valueChange = new EventEmitter();
  @Output() hottipChange = new EventEmitter();
  KeyArr:any = [];
  ValueArr:any = [];
  categoryArr: any = [];
  categorySelected: any = [];
  recommendationData = {};
  tableLoader: boolean = false;
  TabularData: any;
  isActiveButton=false;
  constructor(public common: CommonServiceService) { }
  ngOnInit() { 
    this.recommendationData ={};
    this.recommendationData['recommendations'] = [];
  }

  displayChange(item){
    this.valueChange = item.statement;
    this.hottipChange.emit(item);
  }

  createNewsArrOld(data){
    for (const key in data) {
      if (data.hasOwnProperty(key) && key != "analyst_recommendations" && key != "opportunity_id") {
        this.KeyArr.push(key);
        this.ValueArr.push(data[key]);
      }
    }
  }
selectButton(data, index){
  // let actb =this.categorySelected.indexOf(data)
// if(actb ==-1){ 
  // this.categorySelected.splice(actb,1); 
 this.categorySelected=[data];
  this.selectedWidgetTabIndex=index;
// }if(actb !=-1){
//  this.isActiveButton=false;
// this.categorySelected.splice(actb,1); 
//  this.categorySelected.push(data);
//  this.selectedWidgetTabIndex=0;
// }
this.createNewsArr()
}
  createNewsArr(){  
    this.tableLoader = true;
    this.KeyArr = [];
    this.ValueArr = [];
    // console.log(JSON.stringify(this.newsData1) + "gsgsdsdsgdsg")
    if(!this.categorySelected.length){
      for (let key in this.newsData1.company_data.filter_data) { 
        if(this.newsData1.company_data.filter_data.hasOwnProperty(key) && key != "analyst_recommendations" && key != "opportunity_id" && key != 'filters' && key != 'selected_filter'){
          for (let subKey in this.newsData1.company_data.filter_data[key]) { 
              this.KeyArr.push(subKey);
              this.ValueArr.push(this.newsData1.company_data.filter_data[key][subKey]);
          }
        } else if(key == 'filters'){
          this.createFilters(this.newsData1.company_data.filter_data[key]);
        }
      }
      setTimeout(()=>{
        this.tableLoader = false;
      }, 500)
      
    } else {
      for (let key in this.newsData1.company_data.filter_data) {
        if(this.newsData1.company_data.filter_data.hasOwnProperty(key) && key != "analyst_recommendations" && key != "opportunity_id" && key != 'filters' && this.categorySelected.indexOf(key) != -1){
          for (let subKey in this.newsData1.company_data.filter_data[key]) {
              this.KeyArr.push(subKey);
              this.ValueArr.push(this.newsData1.company_data.filter_data[key][subKey]);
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
    if(this.newsData1.selected_filter){
      this.categoryArr = this.newsData1.filters;
      this.categorySelected.push(this.newsData1.selected_filter)

    }
    // console.log(JSON.stringify(this.ValueArr) + "dtata aray coooommmmmm")
    this.createNewsArr(); 
    this.recommendationData ={};
    this.recommendationData['opportunity_id'] = this.newsData1.company_data.filter_data.opportunity_id;
    this.recommendationData['widget_key'] = "recent_news";
    this.recommendationData['recommendations'] = this.newsData1.company_data.filter_data.analyst_recommendations;

  }

}
