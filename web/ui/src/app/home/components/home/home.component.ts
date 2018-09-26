import { Component, OnInit } from '@angular/core';
import { OpportunitiesService } from "../../../shared/services/opportunities-service/opportunities.service";
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { Subscription } from 'rxjs';

@Component({
  selector: 'app-home',
  templateUrl: './home.component.html',
  styleUrls: ['./home.component.css']
})
export class HomeComponent implements OnInit {

  title = 'ASMI';
  winHT:number;
  winWT:number;
  headerHt:number;
  resultHT:number;
  headSpace:number;
  allData:any = {"opportunities":{"opportunities_in_pipelines": {}, "total": {}}, "companies":[{ "company_info":{}, "account_id":"", "opportunities_in_pipelines":0, "logo_path":"","account_name":""}]}
  ngOnDestroy(): void {
    this.opSubscription.unsubscribe();
  }
opportunitie :any = {"opportunities_in_pipelines": {}, "total": {}};
opSubscription : Subscription;

  constructor(
    private opService: OpportunitiesService,
    private common : CommonServiceService
  ) { }

  ngOnInit() {
    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    this.resultHT = this.winHT - this.headerHt;
    if(this.winWT <= 768){
      this.headSpace = this.headerHt+30;
    }else{
      this.headSpace = this.headerHt;
    }

    this.opService.sendInit({});
    // this.common.showloader = fa;
    this.opSubscription = this.opService.getInit().subscribe(
        (msg: any)  => {
              this.common.showloader = false;
              console.log("asasASAsAASASAAS", msg);
             this.allData = msg;
         }
      );
  }

}
