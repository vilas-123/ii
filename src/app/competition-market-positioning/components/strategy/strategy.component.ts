import { Component, Input, OnInit } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { animate, state, style, transition, trigger, group } from '@angular/animations';
import { CompanyDetailsService } from '../../services/company-details.service';
@Component({
  selector: 'app-strategy',
  templateUrl: './strategy.component.html',
  styleUrls: ['./strategy.component.css'],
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
export class StrategyComponent implements OnInit {
  @Input() CompetitorName:string;
  topFilterValueChange:string;
  showLoader: boolean = true;
  Details: any[] = [];
  analysts: any = {};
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
    this.companyDetailsService.getTabDetails("Competitor Strategy", this.CompetitorName).subscribe((data:any) => {
      this.showLoader = false;
      if(data.message == 'success') {
        this.noData = false;
        this.Details = data.data.data;
        this.Headers = Array.from(new Set(this.Details.map(lob => lob.LOB)));
        this.Headers.forEach((header) => {
          this.analysts[header] = Array.from(new Set(this.Details.filter(lob => lob.LOB == header).map(row => row.LOB)));
        }) 
        let columnA = [
          'Date',
          'Event Type',
          'Technology',
          'News Headline',
          'Description',
          'Source'];
        for (let i = 0; i < this.Details.length; i++) {
          let dataH = [];
          for(let key of Object.keys(this.Details[i])) {
            if(columnA.indexOf(key) != -1 && this.Details[i][key] != 'nan') {
              dataH.push({ name: key, value: this.Details[i][key] });
            } //else if (key.indexOf('Source') != -1 && this.Details[i][key] != 'nan') {
            //   // this.usecaseLink = Object.keys(this.Details[i]).filter((val) => val.indexOf('Source') != -1 && this.Details[i][val] != 'nan');
            //    console.log(this.usecaseLink , 'vffyyytytfyt')
            //   dataH.push({ name: 'Source', value: Object.keys(this.Details)});
            // }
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
