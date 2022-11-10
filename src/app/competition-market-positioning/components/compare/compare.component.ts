import { Component, Input, OnInit } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { CompetitorNameService } from 'src/app/services/competitor-name.service';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { CompanyDetailsService } from '../../services/company-details.service';

@Component({
  selector: 'app-compare',
  templateUrl: './compare.component.html',
  styleUrls: ['./compare.component.css']
})
export class CompareComponent implements OnInit {
  sharedData: string;
  @Input() CompetitorName:string;
  topFilterValueChange:string;
  showLoader: boolean = true;
  Details: any[] = [];
  Headers: any[] = [];
  TabularData: any[] = [];
  usecaseLink: any[] = [];
  selectedWidgetTabIndex: number = 0;
  selectedUseCaseTabIndex: number = 0;
  noData: boolean = false;
  groupList:{};
  name: string = '';

constructor(
  private  router: Router, 
  private companyDetailsService: CompanyDetailsService,
  private competitorNameService:CompetitorNameService,
  public common: CommonServiceService, 
  private route: ActivatedRoute,  
) {
  debugger
  this.name = this.route.snapshot.params['name'];
}
   
  
  ngOnInit(): void {
    // this.competitorNameService.sharedData$.subscribe(sharedData => this.sharedData = sharedData);
    this.getTabDetails();
    this.groupList = sessionStorage.getItem('groupList');
    console.log(this.groupList + "hjshsj")
  }

  getTabDetails() {
    
    this.companyDetailsService.getTabDetails("Industry Messaging", this.CompetitorName).subscribe((data:any) => {
      this.showLoader = false;
      if(data.message == 'success') {
        this.noData = false;
        this.Details = data.data.data;
        this.Headers = this.Details.map(val => val.Industry);
        let columnA = [
          'Tagline',
          'Messaging Theme',
          'Messaging Tone 1',
          'Messaging Tone 2',
          'Regional & Other Highlights',
          'Products/Solutions',
          'Value Proposition',
          'Content Strategy'];
        for (let i = 0; i < this.Details.length; i++) {
          let dataH = [];
          for(let key of Object.keys(this.Details[i])) {
            if(columnA.indexOf(key) != -1 && this.Details[i][key] != 'nan') {
              dataH.push({ name: key, value: this.Details[i][key] });
            } else if (key.indexOf('Use Case 1') != -1 && this.Details[i][key] != 'nan') {
              this.usecaseLink = Object.keys(this.Details[i]).filter((val) => val.indexOf('Link ') != -1 && this.Details[i][val] != 'nan');
              dataH.push({ name: 'Use Cases', value: Object.keys(this.Details[i]).filter((val) => val.indexOf('Use Case') != -1 && this.Details[i][val] != 'nan')});
            }
          }
          this.TabularData.push({ data: dataH });
        }
      } else {
        this.noData = true;
        console.error('Unable to fetch data!');
      }
    });
  }    
}
