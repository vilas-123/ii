import { Component, Input, OnInit } from '@angular/core'; 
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

  constructor(

    public common: CommonServiceService,
    private companyDetailsService: CompanyDetailsService,
  ) {
    
  }
  
  ngOnInit(): void {
    this.getTabDetails();
  }

  getTabDetails() {
    this.companyDetailsService.getTabDetails("Customer References", this.CompetitorName).subscribe((data:any) => {
      this.showLoader = false;
      if(data.message == 'success') {
        this.noData = false;
        this.TabularData = data.data.data;
        this.Headers = Array.from(new Set(this.TabularData.map(lob => lob.LOB)));
        this.Headers.forEach((header) => {
          this.industries[header] = Array.from(new Set(this.TabularData.filter(lob => lob.LOB == header).map(row => row.Industry)));
        }) 
        // this.IndustryData = Array.from(new Set(this.TabularData.map(reference => reference.Industry)));
        // this.IndustryData.forEach((header) => {
        // //   this.industries[header] = Array.from(new Set(this.TabularData.filter(reference => reference.Industry == header).map(row => row.Geography)));
        // // }) 
      } else {
        this.noData = true;
        console.error('Unable to fetch data!');
      }
    });
  }

}
