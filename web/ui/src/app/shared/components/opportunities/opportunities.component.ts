import { Component, OnInit } from '@angular/core';
import { OnDestroy } from '@angular/core';
import { Subscription } from 'rxjs';
import { OpportunitiesService } from "../../services/opportunities-service/opportunities.service";
import { CommonServiceService } from '../../services/common/common-service.service';
import { Input } from '@angular/core';
import { Router } from '@angular/router';

@Component({
  selector: 'app-opportunities',
  templateUrl: './opportunities.component.html',
  styleUrls: ['./opportunities.component.css']
})
export class OpportunitiesComponent implements OnInit, OnDestroy {

  @Input() opportunitie :any;
  ngOnDestroy(): void {
    if(this.opSubscription){
      this.opSubscription.unsubscribe();
    }

  }

opSubscription : Subscription;

  constructor(
    private opService: OpportunitiesService,
    private common : CommonServiceService,
    private router : Router
  ) { }

  ngOnInit() {
    // this.opService.sendInit({});
    // // this.common.showloader = fa;
    // this.opSubscription = this.opService.getInit().subscribe(
    //     (msg: any)  => {
    //           this.common.showloader = false;
    //           console.log("sdasdasdasdasd", msg);
    //           this.opportunitie = msg['opportunities'];
    //      }
    //   );
  }

}
