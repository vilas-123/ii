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
    //  this.getDataSubscription = this.competitorDashboardService.getNewsData().subscribe((msg:any)  => {

    //   if(!this.common.isEmpty(msg)
    //     && !this.common.isEmpty(msg.recent_development_data)
    //     && !this.common.isEmpty(msg.recent_development_data.company_data)
    //     && !this.common.isEmpty(msg.recent_development_data.company_data.widget_data)) {
    //       this.allNewsData = msg.recent_development_data.company_data.data;
    //       console.log("daaaaaatttaaatt" + JSON.stringify(this.allNewsData));
    //       this.newslist =  msg.recent_development_data.company_data.widget_data;
    //       this.showNewsBlock = true;
    //     } else {
    //       // this.newHasData = true;
    //       this.showNewsBlock = true;
    //     }

    // })
    //to get get RecentDevelopment Data
    if(this.getDataSubscription){
      this.getDataSubscription.unsubscribe();
    }
    // this.emptyData();
    this.getDataSubscription = this.competitorDashboardService.getNewsData().subscribe(
      
      (msg: any)  => {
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

}
