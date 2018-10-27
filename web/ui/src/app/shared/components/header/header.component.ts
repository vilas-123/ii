import { Component, OnInit,SimpleChanges } from '@angular/core';
import { Router, ActivatedRoute ,NavigationEnd ,UrlTree , UrlSegmentGroup,UrlSegment,PRIMARY_OUTLET} from '@angular/router';
import { HeaderService } from '../../services/header-service/header.service'
import { CommonServiceService } from '../../services/common/common-service.service';
import { Subscription } from 'rxjs';
import { OpportunitiesService } from "../../services/opportunities-service/opportunities.service";
import { Params } from '@angular/router';
import { map,} from 'rxjs/operators';
import { Observable } from 'rxjs';
import { OnDestroy } from '@angular/core';
import { IPopup } from 'ng2-semantic-ui';

declare function require(path: string);
@Component({
  selector: 'app-header',
  templateUrl: './header.component.html',
})
export class HeaderComponent implements OnInit, OnDestroy {

  logo_path:string;
  userName:string;
  location:string;
  type:any;
  showmsg:any = false;
  showcheckbox = false;
  opSubscription : Subscription;
  opListSubscription : Subscription;
  Subscription : Subscription;
  mailerpopup:boolean = false;
  userType: string = "";
  emailerData: any = [];
  allEmailerData: any = {};
  btnClases: any = [];
  mainBtnClases: any = [];
  mainLoader: boolean = true;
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

    ngOnDestroy(): void {
      if(this.opSubscription){
        this.opSubscription.unsubscribe();
        this.opListSubscription.unsubscribe();
      }
    }
  ngOnInit() {
    this.btnClases = ['ui', 'button', 'headCustomBtn', 'addbtn', 'pointer'];
    this.mainBtnClases = ['ui', 'button', 'headCustomBtn'];
    this.mainLoader = true;
    let userData: any = this.common.getLocalData(0);
    this.emailerData = [];
    if(!this.common.isEmpty(userData)) {
        if(userData.usertype){
          this.userType = userData.usertype;
          // call for email data
          this.emailerData = [];
          if (this.userType = "analyst") {



              this.opListSubscription = this.opService.getEmailerList().subscribe((msg: any)  => {
                    this.mainLoader = false;
                    console.log("===============", msg);
                    this.mainBtnClases = ['ui', 'button', 'headCustomBtn'];
                    this.emailerData = msg;
              });

              // this.emailerData = [
              //   {
              //     "userName":"user",
              //     "time": 1540447178000,
              //     "status": "read"
              //   },
              //   {
              //     "userName":"user",
              //     "time": 1540447178000,
              //     "status": "read"
              //   },
              //   {
              //     "userName":"user",
              //     "time": 1540447178000,
              //     "status": "read"
              //   },
              //   {
              //     "userName":"user",
              //     "time": 1540447178000,
              //     "status": "read"
              //   }
              // ]
          }
        }
    }

    this.logo_path = require('../../../../assets/images/asmi-logo.png');
    this.userName = "A";
    this.router.events.subscribe(events => {
      if (events instanceof NavigationEnd) {
          let url = events.url;
          // this.location like : ('/team;id=33')
          if (url.indexOf("company-details") !== -1) {
              this.location = "company-details";
          }
          else if (url.indexOf("show-opportunities") !== -1) {
            this.location = "show-opportunities";
          } else {
              this.location = "";
          }
        }
      });
  }

  addMailer(popup:IPopup) {

        console.log("hsadgf sdfgjsdfh asdhfgsdf asdhgfjhsdfg");
        this.allEmailerData['analyst_statement'] = [];
        this.allEmailerData['asmi_statement'] = [];
        this.btnClases.push("loading");
        this.opService.requestEmailerData(this.common.opportunityId);
      this.opSubscription = this.opService.getEmailerData().subscribe((msg: any)  => {

          if (!this.common.isEmpty(msg)) {
              this.allEmailerData = msg;

              this.allEmailerData['widgets'] = this.common.opportunityPageDataStatus;
              this.btnClases = ['ui', 'button', 'headCustomBtn', 'addbtn', 'pointer'];
              popup.close();
              this.mailerpopup = !this.mailerpopup
          }
      });

    // this.allEmailerData['analyst_statement'] = [
    //   {"statement": "sapletest sample sample", "username": "testuser", "time": 1540447178000},
    //   {"statement": "sapletest sample sample", "username": "testuser", "time": 1540447178000},
    //   {"statement": "sapletest sample sample", "username": "testuser", "time": 1540447178000},
    //   {"statement": "sapletest sample sample", "username": "testuser", "time": 1540447178000},
    //   {"statement": "sapletest sample sample", "username": "testuser", "time": 1540447178000},
    //   {"statement": "sapletest sample sample", "username": "testuser", "time": 1540447178000},
    //   {"statement": "sapletest sample sample", "username": "testuser", "time": 1540447178000},
    //   {"statement": "sapletest sample sample", "username": "testuser", "time": 1540447178000},
    //
    // ];
    // this.allEmailerData['asmi_statement'] = [
    //   {"statement": "sapletest sample sample"},
    //   {"statement": "sapletest sample sample"},
    //   {"statement": "sapletest sample sample"},
    //   {"statement": "sapletest sample sample"},
    //   {"statement": "sapletest sample sample"},
    //   {"statement": "sapletest sample sample"},
    //   {"statement": "sapletest sample sample"},
    //   {"statement": "sapletest sample sample"},
    //   {"statement": "sapletest sample sample"},
    //   {"statement": "sapletest sample sample"},
    //   {"statement": "sapletest sample sample"},
    // ];
    // console.log("------------------------",  this.common.opportunityPageDataStatus);


  }
  getList(popup:IPopup) {
    this.mainLoader = true;
    this.opService.requestEmailerList(this.common.opportunityId);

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
    if (this.userType == "analyst") {
      this.router.navigate(['/analyst-page']);
    } else {
      this.router.navigate(['/home']);
    }
  }

  // preview of emailer
  getPreview(id){
    // TODO: need to send call for preview
  }

}
