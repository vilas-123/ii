import { Component, OnInit, Renderer2, ViewChild, ElementRef, OnDestroy, AfterViewInit, AfterContentChecked, HostListener } from '@angular/core';
import { Chart } from 'chart.js';
import { CompetitorDashboardService } from '../../services/competitor-dashboard.service';
import { CompetitorNameService} from '../../../services/competitor-name.service'
import { Subscription } from 'rxjs';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { reduce } from 'rxjs/operators';
import { Options, LabelType } from 'ng5-slider';
import { ChartsModule } from 'ng2-charts';
import * as d3 from 'd3';
import * as d3Cloud from "d3-cloud";
import 'chartjs-plugin-labels';
import * as moment from 'moment';
import 'chartjs-plugin-piechart-outlabels';
import 'chartjs-plugin-doughnutlabel';
import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';
import { ActivatedRoute, Router } from '@angular/router';
import { COMPONENT_FACTORY_RESOLVER } from '@angular/core/src/render3/ng_module_ref';
import { environment } from 'src/environments/environment';
import { HttpClient } from '@angular/common/http';

@Component({
  selector: 'app-executive-profiles',
  templateUrl: './com-executive-profiles.component.html',
  styleUrls: ['./com-executive-profiles.component.css']
})

export class ComExecutiveProfilesComponent implements OnInit, OnDestroy {
  
  employeelist = [];
  searchText;
  //employeelist_data = [];
  constructor(private http: HttpClient,private competitorNameService:CompetitorNameService,private competitorDashboardService: CompetitorDashboardService, private route: ActivatedRoute,  private  router: Router,public common : CommonServiceService, public renderer: Renderer2, public breakpointObserver: BreakpointObserver) { 
  let payload = {
    "parameter": [],
    "sheet_name": "Master Sheet",
    "api_id":107,
    "bid": 2,
    "account_id": 1
  }  

  this.http.post<any>(environment.cmp_url +'/api/excel-data?token=uCwtC1ORq-96XZNwIIKo3QzoobMCN39pjlvtMvsWTosQ01QIChEbyBOb3QgVG91Y2gpLTEwNy1leGNlbHVybA&bid=2', payload).subscribe((data:any) => {
    
    if(data.data) {  
      this.employeelist = data.data.data;
      this.employeelist = this.employeelist.sort((low, high) => new Date(high.Creation_Date).getTime()  - new Date(low.Creation_Date).getTime());
      //this.employeelist_data = data.data.data;
      //console.log('employeelist ==',this.employeelist);
    } else {
      console.error('Unable to fetch data!');
    }   
  });
  
}
  
  ngOnInit() { 
  }

  ngOnDestroy() {
    
  }
//new Date(b.date).getTime()
  sort(value: any) { 
    //console.log('value  ==', value)
    //console.log('test 1 ==',this.employeelist )
    switch (value) {
      case"asc":
        {
          //console.log('desc  ==')
          this.employeelist = this.employeelist.sort((low, high) =>new Date(low.Creation_Date).getTime()  - new Date(high.Creation_Date).getTime() );
          break;
        }
        case"desc":
        {
          //console.log('asc  ==')
          this.employeelist = this.employeelist.sort((low, high) => new Date(high.Creation_Date).getTime()  - new Date(low.Creation_Date).getTime());
          break;
        } 
      } 

      //console.log('test 2 ==',this.employeelist )
      //return this.employeelist;

  }

}
