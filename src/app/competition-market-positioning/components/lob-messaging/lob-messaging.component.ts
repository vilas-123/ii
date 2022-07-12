import { Component, Input, OnInit } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { animate, state, style, transition, trigger, group } from '@angular/animations';
import { CompanyDetailsService } from '../../services/company-details.service';
@Component({
  selector: 'app-lob-messaging',
  templateUrl: './lob-messaging.component.html',
  styleUrls: ['./lob-messaging.component.css'],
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
export class LobMessagingComponent implements OnInit{
  @Input() CompetitorName:string;
  topFilterValueChange:string;
  showLoader: boolean = true;
  LobDetails: any[] = [];
  LobHeaders: any[] = [];
  LobTabularData: any[] = [];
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
    this.companyDetailsService.getTabDetails("LOB Messaging", this.CompetitorName).subscribe((data:any) => {
      this.showLoader = false;
      if(data.data) {
        console.log(data.data.data);
        this.LobDetails = data.data.data;
        this.LobHeaders = this.LobDetails.map(lob => lob.LOB);
        let columnA = [
          'Competitor Category',
          'Tagline',
          'Messaging Theme',
          'Messaging Tone 1',
          'Messaging Tone 2',
          'Regional & Other Highlights',
          'Products/Solutions',
          'Value Proposition',
          'Content Strategy'];
        for (let i = 0; i < this.LobDetails.length; i++) {
          let dataH = [];
          for(let key of Object.keys(this.LobDetails[i])) {
            if(columnA.indexOf(key) != -1 && this.LobDetails[i][key] != 'nan') {
              dataH.push({ name: key, value: this.LobDetails[i][key] });
            } else if (key.indexOf('Use Case 1') != -1 && this.LobDetails[i][key] != 'nan') {
              this.usecaseLink = Object.keys(this.LobDetails[i]).filter((val) => val.indexOf('Link ') != -1 && this.LobDetails[i][val] != 'nan');
              dataH.push({ name: 'Use Cases', value: Object.keys(this.LobDetails[i]).filter((val) => val.indexOf('Use Case') != -1 && this.LobDetails[i][val] != 'nan')});
            }
          }
          this.LobTabularData.push({ data: dataH });
        }
      } else {
        console.error('Unable to fetch data!');
      }
    });
  }    
}
