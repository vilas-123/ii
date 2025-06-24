import { Component, Input, OnInit } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { animate, state, style, transition, trigger, group } from '@angular/animations';
import { CompanyDetailsService } from '../../services/company-details.service';
@Component({
  selector: 'app-industry-messaging',
  templateUrl: './industry-messaging.component.html',
  styleUrls: ['./industry-messaging.component.css'],
  animations: [
    trigger('openClose', [
        state('open', style({
            height: '*',
            opacity: 1,
        })),
        state('closed', style({
            height: '0',
            opacity: 0,
        })),
        transition('open => closed', [
          group([
            animate('600ms ease-in-out', style({
                'height': '0'
            })),
            animate('400ms ease-in-out', style({
                'opacity': '0'
            }))
          ])
        ]),
        transition('closed => open', [
          group([
            animate('600ms ease-in-out', style({
                'height': '*'
            })),
            animate('800ms ease-in-out', style({
                'opacity': '1'
            }))
          ])
        ]),
    ]),
  ]
})
export class IndustryMessagingComponent implements OnInit {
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

  constructor(
    public common: CommonServiceService,
    private companyDetailsService: CompanyDetailsService,
  ) {
  }
  
  ngOnInit(): void {
    this.getTabDetails();
  }

  getTabDetails() {
    // debugger
    this.companyDetailsService.getTabDetails("Industry Messaging", this.CompetitorName).subscribe((data:any) => {
      this.showLoader = false;
      if(data.message == 'success') {
        this.noData = false;
        this.Details = data.data.data;
        console.log("hhhhj" + JSON.stringify(this.Details))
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
              if (key.indexOf('Use Case 1') != -1 && this.Details[i][key] != 'nan') {
                this.usecaseLink = Object.keys(this.Details[i]).filter((val) => val.indexOf('Link ') != -1 && this.Details[i][val] != 'nan');
                dataH.push({ 
                  cases: Object.keys(this.Details[i]).filter((val) => val.indexOf('Use Case') != -1 && this.Details[i][val] != 'nan'),
                  links: Object.keys(this.Details[i]).filter((val) => val.indexOf('Link ') != -1 && this.Details[i][val] != 'nan')
                });
              }
            }
            this.TabularData.push({ data: dataH });
          }
        console.log(this.usecaseLink + "ddddd");
      } else {
        this.noData = true;
        console.error('Unable to fetch data!');
      }
    });
  }    
}
