import { Component, OnInit } from '@angular/core';
import { Router, ActivatedRoute ,NavigationEnd} from '@angular/router';
import { HeaderService } from '../../services/header-service/header.service'
import { CommonServiceService } from '../../services/common/common-service.service';
import { Subscription } from 'rxjs';
import { OpportunitiesService } from "../../services/opportunities-service/opportunities.service";
import { Params } from '@angular/router';

declare function require(path: string);
@Component({
  selector: 'app-header',
  templateUrl: './header.component.html',
})
export class HeaderComponent implements OnInit {

  logo_path:string;
  userName:string;
  location:string;
  opSubscription : Subscription;
  constructor(
    private  router: Router,
    private _routerAct: ActivatedRoute,
    private headerService : HeaderService,
    private common : CommonServiceService,
    private opService : OpportunitiesService,
    private route: ActivatedRoute
    )
    {

    }

  ngOnInit() {
    // this.logo_path = "../assets/images/asmi-logo.png";
    this.logo_path = require('../../../../assets/images/asmi-logo.png');
    this.userName = "A";
    this.router.events.subscribe(events => {if (events instanceof NavigationEnd) { this.location = events.url; }});
  }

  sendQuery(event, query){
    if(event.keyCode == 13 && !this.common.isEmpty(query)){
      let data = {"query": query.value};
      this.headerService.sendQuery(data);
       this.router.navigate(['/']);
    }
  }

  //go to home
  goToHome(){
    this.router.navigate(['/']);
  }

}
