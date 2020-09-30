import { Component, OnInit, OnDestroy } from '@angular/core';
import { IPopup, SuiPopupConfig } from 'ng2-semantic-ui';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { Subscription } from 'rxjs';
import { V3PropensityService } from '../../services/v3-propensity.service';

@Component({
  selector: 'app-contacts',
  templateUrl: './contacts.component.html',
  styleUrls: ['./contacts.component.css']
})
export class ContactsComponent implements OnInit, OnDestroy {
  contactsSubscription: Subscription;
  subSectionName: any;
  widgetName: any = "";
  accountId:string;
  filterData:any;
  datatosend:any;
  contactListData:any = [];

  showLoader: boolean = true;
  dataNotFound: boolean = false;
  isImgLoading:boolean;

  constructor(public common: CommonServiceService, private route: ActivatedRoute,  private router: Router, private v3propensityService : V3PropensityService) { }

  ngOnInit() {
    if (!this.common.accountId){
      let accountId = this.route.snapshot.params['accountId'];
      this.accountId = accountId;
      this.v3propensityService.updateAccId.next(accountId);
    }else{
      this.accountId = this.common.accountId
    }

    this.subSectionName = "";      
    this.datatosend = {
      "section_name" : "Contacts",
      "sub_section_name" : this.subSectionName,
      "widget_name" : "",
      "asmi_v3_call_type" : "section_fresh_job",
      "widget_filter" : [],
      "account_id" : this.accountId,
    }
    
      //To send Request
      this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
      //Response of account contacts
      this.contactsSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
        (msg: any)  => {
          var contactResData = msg;
          console.log("Contacts data................. ",msg);
          if(!this.common.isEmpty(contactResData)){
            if(contactResData.section_name == "Contacts"){
              console.log("section_name................. ",contactResData.section_name);
              if(!this.common.isEmpty(contactResData.section_data)){
                console.log("section_data................. ",contactResData.section_data);
                if(contactResData.section_data.sub_section_name == "Contacts" && this.isInArray("Contacts",contactResData.section_data.sub_sections_present) && !this.common.isEmpty(contactResData.section_data.sub_section_data)){
                  console.log("sub - section_data................. ",contactResData.section_data.sub_section_data);
                  if(this.isInArray("Contacts",contactResData.section_data.sub_section_data.widgets_present) && !this.common.isEmpty(contactResData.section_data.sub_section_data.widgets_data)){
                    console.log("widgets_data - ................. ",contactResData.section_data.sub_section_data.widgets_data);
                    if(contactResData.section_data.sub_section_data.widgets_data[0].widget_data_status == true && !this.common.isEmpty(contactResData.section_data.sub_section_data.widgets_data[0].widget_data)){
                      console.log('sub widget_data', contactResData.section_data.sub_section_data.widgets_data[0].widget_data);
                      this.contactListData = contactResData.section_data.sub_section_data.widgets_data[0].widget_data;
                    }
                  }
                }
              }
            }
            if(contactResData.hasOwnProperty('account_name') && contactResData.hasOwnProperty('account_logo')){
              var v3companyLogo = contactResData.account_logo+'#@@@#'+contactResData.account_name;
              this.v3propensityService.v3SendData(v3companyLogo);
            }
            this.showLoader = false;            
          }
        },(error: any) => {
          console.log('API ERROR : ',error); 
          this.showLoader = false;         
        }
      );
  }

  loadContactsDetails(popup:IPopup,contactDetails){
    console.log('contactDetails===>',contactDetails);
  }

  ngOnDestroy(): void {
    if(this.contactsSubscription){
      this.contactsSubscription.unsubscribe();
    }
  }

  isInArray(value, array) {
    return array.indexOf(value) > -1;
  }

  hideLoader(){
    this.isImgLoading = false;
  }

}
