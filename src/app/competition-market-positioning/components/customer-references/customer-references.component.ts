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
  lobaname:string;
  indname:string;
  Geographyname:string;
  showLoader: boolean = true;
  Headers: any[] = [];
  IndustryData: any[] = [];
  industries: any = {};
  Geography: any = {};
  TabularData: any[] = [];
  TabularDatafinal: any[] = [];
  usecaseLink: any[] = [];
  selectedWidgetTabIndex: number = 0;
  selectedWidgetTabIndusty:number = 0;
  selectedWidgetTabGeography:number = 0;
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

  GeographyHeaderlob: any[] = [];
  changedatalob(lob_name){
    console.log('lob_name ==',lob_name);
    console.log('industries ==',this.industries[lob_name]);
    console.log('industries ==',this.industries[lob_name][0]);
    console.log('this.TabularData ==',this.TabularData);

    this.lobaname = lob_name;
    this.GeographyHeaders =  [];
    this.GeographyHeaderlob =  [];
    this.TabularDatafinal =  [];
    //this.Geographyname = this.TabularData[0].Geography;
    var keepGoing1 = true;
    this.TabularData.forEach((data,k) => {
      if( (data.LOB == this.lobaname) && (data.Industry == this.industries[this.lobaname][0])){

        if(keepGoing1){
          this.Geographyname = data.Geography;
          keepGoing1 = false;
        }
        this.GeographyHeaderlob.push(data.Geography);
        if(this.Geographyname == data.Geography){
          this.TabularDatafinal.push(data);
        }
      }           
    })
    this.GeographyHeaders = this.GeographyHeaderlob.filter((n, i) => this.GeographyHeaderlob.indexOf(n) === i);
  }


  changedataindustries(ind_name){
    // console.log('ind_name ==',ind_name);
    // console.log('lob_name ==',this.lobaname);
    // console.log('this.industries ==',this.industries);
    // console.log('this.TabularData ==',this.TabularData);

    this.indname = ind_name;
    this.GeographyHeaders =  [];
    this.GeographyHeaderlob =  [];
    this.TabularDatafinal =  [];

    var keepGoing = true;
    this.TabularData.forEach((data,k) => {     

      if( (data.LOB == this.lobaname) && (data.Industry == this.indname)){
        if(keepGoing){
          this.Geographyname = data.Geography;
          keepGoing = false;
        }
        this.GeographyHeaderlob.push(data.Geography);        
        if(this.Geographyname == data.Geography){
          this.TabularDatafinal.push(data);
        }
      }           
    })
    console.log('this.TabularDatafinal ==',this.TabularDatafinal);
    this.GeographyHeaders = this.GeographyHeaderlob.filter((n, i) => this.GeographyHeaderlob.indexOf(n) === i);
  }


  changedataGeography(Geography_name){
    this.TabularDatafinal =  [];
    this.TabularData.forEach((data,k) => {     

      if( (data.LOB == this.lobaname) && (data.Industry == this.indname)){
        if(Geography_name == data.Geography){
          this.TabularDatafinal.push(data);
        }
      }           
    })
  }

  GeographyHeaders: any[] = [];
  getTabDetails() {
    this.companyDetailsService.getTabDetails("Customer References", this.CompetitorName).subscribe((data:any) => {
      this.showLoader = false;
      if(data.message == 'success') {
        console.log('data ==',data);
        this.noData = false;
        this.TabularData = data.data.data;
        this.Headers = Array.from(new Set(this.TabularData.map(lob => lob.LOB)));
        //this.GeographyHeaders = Array.from(new Set(this.TabularData.map(GeographyHeaders => GeographyHeaders.Geography)));
        console.log('this.Headers ==',this.Headers);
        //console.log('this.GeographyHeaders ==',this.GeographyHeaders);
        this.Headers.forEach((header) => {
          this.industries[header] = Array.from(new Set(this.TabularData.filter(lob => lob.LOB == header).map(row => row.Industry)));
        }) 
        console.log('industries ==',this.industries);
        this.Geographyname = this.TabularData[0].Geography;
        this.TabularData.forEach((data,k) => {
          this.lobaname = Object.keys(this.industries)[0];
          this.indname = Object.values(this.industries)[0][0];
          if( (data.LOB == this.lobaname ) && (data.Industry == this.indname )){
            this.GeographyHeaders.push(data.Geography);
            if(this.Geographyname == data.Geography){
              this.TabularDatafinal.push(data);
            }
          }           
                      
        }) 
      } else {
        this.noData = true;
        console.error('Unable to fetch data!');
      }
    });
  }
}
