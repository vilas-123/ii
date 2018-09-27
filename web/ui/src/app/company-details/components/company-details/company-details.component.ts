import { Component, OnInit } from '@angular/core';
import { OpportunitiesService } from "../../../shared/services/opportunities-service/opportunities.service";
import { CompanyDetailsService } from "../../services/company-details.service";
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { Subscription } from 'rxjs';
import { Router, ActivatedRoute, Params } from '@angular/router';

@Component({
  selector: 'app-company-details',
  templateUrl: './company-details.component.html',
  styleUrls: ['./company-details.component.css']
})
export class CompanyDetailsComponent implements OnInit {

  constructor(private opService: OpportunitiesService,
  private common : CommonServiceService,
  private companyDetailsService : CompanyDetailsService,
  private route: ActivatedRoute,
  private router: Router) {
    console.log("hello");
  }

  ngOnInit() {
    //get routing parameters
    this.route.params.subscribe((params: Params) => {
      if(params['id']){
        console.log("id",params['id']);
        this.companyDetailsService.sendInit({"query": "", "account_id": params['id']});
      } else {
        this.router.navigate(['/']);
      }
    })
  }

}
