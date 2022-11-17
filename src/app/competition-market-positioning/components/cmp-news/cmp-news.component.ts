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

  // getTabDetails() {
  //   this.companyDetailsService.getTabDetails("Customer References", this.CompetitorName).subscribe((data:any) => {
  //     this.showLoader = false;
  //     if(data.message == 'success') {
  //       this.noData = false;
  //       this.TabularData = data.data.data;
  //       this.Headers = Array.from(new Set(this.TabularData.map(lob => lob.filters)));
  //       this.Headers.forEach((header) => {
  //         this.industries[header] = Array.from(new Set(this.TabularData.filter(lob => lob.LOB == header).map(row => row.Industry)));
  //       }) 
  //       // this.IndustryData = Array.from(new Set(this.TabularData.map(reference => reference.Industry)));
  //       // this.IndustryData.forEach((header) => {
  //       // //   this.industries[header] = Array.from(new Set(this.TabularData.filter(reference => reference.Industry == header).map(row => row.Geography)));
  //       // // }) 
  //     } else {
  //       this.noData = true;
  //       console.error('Unable to fetch data!');
  //     }
  //   });
  // }
  getData(){  
    var newsfData = {
      "company_name": this.CompetitorName,  
      "timestamp": new Date().getTime(),  
      'flag':true,
    };
    this.competitorDashboardService.sendNewsRequest(newsfData);
    // if(this.getDataSubscription){
    //   this.getDataSubscription.unsubscribe();
    // }
    // this.emptyData();
    this.getDataSubscription = this.competitorDashboardService.getNewsData().subscribe(
      
      (msg: any)  => {
        console.log("jkdsssssssssssss", msg);
        // this.showLoader = false; 
        // if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.competition_view_data)){

        //   // this.dashboardData = msg.competition_view_data;  
        // }
        this.showLoader = false;
      if(msg.source_name == 'recent_development') {
        this.noData = false;
        this.TabularData = msg.recent_development_data.filters; 
        this.TabularData1 = msg.recent_development_data.company_data.filter_data['Business Strategy']['Business Continuity Strategy'][0];
        this.TabularData2 = msg.recent_development_data.company_data.filter_data['Business Strategy']['Business Continuity Strategy'][1];
        this.TabularData3 = msg.recent_development_data.company_data.filter_data['IT Initiatives']['Cloud First strategy'][0];
        // this.TabularData4 = msg.recent_development_data.company_data.filter_data['IT Initiatives']['Cloud First strategy'][1];

console.log(this.TabularData2, "meradataaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa")
        // this.Headers = Array.from(new Set(this.TabularData.map(lob => lob.filters)));
        //       this.Headers.forEach((header) => {
        //         this.industries[header] = Array.from(new Set(this.TabularData.filter(lob => lob.filters == header).map(row => row.company_data.filter_data)));
        //       }) 
        
        this.IndustryData = Array.from(new Set(this.TabularData2.map(reference => reference.filter_data)));
        this.IndustryData.forEach((header) => {
          this.industries[header] = Array.from(new Set(this.TabularData2.filter(reference => reference.filter_data == header).map(row => row['Business Strategy'])));
        }) 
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
