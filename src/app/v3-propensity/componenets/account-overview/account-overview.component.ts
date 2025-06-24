import { Component, OnInit } from '@angular/core';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { ActivatedRoute, Router } from '@angular/router';
import { V3PropensityService } from '../../services/v3-propensity.service';
import { LocalStorageService } from '../../services/local-storage.service';
import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';

@Component({
  selector: 'app-account-overview',
  templateUrl: './account-overview.component.html',
  styleUrls: ['./account-overview.component.css']
})
export class AccountOverviewComponent implements OnInit {

  myCarouselOptions = {
    items: 4, 
    dots: true, 
    nav: true, 
    onTranslate: () => {
      this.sendTrackData("", "Competition");
   }
  };

  companyLogoSrc:any = '';
  accOverviewSubscription: Subscription;
  subSectionName: any = "";
  widgetName: any = "";
  accountId:string;
  filterData:any;
  datatosend:any;
  accountOverviewData:any = [];

  showLoader: boolean = true;
  dataNotFound: boolean = false;
  isImgLoading:boolean;

  accAccountDescriptionData:any = [];
  accFirmographicsData:any = [];
  accCompetitorsData:any = [];
  accGlobalPresenseData:any = [];
  accEmployeeInsightsData:any = [];
  accRecentNewsData:any = [];
  categoryWiseNews:any = [];
  categoryNewsKeys:any = [];
  defaultSelectedCategory:any = '';
  showAccountDescriptionLoader: boolean = true;
  showFirmographicsLoader: boolean = true;
  onlyFirstSectionDataActive:boolean = false;
  localData: any //Prerana 30-10-2020
  interval: any //Prerana 30-10-2020
  accGeoInsightsData:any = [];
  currentUrlStr:string='';
  financialData:any = [];
  mobileView: boolean = false;
  account_name:any;
  newsFilter:any = {};
  main_categoryWiseNews:any = [];
  main_categoryNewsKeys:any = [];
  main_defaultSelectedCategory:any = '';
  constructor(public common: CommonServiceService, private route: ActivatedRoute,  private router: Router, private v3propensityService : V3PropensityService, private localStorageService:LocalStorageService, 
  public breakpointObserver: BreakpointObserver) { }

