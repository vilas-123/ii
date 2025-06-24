import { Component, Input, OnInit } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { animate, state, style, transition, trigger, group } from '@angular/animations';
import { CompanyDetailsService } from '../../services/company-details.service';
@Component({
  selector: 'app-analyst-recognition',
  templateUrl: './analyst-recognition.component.html',
  styleUrls: ['./analyst-recognition.component.css'],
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
export class AnalystRecognitionComponent implements OnInit{
  @Input() CompetitorName:string;
  topFilterValueChange:string;
  showLoader: boolean = true;
  etails: any[] = [];
  Headers: any[] = [];
  analysts: any = {};
  TabularData: any[] = [];
  usecaseLink: any[] = [];
  aIsanalyst=false;
  selectedWidgetTabIndex: number = 0;
  analyst: string = '';
  noData: boolean = false;
  datas: any;
  aass: any = '';
  analyst2: string;

  constructor(
    public common: CommonServiceService,
    private companyDetailsService: CompanyDetailsService,
  ) { 
  }
  
  ngOnInit(): void {
    this.getTabDetails();
  }
onclicFun(data){
  if(data != ''){
    this.aass = data;
  }else{
    this.aass = '';
  }    
  this.analyst =data;
  this.datas=data
  this.aIsanalyst =true;
}
  getTabDetails() {
    this.companyDetailsService.getTabDetails("Analyst Recognition", this.CompetitorName).subscribe((data:any) => {
      this.showLoader = false;
      if(data.message == 'success') {
        this.noData = false;
        this.TabularData = data.data.data;
        this.Headers = Array.from(new Set(this.TabularData.map(lob => lob.LOB)));
        this.Headers.forEach((header) => {
          this.analysts[header] = Array.from(new Set(this.TabularData.filter(lob => lob.LOB == header).map(row => row.Analyst)));
        }) 
      } else {
        this.noData = true;
        // console.error('Unable to fetch data!');
      }
    });
  }
}
