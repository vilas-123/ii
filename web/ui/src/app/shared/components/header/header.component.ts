import { Component, OnInit,SimpleChanges } from '@angular/core';
import { Router, ActivatedRoute ,NavigationEnd ,UrlTree , UrlSegmentGroup,UrlSegment,PRIMARY_OUTLET} from '@angular/router';
import { HeaderService } from '../../services/header-service/header.service'
import { CommonServiceService } from '../../services/common/common-service.service';
import { Subscription } from 'rxjs';
import { OpportunitiesService } from "../../services/opportunities-service/opportunities.service";
import { Params } from '@angular/router';
import { map,} from 'rxjs/operators';
import { Observable } from 'rxjs';

declare function require(path: string);
@Component({
  selector: 'app-header',
  templateUrl: './header.component.html',
})
export class HeaderComponent implements OnInit {

  logo_path:string;
  userName:string;
  location:string;
  type:any;
  showmsg:any = false;
  showcheckbox = false;
  opSubscription : Subscription;
  mailerpopup:boolean = false;
  
  constructor( 
    private  router: Router,
    private _routerAct: ActivatedRoute,
    private headerService : HeaderService,
    private common : CommonServiceService,
    private opService : OpportunitiesService,
    private route: ActivatedRoute
    )
    {
      this.common.currentType.subscribe(type => this.type = type)
      this.common.currentmsgType.subscribe(res => {this.showmsg = res;})
    }

  ngOnInit() {
    this.logo_path = require('../../../../assets/images/asmi-logo.png');
    this.userName = "A";
    this.router.events.subscribe(events => {
      if (events instanceof NavigationEnd) {
        let url = events.url;
        // this.location like : ('/team;id=33')
        if (url.indexOf("company-details") !== -1) {
            this.location = "company-details";
        } else {
            this.location = "";
        }
        // this.location = s[0].path;
        }
      });
  }

  addMailer() {
    this.mailerpopup = !this.mailerpopup
  }
  hideMailerPopup(vall) {
    this.mailerpopup = vall;
  }
  generateReport() {
    this.showcheckbox = !this.showcheckbox;
    this.common.checkBoxType(this.showcheckbox);
  }

  sendQuery(event, query){
      this.common.changeMsgType(false)
    if(event.keyCode == 13 && !this.common.isEmpty(query)){
      this.common.changeType(true)
      let data = {"query": query.value};
      this.headerService.sendQuery(data);
       this.router.navigate(['/home']);
    }
  }

  //go to home
  goToHome(){
    this.router.navigate(['/home']);
  }

}
