import { Component, Input, OnInit } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { animate, state, style, transition, trigger, group } from '@angular/animations';
import { CompanyDetailsService } from '../../services/company-details.service';

@Component({
  selector: 'app-market-positioning-highlights',
  templateUrl: './market-positioning-highlights.component.html',
  styleUrls: ['./market-positioning-highlights.component.css'],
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
export class MarketPositioningHighlightsComponent implements OnInit {
  @Input() CompetitorName:string;
  topFilterValueChange:string;
  showLoader: boolean = true;
  charlength:string;
  columnA = [ 
    'Tagline'
    ]
  columnB =[
    'Messaging Theme']
  columnC =[ 
    'Highlights',
    'Ethos',
    'Home Page Highlights'
    ];
  MarketDetails: any[] = [];
  MarketHeaders: any[] = [];
  MsgHeading: any[] = [];
  MarketTabularData: any[] = [];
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
    this.companyDetailsService.getTabDetails("Market Positioning Highlights", this.CompetitorName).subscribe((data:any) => {
      this.showLoader = false;
      if(data.data) {
        //console.log('data.data.data ==' , data.data.data);
        this.MarketDetails = data.data.data;
        for (let i = 0; i < this.MarketDetails.length; i++) {
          this.MarketTabularData = data.data.data
        
        }
        console.log('this.MarketDetails ==' , this.MarketDetails);
        this.MsgHeading = this.MarketTabularData[0]['Messaging Theme'].split(',');
        //console.log('MsgHeading ==' , this.MsgHeading);
        // let columnA = [
        //   'Messaging Theme',
        // ];
        // for (let i = 0; i < this.MarketDetails.length; i++) {
        //   let dataH = [];
        //   for(let key of Object.keys(this.MarketDetails[i])) {
        //     if(columnA.indexOf(key) != -1 && this.MarketDetails[i][key] != 'nan') {
        //       for(let i = 0; i < this.MarketDetails.length; i++){
        //       dataH.push({ name: key, value: this.MarketDetails[i][key] });
        //     }
        //   }
        //   }
        //     this.MarketTabularData.push({ data: dataH });
        // }
      } else {
        console.error('Unable to fetch data!');
      }
    });
  }    
}
