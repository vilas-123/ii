import { Component, OnInit, OnDestroy, Input, SimpleChange, ChangeDetectorRef, AfterViewChecked } from '@angular/core';
import { IPopup, SuiPopupConfig } from 'ng2-semantic-ui';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { Subscription } from 'rxjs';
import { V3PropensityService } from '../../services/v3-propensity.service';
import { environment } from 'src/environments/environment';

@Component({
  selector: 'app-contacts',
  templateUrl: './contacts.component.html',
  styleUrls: ['./contacts.component.css']
})
export class ContactsComponent implements OnInit, OnDestroy, AfterViewChecked {
  @Input() contactsData;
  @Input() sectionName;
  @Input() parentSubSectionName;
  contactsSubscription: Subscription;
  downloadContactReportSubscription:Subscription;
  subSectionName: any; 
  widgetName: any = "";
  accountname: any = "";
  accountId:string;
  filterData:any;
  datatosend:any;
  contactListData:any = [];
  currentContactList:any = {};
  showLoader: boolean = true;
  dataNotFound: boolean = false;
  contactPopupStatus: boolean = false;
  isImgLoading:boolean;
  localData: any; //declare variable Prerana 30-10-2020

  constructor(public common: CommonServiceService, private route: ActivatedRoute,  private router: Router, private v3propensityService : V3PropensityService,private cdRef: ChangeDetectorRef) { }
  ngOnInit(){
    this.localData = this.common.getLocalData(0); // get localstorage data Prerana 30-10-2020    
  }

  callbackendforexceldownload(){
    this.datatosend = {
      "account_name" : this.contactsData.account_name,
      "account_id" : this.common.accountId,
    } 
    this.showLoader = true;    
    //To send Request
    this.v3propensityService.requestForDownloadContactExcel(this.datatosend);
    if(this.downloadContactReportSubscription){
      this.downloadContactReportSubscription.unsubscribe();
    }
    this.downloadContactReportSubscription = this.v3propensityService.responseForDownloadContactExcelDevtoUI().subscribe(
      (res: any)  => {
        
        console.log('download_report__update_asmi_data_to_ui==>',res);
        if(res.data){

          this.downloadFile(res.data); 
          this.showLoader = false;
          // if(res.data){
            
          //   res.data.forEach(element => {
          //     console.log('file downliad==============>',element);
          //     if(element.error_log){
          //       // this.error.push(element.error_log);
          //       //this.toastr.error(element.error_log, '');
          //     }else{
          //       //this.downloadFile(element);            
          //     }  
          //   });
          // }else{
          //   console.log('No file to download==============>');
          // }
        }
      },
      (error:any)=>{
        this.showLoader = false;
        console.log('Error==>',error);
    });
  }

  downloadFile(fileVal){
    var urlString = fileVal.path_to_excel;
    //var urlString = 'client_dashboard/usage_report/industry_wall_usage_report_1685515003.xlsx';
    let link = document.createElement("a");
    if (urlString.indexOf('http://') === 0 || urlString.indexOf('https://') === 0){
      link.href = fileVal.path_to_excel;
      //link.href = 'client_dashboard/usage_report/industry_wall_usage_report_1685515003.xlsx';
    }else {
      link.href = environment.ws_url+'/'+fileVal.path_to_excel;
      //link.href = environment.ws_url+'/client_dashboard/usage_report/industry_wall_usage_report_1685515003.xlsx';
    }
    //link.download = fileVal.file_name; //"v3_usage_report.xlsx"
    link.download = this.contactsData.account_name+'.xlsx';
    link.target = '_blank';
    link.click();
  }

