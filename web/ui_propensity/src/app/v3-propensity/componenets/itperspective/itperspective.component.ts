import { Component, OnInit } from '@angular/core';
import { V3PropensityService } from '../../services/v3-propensity.service';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';

@Component({
  selector: 'app-itperspective',
  templateUrl: './itperspective.component.html',
  styleUrls: ['./itperspective.component.css']
})
export class ITPerspectiveComponent implements OnInit {

  ictData: any = {};
  ictVendorData = {};
  tabData: any = {}
  datatosend: any ={}
  constructor(
    private v3propensityService : V3PropensityService,
    private common: CommonServiceService) { }

  ngOnInit() {

    this.datatosend = {
      "section_name" : "it_perspective",
      "sub_section_name" : '',
      "widget_name" : "",
      "asmi_v3_call_type" : "fresh",
      "widget_filter" : [],
      "account_id" : this.common.accountId,
    }
    //To send Requsett
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
    //Response of customer intent
    this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
      (msg: any)  => {
        this.ictData = msg;
        this.ictVendorData = this.ictData['section_data']['sub_section_data'];
        console.log("ict data ",this.ictVendorData);
    });
    }
  }