import { Component, OnInit } from "@angular/core";
import { WebsiteTrackerService } from "../../services/website-tracker.service";
import { Subscription } from "rxjs";
import { environment } from "src/environments/environment";
import { MarketingService } from "src/app/marketing-view/services/marketingService/marketing.service";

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
  websiteTableData: any[] = [];
  selectedCompany;
  selectedTab;
  imgPath;
  newGifIconImg;
  companyLogo = require('../../../../assets/images/company-icon.png');
  flag: boolean= true;
  mobileView: boolean = false;
  showLoader = true;
  constructor(private webTrackerService: WebsiteTrackerService) {}

  ngOnInit() {
    this.newGifIconImg ='assets/images/new_icon.png';
    //   this.webTrackerService.companyName.subscribe((res)=>{
    //     this.companyName = res;

    // });
    this.getData();
  }
  getData() {
    //this.webTrackerService.getWebsiteTrackerData().subscribe((data)=>{
    //console.log("*** website data is ", data)
    this.selectedFilters["company_name"] = this.selectedCompany;
    this.selectedFilters["selected_tab"] = this.selectedTab;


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
  
  
  
  onCompanyChange(company) {
    this.selectedCompany = company;
    console.log("*** company is --", company);
  }

  buildWebsiteTableData(data) {
    //this.websiteTableData= [];
    console.log(data, "dataaa")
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

  onTabClick(selectedTab) {
    console.log("*** selected tab --", selectedTab)
    this.selectedTab = selectedTab;
    
   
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
