import { Component, Input, OnInit } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { animate, state, style, transition, trigger, group } from '@angular/animations';
import { CompanyDetailsService } from '../../services/company-details.service';
import { convertActionBinding } from '@angular/compiler/src/compiler_util/expression_converter';
import { convertToParamMap } from '@angular/router';
import { Y } from '@angular/cdk/keycodes';
@Component({
  selector: 'app-customer-references',
  templateUrl: './customer-references.component.html',
  styleUrls: ['./customer-references.component.css'],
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
export class CustomerReferencesComponent implements OnInit {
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
        // console.log(data);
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
