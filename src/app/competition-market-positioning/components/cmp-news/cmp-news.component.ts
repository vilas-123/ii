import { Component, Input, OnInit } from '@angular/core'; 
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
  @Input() CompetitorName:string;
  topFilterValueChange:string;
  showLoader: boolean = true;
  showNewsBlock:boolean = false;
  Headers: any[] = [];
  IndustryData: any[] = [];
  industries: any = {};
  TabularData: any[] = [];
  usecaseLink: any[] = [];
  selectedWidgetTabIndex: number = 0;
  selectedWidgetTabIndusty:number = 0;
  analyst: string = '';
  industrylist: string = '';
  noData: boolean = false;
  dslll=false;
  selectedNewsF:{};
  getDataSubscription : Subscription;
  TabularData2: any;
  TabularData1: any;
  TabularData3: any;
  TabularData4: any;
  allNewsData: any;
  newslist: any = [];
  constructor(
    private competitorDashboardService: CompetitorDashboardService,
    public common: CommonServiceService,
    private companyDetailsService: CompanyDetailsService,
  ) {
    
  }
  
  ngOnInit(): void {
    this.getData();
    this.selectedNewsF
  }

  
  getData(){  
    debugger
    var newsfData = {
      "company_name": this.CompetitorName,  
      "timestamp": new Date().getTime(),  
      'flag':true,
    };
    this.competitorDashboardService.sendNewsRequest(newsfData);
     
    //to get get RecentDevelopment Data
    // if(this.getDataSubscription){
    //   this.getDataSubscription.unsubscribe();
    // }
    // this.emptyData();
    this.getDataSubscription = this.competitorDashboardService.getNewsData().subscribe(
      
      (msg: any)  => {
        debugger
        console.log("jkdsssssssssssss", msg);  
        this.showLoader = false;
      if(msg.source_name == 'recent_development') {
        this.noData = false;
        this.TabularData = msg.recent_development_data.filters; 
        this.TabularData1 = msg.recent_development_data.company_data.filter_data['Business Strategy']['Business Continuity Strategy'][0];
        this.TabularData2 = msg.recent_development_data.company_data.filter_data['Business Strategy']['Business Continuity Strategy'][1];
        this.TabularData3 = msg.recent_development_data.company_data.filter_data['IT Initiatives']['Cloud First strategy'][0];
        
console.log(this.TabularData2, "meradataaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa")
      
      } else {
        this.noData = true;
        console.error('Unable to fetch data!');
      }
      }
    );
  }
  selecte(ind){
    debugger
    if(ind===1){
      this.dslll=true;
    }else{
      this.dslll=false;
    }
    
  }


  // '''''''''''''''''''''''''''''''''''''''''''''''''
  // @Input() newsData:any;
  // @Output() valueChange = new EventEmitter();
  // @Output() hottipChange = new EventEmitter();
  // KeyArr:any = [];
  // ValueArr:any = [];
  // categoryArr: any = [];
  // categorySelected: any = [];
  // recommendationData = {};
  // tableLoader: boolean = false;

  // constructor(public common: CommonServiceService) { }
  // ngOnInit() {

  //   this.recommendationData ={};
  //   this.recommendationData['recommendations'] = [];
  // }

  // displayChange(item){
  //   this.valueChange = item.statement;
  //   this.hottipChange.emit(item);
  // }

  // createNewsArrOld(data){
  //   for (const key in data) {
  //     if (data.hasOwnProperty(key) && key != "analyst_recommendations" && key != "opportunity_id") {
  //       this.KeyArr.push(key);
  //       this.ValueArr.push(data[key]);
  //     }
  //   }
  // }

  // createNewsArr(){
  //   this.tableLoader = true;
  //   this.KeyArr = [];
  //   this.ValueArr = [];

  //   if(!this.categorySelected.length){
  //     for (let key in this.newsData) {
  //       if(this.newsData.hasOwnProperty(key) && key != "analyst_recommendations" && key != "opportunity_id" && key != 'filters' && key != 'selected_filter'){
  //         for (let subKey in this.newsData[key]) {
  //           console.log(subKey + "rrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrr")
  //             this.KeyArr.push(subKey);
  //             this.ValueArr.push(this.newsData[key][subKey]);
  //         }
  //       } else if(key == 'filters'){
  //         this.createFilters(this.newsData[key]);
  //       }
  //     }
  //     setTimeout(()=>{
  //       this.tableLoader = false;
  //     }, 500)
      
  //   } else {
  //     for (let key in this.newsData) {
  //       if(this.newsData.hasOwnProperty(key) && key != "analyst_recommendations" && key != "opportunity_id" && key != 'filters' && this.categorySelected.indexOf(key) != -1){
  //         for (let subKey in this.newsData[key]) {
  //             this.KeyArr.push(subKey);
  //             this.ValueArr.push(this.newsData[key][subKey]);
  //         }
  //       }
  //     }
  //     setTimeout(()=>{
  //       this.tableLoader = false;
  //     }, 500)
  //   }
  // }

  // createFilters(data){
  //   this.categoryArr = [];
  //   this.categoryArr = data;
  // }

  // ngOnChanges(changes: SimpleChanges){
  //   debugger
  //   if(this.newsData.selected_filter){
  //     this.categoryArr = this.newsData.filters;
  //     this.categorySelected.push(this.newsData.selected_filter)

  //   }
  //   this.createNewsArr();

  //   this.recommendationData ={};
  //   this.recommendationData['opportunity_id'] = this.newsData.opportunity_id;
  //   this.recommendationData['widget_key'] = "recent_news";
  //   this.recommendationData['recommendations'] = this.newsData.analyst_recommendations;

  // }

}
