import { Component, OnInit } from "@angular/core";
import { WebsiteTrackerService } from "../../services/website-tracker.service";
import { Subscription } from "rxjs";
import { environment } from "src/environments/environment";
import { MarketingService } from "src/app/marketing-view/services/marketingService/marketing.service";
import { CommonServiceService } from "src/app/shared/services/common/common-service.service";
import { MatDialog } from "@angular/material";
import { WebTrackingComponent } from "src/app/competition-market-positioning/components/web-tracking/web-tracking.component";

@Component({
  selector: "app-website-tracker",
  templateUrl: "./website-tracker.component.html",
  styleUrls: ["./website-tracker.component.css"],
})
export class WebsiteTrackerComponent implements OnInit {
  getDataSubscription: Subscription;
  selectedFilters = {};
  selectedImageFilters = {};
  companyName: any[] = [];
  companyList: any[] = [];
  // companyList1: any = ["1", "2", "3","4","5","6"];
  websiteTableData: any[] = [];
  selectedCompany;
  month;
  selectedTab;
  containerActive=false;
  imgPath;
  newGifIconImg;
  DownloadReportAndUpdateAsmiEmailIds:any = [];
  companyLogo = require('../../../../assets/images/company-icon.png');
  flag: boolean= true;
  mobileView: boolean = false;
  showLoader = true;
  showwebtrakBtn:boolean = true;
  showDownloadReportAndUpdateAsmiBtn: boolean = false;
  showUpdateAsmiBtn: boolean = false;
  DateCall: { company: string; section: string; dt_filter: string; };
  event_type: { id: string; name: string; };
  constructor(private webTrackerService: WebsiteTrackerService,public dialog: MatDialog,  private common : CommonServiceService,) {}