  downloadexcel(){
    //debugger
    let headersArray = ['Designation', 'Email', 'Existing Relationship', 'Linkedin', 'lob','location','name','Phone','User Role']
        //console.log('accountname ==', this.contactsData);
        this.accountname = this.contactsData.account_name;
        this.accountname = this.accountname.replace(/[^a-zA-Z ]/g, "");        
        this.accountname = this.accountname+' contacts';
        //console.log('accountname ==', this.accountname);
        let jsonData = [];
        this.contactListData.forEach((item)=>{
          let obj = {};
          obj['Designation'] = item['designation'];
          obj['Email'] = item['email_id']
          obj['Existing Relationship'] = item['existing_relationship']
          obj['Linkedin'] = item['linkedin_link']
          obj['lob'] = item['lob']
          obj['location'] = item['location']
          obj['name'] = item['name']
          obj['Phone'] = item['phone_num']
          obj['User Role'] = item['user_role']

          jsonData.push(obj);
        });
      this.v3propensityService.exportAsExcelFile(jsonData,this.accountname,headersArray);
  }
  ngOnInitTest() {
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
          this.accountname = contactResData.account_name;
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
  ngOnChanges(changes: SimpleChange){
    const currentValue = changes['contactsData']['currentValue'];
    const previousValue = changes['contactsData']['previousValue'];
    if (currentValue !== undefined && previousValue == undefined){
      this.showLoader= false;
      var contactResData = this.contactsData;
      console.log("Contacts data................. ",this.contactsData);
      if(!this.common.isEmpty(contactResData)){
        if(contactResData.section_name == "Account Engagement"){
          console.log("section_name................. ",contactResData.section_name);
          if(!this.common.isEmpty(contactResData.section_data)){
            console.log("section_data................. ",contactResData.section_data);
            if(contactResData.section_data.sub_section_name == "Contacts" && this.isInArray("Contacts",contactResData.section_data.sub_sections_present) && !this.common.isEmpty(contactResData.section_data.sub_section_data)){
              console.log("sub - section_data................. ",contactResData.section_data.sub_section_data);
              if(this.isInArray("Contacts",contactResData.section_data.sub_section_data.widgets_present) && !this.common.isEmpty(contactResData.section_data.sub_section_data.widgets_data)){
                console.log("widgets_data - ................. ",contactResData.section_data.sub_section_data.widgets_data);
                contactResData.section_data.sub_section_data.widgets_data.forEach(element => {
                  console.log('sssssssssssssss',element);
                  if(element.widget_name == 'Contacts'){
                    if(element.widget_data_status == true && !this.common.isEmpty(element.widget_data)){
                      console.log('sub widget_data', element.widget_data);
                      this.contactListData = element.widget_data;
                    }
                  }
                });
              }
            }
          }
        }
        if(contactResData.hasOwnProperty('account_name') && contactResData.hasOwnProperty('account_logo')){
          var v3companyLogo = contactResData.account_logo+'#@@@#'+contactResData.account_name;
          this.v3propensityService.v3SendData(v3companyLogo);
        }
      }
    }
  }
  ngAfterViewChecked(){
    this.cdRef.detectChanges();
  }

  toggleContactsDetailsMobile(){
    this.contactPopupStatus = !this.contactPopupStatus;
  }
  loadContactsDetailsMobile(contactDetails){
    console.log('contactDetails===>',contactDetails);
    this.currentContactList = contactDetails;
    //added Prerana 30-10-2020
    this.sendTrackCall(contactDetails.name);
    this.contactPopupStatus = true;
  }
  loadContactsDetails(popup:IPopup,contactDetails){
    console.log('contactDetails===>',contactDetails);

    //added Prerana 30-10-2020
    this.sendTrackCall(contactDetails.name);
  }

  //Prerana 30-10-2020
  sendTrackCall(email= ""){

    let contact_id = (email) ? email : ""; 

    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, this.sectionName, this.parentSubSectionName, this.parentSubSectionName, [], contact_id);
  }

  ngOnDestroy(): void {
    if(this.contactsSubscription){
      this.contactsSubscription.unsubscribe();
    }
    if(this.downloadContactReportSubscription){
      this.downloadContactReportSubscription.unsubscribe();
    }
  }

  isInArray(value, array) {
    return array.indexOf(value) > -1;
  }

  hideLoader(){
    this.isImgLoading = false;
  }

}
