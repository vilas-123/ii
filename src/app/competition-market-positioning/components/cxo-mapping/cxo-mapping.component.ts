import { Component, Input, OnInit } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { animate, state, style, transition, trigger, group } from '@angular/animations';
import { CompanyDetailsService } from '../../services/company-details.service';

@Component({
  selector: 'app-cxo-mapping',
  templateUrl: './cxo-mapping.component.html',
  styleUrls: ['./cxo-mapping.component.css'],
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
export class CXOMappingComponent implements OnInit {
  @Input() CompetitorName:string;
  topFilterValueChange:string;
  showLoader: boolean = true;
  CxoDetails: any[] = [];
  cxoTabularData: any[] = [];
  Linkedinimage: any;
  // Imagelink:any;
  Highlightsimage: any;
  Contentimage: any;
  public showMore:boolean = false; 
  public showLess:boolean = false; 

  constructor(
    public common: CommonServiceService,
    private companyDetailsService: CompanyDetailsService,
  ) {
    this.cxoTabularData = this.cxoTabularData.map(item => ({
      ...item,
      showMore:true,
      showLess:true,
    }));
  }
  
  ngOnInit(): void {
    this.getTabDetails(); 
  }
   
  getTabDetails() {
    this.companyDetailsService.getTabDetails("CXO Mapping", this.CompetitorName).subscribe((data:any) => {
      this.showLoader = false;
      if(data.data) {
        // console.log(data.data.data);
        this.CxoDetails = data.data.data;      
        for (let i = 0; i < this.CxoDetails.length; i++) {
          this.cxoTabularData=data.data.data
          // this.Imagelink =
          this.Linkedinimage= require('../../../../assets/images/Linkedin.png')
          this.Highlightsimage= require('../../../../assets/images/Highlights.png')
          
          this.Contentimage= require('../../../../assets/images/Content.png')
        }
      } else {
        console.error('Unable to fetch data!');
      }
    });
  }    
}