  ngOnInit() {
    var currentUrl = this.router.url.split('/');
    this.currentUrlStr = (currentUrl[2])  ? currentUrl[2] : '';
    this.localData = this.common.getLocalData(0); // get localstorage data Prerana 30-10-2020

    if (!this.common.accountId){
      let accountId = this.route.snapshot.params['accountId'];
      this.accountId = accountId;
      this.v3propensityService.updateAccId.next(accountId);
    }else{
      this.accountId = this.common.accountId
    }
    if(this.localStorageService.get('tab_account_overview') && this.localStorageService.get('account_id') == this.accountId){
      var acoData = this.localStorageService.get('tab_account_overview');
      this.sendTrackData();
      if(!this.common.isEmpty(acoData)){
        if(acoData.section_name == "Account Overview"){
          //console.log("section_name................. ",acoData.section_name);
          if(!this.common.isEmpty(acoData.section_data)){
            //console.log("section_data................. ",acoData.section_data);
            if(acoData.section_data.sub_section_name == "Account Overview" && this.isInArray("Account Overview",acoData.section_data.sub_sections_present) && !this.common.isEmpty(acoData.section_data.sub_section_data)){
              //console.log("sub - section_data................. ",acoData.section_data.sub_section_data);
              if(!this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data) && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_name)){
                console.log("widgets_data - ................. ",acoData.section_data.sub_section_data.widgets_data);
                var widgetsNameArr = acoData.section_data.sub_section_data.widgets_name;
                widgetsNameArr.forEach((wele,indx) => {
                  console.log('index==>'+indx, wele);
                  if(wele == 'Account Description'){
                    if(acoData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                      this.accAccountDescriptionData = acoData.section_data.sub_section_data.widgets_data[indx].widget_data; 

                      this.widgetName = acoData.section_data.sub_section_data.widgets_data[indx].widget_name;
                      //this.companyLogoSrc = this.accAccountDescriptionData.company_logo;
                    }
                  }else if(wele == 'Firmographics'){
                    if(acoData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                      this.accFirmographicsData = acoData.section_data.sub_section_data.widgets_data[indx].widget_data; 

                      this.widgetName = acoData.section_data.sub_section_data.widgets_data[indx].widget_name;
                    }
                  }else if(wele == 'Competitors'){
                    if(acoData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                      this.accCompetitorsData = acoData.section_data.sub_section_data.widgets_data[indx].widget_data; 

                      this.widgetName = acoData.section_data.sub_section_data.widgets_data[indx].widget_name;
                    }
                  }else if(wele == 'Global Presense'){
                    if(acoData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                      this.accGlobalPresenseData = acoData.section_data.sub_section_data.widgets_data[indx].widget_data; 

                      this.widgetName = acoData.section_data.sub_section_data.widgets_data[indx].widget_name;
                    }
                  }else if(wele == 'Employee Insights'){
                    if(acoData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                      this.accEmployeeInsightsData = acoData.section_data.sub_section_data.widgets_data[indx].widget_data; 

                      this.widgetName = acoData.section_data.sub_section_data.widgets_data[indx].widget_name;
                    }
                  }else if(wele == 'Global Presence Insights'){
                    if(acoData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                      this.accGeoInsightsData = acoData.section_data.sub_section_data.widgets_data[indx].widget_data; 
                    }
                  }else if(wele == 'Recent News'){
                    if(acoData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                      this.newsFilter = acoData.section_data.sub_section_data.widgets_data[indx].widget_filter;
                      this.accRecentNewsData = acoData.section_data.sub_section_data.widgets_data[indx].widget_data; 
                      this.main_categoryWiseNews = this.accRecentNewsData.reduce(function(result, current) {
                        result[current.main_filter] = result[current.main_filter] || [];
                        result[current.main_filter].push(current);
                        return result;
                      }, {});
                      this.main_categoryNewsKeys = Object.keys(this.main_categoryWiseNews);
                      // console.log('main_categoryWiseNews==>',this.main_categoryNewsKeys[Object.keys(this.main_categoryNewsKeys)[0]]);
                      this.filterNewsByCategory(this.main_categoryWiseNews[this.main_categoryNewsKeys[Object.keys(this.main_categoryNewsKeys)[0]]]);
                      // this.categoryWiseNews = this.accRecentNewsData.reduce(function(result, current) {
                      //   result[current.category] = result[current.category] || [];
                      //   result[current.category].push(current);
                      //   return result;
                      // }, {});
                      // this.categoryNewsKeys = Object.keys(this.categoryWiseNews);
                      // this.defaultSelectedCategory = this.categoryNewsKeys[Object.keys(this.categoryNewsKeys)[0]]; 
                      this.widgetName = acoData.section_data.sub_section_data.widgets_data[indx].widget_name;                      
                    }
                  }else if(wele == 'Financial Data'){
                    if(acoData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                      this.financialData = acoData.section_data.sub_section_data.widgets_data[indx].widget_data; 
                    }
                  }
                });
              }
            }
          }
          if(acoData.hasOwnProperty('account_name') && acoData.hasOwnProperty('account_logo')){
            var v3companyLogo = acoData.account_logo+'#@@@#'+acoData.account_name;
            this.v3propensityService.v3SendData(v3companyLogo);
            this.account_name = acoData.account_name;
          }
          this.showLoader = false;
          this.showAccountDescriptionLoader = false;
          this.showFirmographicsLoader = false;
        }else{
          if(this.currentUrlStr == 'account-overview')
          {
            this.getAccountOverviewData();
          }else{
            this.showLoader = false;         
            this.showAccountDescriptionLoader = false;
            this.showFirmographicsLoader = false;
          }
        }
      }
    }else{
      this.getAccountOverviewData();
      this.sendTrackData();
  
      //Response of account contacts
      this.accOverviewSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
        (msg: any)  => {
          var acoData = msg;
          // console.log("Account Overview data................. ",msg);
          if(!this.common.isEmpty(acoData)){
            if(acoData.section_name == "Account Overview"){
              this.localStorageService.set('tab_account_overview', acoData);
              //console.log("section_name................. ",acoData.section_name);
              if(!this.common.isEmpty(acoData.section_data)){
                //console.log("section_data................. ",acoData.section_data);
                if(acoData.section_data.sub_section_name == "Account Overview" && this.isInArray("Account Overview",acoData.section_data.sub_sections_present) && !this.common.isEmpty(acoData.section_data.sub_section_data)){
                  //console.log("sub - section_data................. ",acoData.section_data.sub_section_data);
                  if(!this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data) && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_name)){
                    // console.log("widgets_data - ................. ",acoData.section_data.sub_section_data.widgets_data);
                    var widgetsNameArr = acoData.section_data.sub_section_data.widgets_name;
                    widgetsNameArr.forEach((wele,indx) => {
                      // console.log('index==>'+indx, wele);
                      if(wele == 'Account Description'){
                        if(acoData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                          this.accAccountDescriptionData = acoData.section_data.sub_section_data.widgets_data[indx].widget_data; 
  
                          this.widgetName = acoData.section_data.sub_section_data.widgets_data[indx].widget_name;
                          //this.companyLogoSrc = this.accAccountDescriptionData.company_logo;
                        }
                      }else if(wele == 'Firmographics'){
                        if(acoData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                          this.accFirmographicsData = acoData.section_data.sub_section_data.widgets_data[indx].widget_data; 
  
                          this.widgetName = acoData.section_data.sub_section_data.widgets_data[indx].widget_name;
                        }
                      }else if(wele == 'Competitors'){
                        if(acoData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                          this.accCompetitorsData = acoData.section_data.sub_section_data.widgets_data[indx].widget_data; 
  
                          this.widgetName = acoData.section_data.sub_section_data.widgets_data[indx].widget_name;
                        }
                      }else if(wele == 'Global Presense'){
                        if(acoData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                          this.accGlobalPresenseData = acoData.section_data.sub_section_data.widgets_data[indx].widget_data; 
  
                          this.widgetName = acoData.section_data.sub_section_data.widgets_data[indx].widget_name;
                        }
                      }else if(wele == 'Employee Insights'){
                        if(acoData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                          this.accEmployeeInsightsData = acoData.section_data.sub_section_data.widgets_data[indx].widget_data; 
  
                          this.widgetName = acoData.section_data.sub_section_data.widgets_data[indx].widget_name;
                        }
                      }else if(wele == 'Global Presence Insights'){
                        if(acoData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                          this.accGeoInsightsData = acoData.section_data.sub_section_data.widgets_data[indx].widget_data; 
                        }
                      }else if(wele == 'Recent News'){
                        if(acoData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                          this.newsFilter = acoData.section_data.sub_section_data.widgets_data[indx].widget_filter;
                          this.accRecentNewsData = acoData.section_data.sub_section_data.widgets_data[indx].widget_data; 
                          this.main_categoryWiseNews = this.accRecentNewsData.reduce(function(result, current) {
                            result[current.main_filter] = result[current.main_filter] || [];
                            result[current.main_filter].push(current);
                            return result;
                          }, {});
                          this.main_categoryNewsKeys = Object.keys(this.main_categoryWiseNews);
                          // console.log('main_categoryWiseNews==>',this.main_categoryNewsKeys[Object.keys(this.main_categoryNewsKeys)[0]]);
                          this.filterNewsByCategory(this.main_categoryWiseNews[this.main_categoryNewsKeys[Object.keys(this.main_categoryNewsKeys)[0]]]);
                          
                          this.widgetName = acoData.section_data.sub_section_data.widgets_data[indx].widget_name;
                        }
                      }else if(wele == 'Financial Data'){
                        if(acoData.section_data.sub_section_data.widgets_data[indx].widget_data_status && !this.common.isEmpty(acoData.section_data.sub_section_data.widgets_data[indx].widget_data)){
                          this.financialData = acoData.section_data.sub_section_data.widgets_data[indx].widget_data; 
                        }
                      }
                    });
                  }
                }
              }
              if(acoData.hasOwnProperty('account_name') && acoData.hasOwnProperty('account_logo')){
                var v3companyLogo = acoData.account_logo+'#@@@#'+acoData.account_name;
                this.v3propensityService.v3SendData(v3companyLogo);
              }
              this.showLoader = false;
              this.showAccountDescriptionLoader = false;
              this.showFirmographicsLoader = false;
            }else{
              if(this.currentUrlStr == 'account-overview')
              {
                this.getAccountOverviewData();
              }else{
                this.showLoader = false;         
                this.showAccountDescriptionLoader = false;
                this.showFirmographicsLoader = false;
              }
            }
          }
        },(error: any) => {
          console.log('API ERROR : ',error); 
          this.showLoader = false;         
          this.showAccountDescriptionLoader = false;
          this.showFirmographicsLoader = false;
        }
      );
    }
    //set mobileView boolean using breakpoint
    this.breakpointObserver
    .observe(['(min-width: 769px)'])
    .subscribe((state: BreakpointState) => {
      if (state.matches) {
        this.mobileView = false;
      } else {
        this.mobileView = true;
      }
    });
      
  }
  getAccountOverviewData(){
    this.subSectionName = "";      
    this.datatosend = {
      "section_name" : "Account Overview",
      "sub_section_name" : this.subSectionName,
      "widget_name" : "",
      "asmi_v3_call_type" : "section_fresh_job",
      "widget_filter" : [],
      "account_id" : this.accountId,
    }
    //To send Request
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
  }
  ngOnDestroy() {
    if(this.accOverviewSubscription){
      this.accOverviewSubscription.unsubscribe();
    }
    this.accAccountDescriptionData = [];
    this.accFirmographicsData = [];
    this.accCompetitorsData = [];
    this.accGlobalPresenseData = [];
    this.accEmployeeInsightsData = [];
    this.accGeoInsightsData = [];
    this.accRecentNewsData = [];
  }

  isInArray(value, array) {
    return array.indexOf(value) > -1;
  }

  hideLoader(){
    this.isImgLoading = false;
  }
  applyRecentNewsFilter(recentNewKey){
    this.defaultSelectedCategory = recentNewKey;

    //Prerana 30-10-2020
    this.sendTrackData(recentNewKey)
  }
  
  //Prerana 30-10-2020
  sendTrackData(key = "", widget="", word=""){
    let wid = (widget) ? widget : this.widgetName;
    //added call for user activity Prerana 30-10-2020

    if(!key.length){
      this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, "Account Overview", this.subSectionName, wid, [], "", word);
    } else {
      let obj = {"filter_name":key,"filter_selected":[key]}
      let arr = [];
      arr.push(obj);
      this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, "Account Overview", this.subSectionName, wid, arr, "", word);
    }
  }
  getValidUrl(url){
    var pattern = /^((http|https|ftp):\/\/)/;

    if(!pattern.test(url)) {
      url = "http://" + url;
    }
    return url;
  }
  openMailTo(insightdata){
    var link ="mailto:"+((insightdata.user_email) ? insightdata.user_email : '')+"?subject=Sources requested : "+this.account_name +"&body="+ 'Account Overview' + ' -- '+ 'Global Presence Insights' +'%0D%0A%0D%0A'+ insightdata.insight;
    this.sendTrackData("", "Global Presence Insights", link );
    const windowRef = window.open(link, '_blank');
    windowRef.focus();
    setTimeout(function(){
      if(!windowRef.document.hasFocus()) {
          windowRef.close();
      }
    }, 500);
  }
  redirectToIndustryWall(res_v){
    if(res_v.mapped_industry){
      // this.common.changeIndustryWallDefaultValue(res_v.mapped_industry);
      this.common.IndustryWallDefaultValue = res_v.mapped_industry;
    }
    this.sendTrackData('', 'Financial Data', res_v.industry);
    this.router.navigate(['/industry-wall']); //res_v.industry_wall;
  }
  filterNewsByCategory(news_list:any){
    console.log('news_list',news_list);
    if(news_list){
      var res_news_list = news_list;
      console.log(res_news_list);
      this.categoryWiseNews = res_news_list.reduce(function(result, current) {
        result[current.category] = result[current.category] || [];
        result[current.category].push(current);
        return result;
      }, {});
      this.categoryNewsKeys = Object.keys(this.categoryWiseNews);
      this.defaultSelectedCategory = this.categoryNewsKeys[Object.keys(this.categoryNewsKeys)[0]]; 
    }else{
      this.categoryWiseNews = [];
      this.categoryNewsKeys = [];
      this.defaultSelectedCategory = '';
    }
  }
  onNewsFilterApply(event, filterName){
    // console.log(event, filterName);
    this.filterNewsByCategory(this.main_categoryWiseNews[event]);
  }
}
