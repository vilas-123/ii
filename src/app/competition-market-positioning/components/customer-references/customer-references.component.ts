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
  columnA = [
    'Geography',
    'Business Challenge',
    'Solution',
    'Products',
    'Benefits'];
  showLoader: boolean = true;
  ReferenceDetails: any[] = [];
  ReferenceHeaders: any[] = [];
  IndustryHeaders: any[] = [];
  ReferenceTabularData: any[] = [];
  usecaseLink: any[] = [];
  selectedWidgetTabIndex: number = 0;
  selectedUseCaseTabIndex: number = 0;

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
      if(data.data) {
        console.log(data.data.data);
        this.ReferenceDetails = data.data.data;
        

        this.ReferenceHeaders = this.ReferenceDetails.map(reference => reference.LOB);
       
        this.IndustryHeaders = this.ReferenceDetails.map(reference => reference.Industry);
     
        for (let i = 0; i < this.ReferenceDetails.length; i++) {
          
          this.ReferenceTabularData =data.data.data;
          }
      } else {
        console.error('Unable to fetch data!');
      }
    });
  }    
}
