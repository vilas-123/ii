import { Component, OnInit,Input } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { Subscription } from 'rxjs';
import { V3PropensityService } from '../../services/v3-propensity.service';

@Component({
  selector: 'app-business-perspective',
  templateUrl: './business-perspective.component.html',
  styleUrls: ['./business-perspective.component.css']
})
export class BusinessPerspectiveComponent implements OnInit {
  opSubscription: Subscription;
  subSectionName: any;
  datatosend: any;
  businessPerspectiveOverviewData: any;
  subSectionList:any = ['Business Overview','Business Strategy','Business Impacts', 'SWOT', 'Industry Trends' ];
  constructor( private common: CommonServiceService, private route: ActivatedRoute,  private router: Router,
    private v3propensityService : V3PropensityService ) { }


  ngOnInit() {
    this.subSectionName = "";  
    this.datatosend = {
      "section_name" : "business_perspective",
      "sub_section_name" : this.subSectionName,
      "widget_name" : "",
      "asmi_v3_call_type" : "fresh",
      "widget_filter" : [],
      "account_id" : "0012000000BSom3AAD",
    }

    // console.log("Account Id =========> ",this.common.accountId);
    // console.log("OnInIt query requery data ========> ",this.datatosend);

    //To send Requsett
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
    //Response of customer intent
    this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
            this.businessPerspectiveOverviewData = msg;
            // console.log('<==============In business perspective Business Overview Data===========>  ',msg);
            // if (!this.common.isEmpty(this.businessPerspectiveOverviewData)) {
            //   this.subSectionWidgetData = this.businessPerspectiveOverviewData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
            //   console.log('opSubscription Business Overview Data ===================>', this.subSectionWidgetData); 
            // }
      });

  }

}