  ngOnInit() {
    this.newGifIconImg ='assets/images/new_icon.png';
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      this.DownloadReportAndUpdateAsmiEmailIds = this.common.getDownloadReportAndUploadDataEmailIds();
      if(this.DownloadReportAndUpdateAsmiEmailIds.hasOwnProperty('download_access')){
        if(this.DownloadReportAndUpdateAsmiEmailIds.download_access){
          this.showDownloadReportAndUpdateAsmiBtn = (this.DownloadReportAndUpdateAsmiEmailIds.download_access.indexOf(userData.email.toLowerCase()) != -1) ? true : false;
        }
      }
      if(this.DownloadReportAndUpdateAsmiEmailIds.hasOwnProperty('upload_access')){
        if(this.DownloadReportAndUpdateAsmiEmailIds.upload_access){
          this.showwebtrakBtn = (this.DownloadReportAndUpdateAsmiEmailIds.upload_access.indexOf(userData.email.toLowerCase()) != -1) ? true : false;
          this.showUpdateAsmiBtn = (this.DownloadReportAndUpdateAsmiEmailIds.upload_access.indexOf(userData.email.toLowerCase()) != -1) ? true : false;
        }
      }
      //console.log('---------------->'+this.showDownloadReportAndUpdateAsmiBtn,this.DownloadReportAndUpdateAsmiEmailIds);
    }
    this.getData();
  }
  upwebtrackData($event){
    // console.log('updateAsmiData===>',$event);
    var userEmailId:any = '';
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      userEmailId = userData.email;
    }
    const dialogRef = this.dialog.open(WebTrackingComponent, {
      width: '75%',
      height: 'auto',
      disableClose: true,
      data: {
        accountId: '',
        accountName: '',
        reuesterEmailId: userEmailId,
        section: "Home",
        subsection: "Home",
        widget: "Home",
        zone: "landing page",
        DownloadReportAndUpdateAsmiEmailIds: this.DownloadReportAndUpdateAsmiEmailIds,
        showwebtrakBtn: this.showwebtrakBtn
      }
    });
  }
  getData() {
    //this.webTrackerService.getWebsiteTrackerData().subscribe((data)=>{
    //console.log("*** website data is ", data)
    this.selectedFilters["company_name"] = this.selectedCompany;
    this.selectedFilters["selected_tab"] = this.selectedTab;
    this.containerActive=!this.containerActive


    let filterData = {
      filters: this.selectedFilters,
    };
    this.webTrackerService.sendWebsiteTrackerData(filterData);
    if (this.getDataSubscription) {
      this.getDataSubscription.unsubscribe();
    }
    this.getDataSubscription = this.webTrackerService
      .getWebsiteTrackerData()
      .subscribe((msg: any) => {
        this.websiteTableData = [];
        this.companyList = msg.data.companies_list;
        console.log("company List is ----", this.companyList);
        this.buildWebsiteTableData(msg.data);
        this.imgPath =   msg.data.image;
      });
    // })
  }
  selectedMonths: number;

    months = [ 
        { id: "1", name: '1 Month' },
        { id: "2", name: '2 Months' },
        { id: "3", name: '3 Months' },
        { id: "4", name: '4 Months' },
        { id: "5", name: '5 Months' },
        { id: "6", name: '6 Months' }, 
    ];
  
  Date_data:boolean = false;
  onCompanyChange(company) {
    this.websiteTableData = [];
    // this.months = []
    this.event_type = this.months[0];
    this.selectedCompany = company;
    // this.Date_data =true;
   this. onCompanyChange1("")
    this.selectedTab0 = false;
    this.selectedTab1 = false;
    this.selectedTab2 = false; 
    this.selectedTab3 = false; 
    console.log("*** company is --", company);
  }
  onCompanyChange1(companyMonth) {  
    this.websiteTableData = []; 
    if(this.selectedCompany){
      this.selectedCompany ;
    }else{
      alert("Select Company Name")
    }
    if(this.selectedTab){
      this.selectedTab;
    }else{
      alert("Select Tab")
    }
    this.DateCall ={company:this.selectedCompany ,section:this.selectedTab,dt_filter:companyMonth.id}
    this.webTrackerService.sendDateRang(this.DateCall);
    if (this.getDataSubscription) {
      this.getDataSubscription.unsubscribe();
    }
    this.getDataSubscription = this.webTrackerService
    .getDateRang()
    .subscribe((msg: any) => {
      // this.websiteTableData = [];
      this.companyList = msg.data;
      console.log("company List is ----", this.companyList);
      this.buildWebsiteTableData1(msg.data);
      // this.imgPath =   msg.data.image;
    });
  //  this.month = 
  //  alert(JSON.stringify(this.DateCall )
  //      + "*** company is --", );
  }
  buildWebsiteTableData1(data) {
    
    this.websiteTableData= [];
    console.log(data, "dataaa")
    data["date"].forEach((item, index) => {
      let tempObj = {
        // dates: data["dates"][index],
        dates: data["date"][index], 
        image: data["pdf"][index], 
      };
      // index++;
      const sortByDate = tempObj => tempObj.sort((a, b) => a.date - b.date);
      this.websiteTableData.push(tempObj);
      
     
    });
    //this.flag = false;
    console.log("--umessssss", this.websiteTableData);
  }
  buildWebsiteTableData(data) {
    //this.websiteTableData= [];
    // console.log(data, "dataaa")
    data["dates"].forEach((item, index) => {
      let tempObj = {
        dates: data["dates"][index],  
        image: data["image"][index], 

        keyword: data["keyword"][index],
        rating: data["rating"][index]
        // 'Date':data['Date'][index],
      };
      // index++;
      this.websiteTableData.push(tempObj);
      
     
    });
    //this.flag = false;
    console.log("*** websiet table data--", this.websiteTableData);
  }
  selectedTab0:boolean=false;
  selectedTab1:boolean=false;
  selectedTab2:boolean=false;
  selectedTab3:boolean=false;

  onTabClick(selectedTab) { 
    this.event_type = this.months[0];
    this.selectedTab = selectedTab;
    this.Date_data =true; 
   if(this.selectedTab==="Mainpage"){
    
    this.selectedTab0 = true;
    this.selectedTab1 = false;
    this.selectedTab2 = false; 
    this.selectedTab3 = false; 

   }else if (this.selectedTab==="Youtube"){ 
    this.selectedTab1 = true;
    this.selectedTab0 = false; 
    this.selectedTab2 = false; 
    this.selectedTab3 = false; 

   }else if (this.selectedTab==="Blog"){ 
    this.selectedTab2 = true;
    this.selectedTab1 = false; 
    this.selectedTab0 = false; 
    this.selectedTab3 = false; 

   }else if (this.selectedTab==="News room"){ 
    this.selectedTab3 = true;
    this.selectedTab2 = false;  
    this.selectedTab1 = false; 
    this.selectedTab0 = false; 

   }
    console.log("*** selected company --", this.selectedCompany)
    this.getData();    
  }
  
  submitRelevence(type, data, i) {
    let imageIndex = data['image'].indexOf('All_final2/');
    let imageId = data['image'].slice(imageIndex + 11);

console.log("*** imageIndex",imageIndex)
console.log("*** imageId",imageId)
    this.selectedImageFilters["company_name"] = this.selectedCompany;
    this.selectedImageFilters["selected_tab"] = this.selectedTab;
    this.selectedImageFilters["image"] = imageId;
    this.selectedImageFilters["rating"] =  type;

    let filterData = {
      filters: this.selectedImageFilters,
    };
    this.webTrackerService.sendWebsiteTrackerData(filterData);
    if (this.getDataSubscription) {
      this.getDataSubscription.unsubscribe();
    }
    this.getDataSubscription = this.webTrackerService
      .getWebsiteTrackerData()
      .subscribe((msg: any) => {
        this.websiteTableData = [];
        this.companyList = msg.data.companies_list;
        console.log("company List is ----", this.companyList);
        this.buildWebsiteTableData(msg.data);
        this.imgPath =   msg.data.image;
      });
    // })
    console.log(type, data ,i,"relevancedataaaaa")
  }

  test(event) {
    console.log("*** envet", event)
  }
  
}
