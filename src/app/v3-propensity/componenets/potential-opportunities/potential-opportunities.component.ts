import { Component, OnInit, ViewChild } from '@angular/core';
import { IPopup, SuiPopupConfig } from 'ng2-semantic-ui';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { Subscription } from 'rxjs';
import { V3PropensityService } from '../../services/v3-propensity.service';
import { ModalService } from '../../../shared/services/modal-service/modal.service';
import { OwlCarousel } from 'ngx-owl-carousel';
import { AnalystModule } from 'src/app/analyst/analyst.module';
import { LocalStorageService } from '../../services/local-storage.service';

@Component({
  selector: 'app-potential-opportunities',
  templateUrl: './potential-opportunities.component.html',
  styleUrls: ['./potential-opportunities.component.css']
})
export class PotentialOpportunitiesComponent implements OnInit {
  opSubscription: Subscription;
  funnelAnalysisView: any;
  filterData:any;
  datatosend:any;
  selectedTab:any;
  tempsubSelectionName:string;
  sectionName = "Potential Opportunities";
  subSectionName: any = '';
  widgetName: any = "";
  opportunitiesAreaData: any = [];
  potentialOpportunitiesData:any = [];
  productAffinityData: any = [];
  accountId:string;
  matrixOf = {};
  presentWidgets : any = []
  //matrixOf: any = { y: 3, x: 3 };
  all_product_names = [];
  chartData: any = {};
  isNextArrowDisabled: boolean = false;
  isPrevArrowDisabled: boolean = false;
  lastPopUpmsg:boolean = false;
  carausalConfig={
    items: 1, 
    dots: true,
    mouseDrag: false,
    touchDrag: false,
    pullDrag: false, 
    margin:10,
    nav: false,
    navText: ["<i aria-hidden='true' class='fa fa-caret-left prev' id='prev'>Prev</i>","<i aria-hidden='true' class='fa fa-caret-right next'>Next</i>"],
    navClass: ['owl-prev', 'owl-next'],
    responsiveClass:true,
    responsive:{
        0:{

            items:1
        },
        480:{

            items:1
        },
        568:{

            items:1
        },
        667:{

            items:1
        },
        768:{

            items:1
        },
        1024:{
            items:1
        }
    },
    onTranslate: (event) => {
      this.sendTrackData(this.opportunitiesAreaData[this.currentSlide].fid);
      if (event.item.index === event.item.count - 1) {
        // It's the last
        this.lastPopUpmsg = true;
      }else{
        this.lastPopUpmsg = false;
      }
   }
  };
  showLoader: boolean = true;
  dataNotFound: boolean = false;
  showValideOpportunity: boolean = false;
  colorCodes:any = ['#009DFF', '#35A847', '#D8DC03'];
  tempPopupCond: boolean = true;
  isPrev: boolean = false;
  isNext: boolean = false;
  currentSlide: number = 0;
  totalSlide: number;
  isOneByThreeMatrix: boolean = false;
  @ViewChild('owlElement') owlElement: OwlCarousel;
  localData: any //Prerana 30-10-2020
  interval: any //Prerana 30-10-2020
  currentUrlStr:string = '';
  constructor( 
    public common: CommonServiceService, 
    private route: ActivatedRoute,  
    private router: Router,
    private v3propensityService : V3PropensityService,
    private modalService: ModalService, private localStorageService:LocalStorageService) { }
  
  productGridCategories = [{'cat': 'Possibility of a new opportunity', 'class':'possibility-of-opportunity'} , {'cat': 'Possibility to churn competition', 'class': 'possibility-of-competition'}, {'cat': 'Possibility of upsell', 'class': 'possibility-of-upsell'},{'cat': 'Intent not available', 'class':'opportunity-no-intent'},{'cat': 'Analyst Identified Opportunity', 'class':'opportunity_flag'}];
  catPopup = ['No previous Open / Won / Lost opportunity for the product, but 1st / 3rd party Intent is present', 'Previously Dropped / Lost opportunity exists for the product and 1st / 3rd party Intent is also present', 'Previously Won opportunity exists for the product and 1st / 3rd party Intent is also present', 'Intent not available','Analyst Identified Opportunity'];

  ngOnInit() {
    var currentUrl = this.router.url.split('/');
    this.currentUrlStr = (currentUrl[2])  ? currentUrl[2] : '';
    this.localData = this.common.getLocalData(0); // get localstorage data Prerana 30-10-2020
    
      //Get account id from url
      if (!this.common.accountId){
        let accountId = this.route.snapshot.params['accountId'];
        this.common.accountId = accountId;
        this.accountId = accountId;
        this.v3propensityService.updateAccId.next(accountId);
      }else{
        this.accountId = this.common.accountId
      }
      this.sectionName = "Potential Opportunities"
      this.subSectionName = "";
      if(this.localStorageService.get('tab_potential_opportunities') && this.localStorageService.get('account_id') == this.accountId){
        var msg = this.localStorageService.get('tab_potential_opportunities');
        console.log('tab_potential_opportunities ==',msg)
        if(!this.common.isEmpty(msg)){
          if(this.currentUrlStr != 'potential-opportunities'){
            this.showLoader = false;
            this.dataNotFound = true;
            this.opSubscription.unsubscribe();
          }else if(!this.common.isEmpty(msg.section_name) && msg.section_name == this.sectionName){
            this.showLoader = false;          
            if(this.localStorageService.get('tab_potential_opportunities') == null){
              this.localStorageService.set('tab_potential_opportunities',msg);
            }
            this.potentialOpportunitiesData = msg;
            if(!this.common.isEmpty(msg.section_data.sub_section_name)){
              this.subSectionName = msg.section_data.sub_section_name;
            }
  
            //Prerana 30-10-2020
            if(!this.common.isEmpty(msg.section_data.sub_section_data.widgets_present)){
              this.widgetName = msg.section_data.sub_section_data.widgets_present[0];
            }   
            
            this.presentWidgets = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_present'];
            if(this.presentWidgets.indexOf('Product Affinity Matrix') != -1){
              if(this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][0].widget_data_status){                    
                this.productAffinityData = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][0].widget_data;

                this.widgetName = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][0].widget_name;
                
                this.chartData = this.productAffinityData.product_propensity_grid;
                
                this.matrixOf = this.productAffinityData.propensity_grid_matrix;
                if (this.matrixOf['y'] == 1){
                  this.productGridCategories = [{'cat': 'Analyst Identified Opportunity', 'class':'opportunity_flag'}];
                  this.catPopup = ['Analyst Identified Opportunity'];
                  this.isOneByThreeMatrix = true;
                }
                this.all_product_names = Object.keys(this.productAffinityData.product_propensity_grid);
                this.chartData['flag'] = "propensity_grid";  
  
                //prerana 30-10-2020
                this.chartData['section'] = this.sectionName;
                this.chartData['subsection'] = this.subSectionName;
                this.chartData['widget'] = this.widgetName;
                
                if(this.presentWidgets.indexOf('Opportunities Areas') != -1){
                  let opportunityData = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][1]['widget_data'];

                  this.widgetName = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][1].widget_name;
                  
                  for (let key in this.chartData){
                    if (key != "flag"){
                      const random = Math.floor(Math.random() * 3);
                       //this.chartData[key]['color'] = this.colorCodes[random];
                    }
                    opportunuty_loop:  for (let index in opportunityData){
                      let rows = opportunityData[index]['data']['rows'];
                      for (let i in rows) {
                        if (opportunityData[index]['data']['rows'][i]['relevant_products'].indexOf(key) != -1){
                          this.chartData[key]['v3Flag'] = true;
                          opportunityData[index]['flag_available'] = true;
                          break opportunuty_loop;
                        } 
                      } 
                    }
                  }
                }
              }
            }
            console.log('this.chartData ==',this.chartData);
            if(this.presentWidgets.indexOf('Opportunities Areas') != -1){
              this.opportunitiesAreaData = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][1]['widget_data'];
              
              this.widgetName = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][1].widget_name;

              this.totalSlide = this.opportunitiesAreaData.length;
              console.log('categoryData',this.opportunitiesAreaData);
              this.opportunitiesAreaData.map(categoryData=>{
                // categoryData['txtcolor'] = this.getRandomRolor();
                var themeName = categoryData.category;
                if(themeName.toUpperCase() == 'BORDERLESS GROWTH'){
                  categoryData['txtcolor'] = '#ffcd00';
                }else if(themeName.toUpperCase() == 'DELIVER CUSTOMER EXPERIENCE AND PRODUCT INNOVATION'){
                  categoryData['txtcolor'] = '#af328a';
                }else if(themeName.toUpperCase() == 'ENHANCE PRODUCTIVITY AND EFFICIENCY'){
                  categoryData['txtcolor'] = '#ea7926';
                }else if(themeName.toUpperCase() == 'MANAGE RISKS'){
                  categoryData['txtcolor'] = '#00008b';
                }else if(themeName.toUpperCase() == 'BUILD AGILITY'){
                  categoryData['txtcolor'] = '#006400';
                }else{
                  categoryData['txtcolor'] = this.getRandomRolor();
                }
                let length = categoryData['data']['rows'].length;
                categoryData['area_focus_length'] = [];
                categoryData['read_text'] = [];
                for (let i = 0; i< length; i++){
                  categoryData['area_focus_length'].push(1);
                  categoryData['read_text'].push("Read More");
                }
              });
              if(this.opportunitiesAreaData.length == 1){
                this.isNextArrowDisabled = true;
                this.isPrevArrowDisabled = true;
              }
            }                  
            
            if(msg.hasOwnProperty('account_name') && msg.hasOwnProperty('account_logo')){
              var v3companyLogo = msg.account_logo+'#@@@#'+msg.account_name;
              this.v3propensityService.v3SendData(v3companyLogo);
            }
            if(this.common.isEmpty(this.chartData) && this.common.isEmpty(this.opportunitiesAreaData)){
              this.dataNotFound = true;
            }
          }else{
            this.getPotentialOppData();
          }
        }else{
          this.showLoader = false;
          this.dataNotFound = true;
        }
      }else{
        this.getPotentialOppData();
      }
      this.sendTrackData(); //prerana 4-11-2020

      this.opSubscription = this.v3propensityService.responseForAsmiv3FromDevtoUI().subscribe(
        (msg: any)  => {
          if(!this.common.isEmpty(msg)){
            if(this.currentUrlStr != 'potential-opportunities'){
              this.showLoader = false;
              this.dataNotFound = true;
              this.opSubscription.unsubscribe();
            }else if(!this.common.isEmpty(msg.section_name) && msg.section_name == this.sectionName){
              this.showLoader = false;          
              if(this.localStorageService.get('tab_potential_opportunities') == null){
                this.localStorageService.set('tab_potential_opportunities',msg);
              }
              this.potentialOpportunitiesData = msg;
              if(!this.common.isEmpty(msg.section_data.sub_section_name)){
                this.subSectionName = msg.section_data.sub_section_name;
              }
    
              //Prerana 30-10-2020
              if(!this.common.isEmpty(msg.section_data.sub_section_data.widgets_present)){
                this.widgetName = msg.section_data.sub_section_data.widgets_present[0];
              }   
              
              this.presentWidgets = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_present'];
              if(this.presentWidgets.indexOf('Product Affinity Matrix') != -1){
                if(this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][0].widget_data_status){                    
                  this.productAffinityData = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][0].widget_data;

                  this.widgetName = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][0].widget_name;
                  
                  this.chartData = this.productAffinityData.product_propensity_grid;
                  
                  this.matrixOf = this.productAffinityData.propensity_grid_matrix;
                  if (this.matrixOf['y'] == 1){
                    this.productGridCategories = [{'cat': 'Analyst Identified Opportunity', 'class':'opportunity_flag'}];
                    this.catPopup = ['Analyst Identified Opportunity'];
                    this.isOneByThreeMatrix = true;
                  }
                  this.all_product_names = Object.keys(this.productAffinityData.product_propensity_grid);
                  this.chartData['flag'] = "propensity_grid";  
    
                  //prerana 30-10-2020
                  this.chartData['section'] = this.sectionName;
                  this.chartData['subsection'] = this.subSectionName;
                  this.chartData['widget'] = this.widgetName;
                  
                  if(this.presentWidgets.indexOf('Opportunities Areas') != -1){
                    let opportunityData = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][1]['widget_data'];

                    this.widgetName = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][1].widget_name;
                    
                    for (let key in this.chartData){
                      if (key != "flag"){
                        const random = Math.floor(Math.random() * 3);
                        // this.chartData[key]['color'] = this.colorCodes[random];
                      }
                      opportunuty_loop:  for (let index in opportunityData){
                        let rows = opportunityData[index]['data']['rows'];
                        for (let i in rows) {
                          if (opportunityData[index]['data']['rows'][i]['relevant_products'].indexOf(key) != -1){
                            this.chartData[key]['v3Flag'] = true;
                            opportunityData[index]['flag_available'] = true;
                            break opportunuty_loop;
                          } 
                        } 
                      }
                    }
                  }
                }
              }
              if(this.presentWidgets.indexOf('Opportunities Areas') != -1){
                this.opportunitiesAreaData = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][1]['widget_data'];
                
                this.widgetName = this.potentialOpportunitiesData['section_data']['sub_section_data']['widgets_data'][1].widget_name;

                this.totalSlide = this.opportunitiesAreaData.length;
                console.log('categoryData',this.opportunitiesAreaData);
                this.opportunitiesAreaData.map(categoryData=>{
                  // categoryData['txtcolor'] = this.getRandomRolor();
                  var themeName = categoryData.category;
                  if(themeName.toUpperCase() == 'BORDERLESS GROWTH'){
                    categoryData['txtcolor'] = '#ffcd00';
                  }else if(themeName.toUpperCase() == 'DELIVER CUSTOMER EXPERIENCE AND PRODUCT INNOVATION'){
                    categoryData['txtcolor'] = '#af328a';
                  }else if(themeName.toUpperCase() == 'ENHANCE PRODUCTIVITY AND EFFICIENCY'){
                    categoryData['txtcolor'] = '#ea7926';
                  }else if(themeName.toUpperCase() == 'MANAGE RISKS'){
                    categoryData['txtcolor'] = '#00008b';
                  }else if(themeName.toUpperCase() == 'BUILD AGILITY'){
                    categoryData['txtcolor'] = '#006400';
                  }else{
                    categoryData['txtcolor'] = this.getRandomRolor();
                  }
                  let length = categoryData['data']['rows'].length;
                  categoryData['area_focus_length'] = [];
                  categoryData['read_text'] = [];
                  for (let i = 0; i< length; i++){
                    categoryData['area_focus_length'].push(1);
                    categoryData['read_text'].push("Read More");
                  }
                });
                if(this.opportunitiesAreaData.length == 1){
                  this.isNextArrowDisabled = true;
                  this.isPrevArrowDisabled = true;
                }
              }                  
              
              if(msg.hasOwnProperty('account_name') && msg.hasOwnProperty('account_logo')){
                var v3companyLogo = msg.account_logo+'#@@@#'+msg.account_name;
                this.v3propensityService.v3SendData(v3companyLogo);
              }
              if(this.common.isEmpty(this.chartData) && this.common.isEmpty(this.opportunitiesAreaData)){
                this.dataNotFound = true;
              }
            }else{
              this.getPotentialOppData();
            }
          }else{
            this.showLoader = false;
            this.dataNotFound = true;
          }
      });

  }
  getPotentialOppData(){
    this.datatosend = {
      "section_name" : this.sectionName,
      "sub_section_name" : this.subSectionName,
      "widget_name" : "",
      "asmi_v3_call_type" : "section_fresh_job",
      "widget_filter" : [],
      "account_id" : this.accountId,
    }
    
    //To send Request
    this.v3propensityService.requestForAsmiv3FromUItoDev(this.datatosend);
  }
  //Prerana 30-10-2020
  sendTrackData(fid=""){
    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.widgetName, [], "", "", fid);
  }

  onPreviousSlide(){
    if (this.currentSlide > 0){
      const feedbackGiven = this.opportunitiesAreaData[this.currentSlide].feedback_given;
      this.isNextArrowDisabled = false;
      if (!feedbackGiven){  
        this.showValideOpportunity = true;
        this.isPrev = true;
        this.isNext = false;
      }
      else if (this.owlElement){
        this.currentSlide--;
        if (this.currentSlide == 0){
          this.isPrevArrowDisabled = true;
        }
        this.owlElement.previous([200]);
      }
    }
  }
  onNextSlide(event){
    if (this.currentSlide < (this.totalSlide - 1)){
      this.isPrevArrowDisabled = false;
      const feedbackGiven = this.opportunitiesAreaData[this.currentSlide].feedback_given;
      if (!feedbackGiven){
        this.showValideOpportunity = true;
        this.isPrev = false;
        this.isNext = true;
      }
      else if (this.owlElement){
        this.currentSlide++
        if (this.currentSlide == (this.totalSlide - 1)){
          this.isNextArrowDisabled = true;
        }
        this.owlElement.next([200]);
      }
    }
  }
  slideChange(modal, type){
    
    this.showValideOpportunity = false;
    let category = this.opportunitiesAreaData[this.currentSlide].category;
    const userInfo: any = JSON.parse(localStorage.getItem("==0"));
    
    const data = new FormData(); 
    data.append("fid", this.opportunitiesAreaData[this.currentSlide].fid); 
    data.append("theme", category); 
    data.append("email_id", userInfo.email); 
    data.append("valid", type); 
    data.append("account_id", this.accountId)
    
    this.v3propensityService.opportunitiesAreasFeedBack(data).subscribe(res=>{
      if (res['status'] == 200){
        this.opportunitiesAreaData[this.currentSlide].feedback_given = true;
        if(type){
          this.opportunitiesAreaData[this.currentSlide].liked = true;
          this.opportunitiesAreaData[this.currentSlide].like_count += 1;
        }
        if (this.isNext){
          this.currentSlide++;
          this.owlElement.next([200]);
          if (this.currentSlide == (this.totalSlide - 1)){
            this.isNextArrowDisabled = true;
          }
        }
        if (this.isPrev){
          this.currentSlide--;
          this.owlElement.previous([200]);      
          if (this.currentSlide == 0){
            this.isPrevArrowDisabled = true;
          }
        }
      }
    });
  }
  onReadMore(opprotunity, length, index){
    if (opprotunity.read_text[index] == "Read More"){
      opprotunity.area_focus_length[index] = length;
      opprotunity.read_text[index] = "Read Less";
    }else{
      opprotunity.area_focus_length[index] = 1;
      opprotunity.read_text[index] = "Read More";
    }
  }
  ngOnDestroy(){
    this.opSubscription.unsubscribe();
  }
  getRandomRolor() {
    var letters = '012345'.split('');
    var color = '#';        
    color += letters[Math.round(Math.random() * 5)];
    letters = '0123456789ABCDEF'.split('');
    for (var i = 0; i < 5; i++) {
        color += letters[Math.round(Math.random() * 15)];
    }
    return color;
  } 
  givePositiveFeedback(opportunity,outerIndex, type){
    let category = opportunity.category;
    const userInfo: any = JSON.parse(localStorage.getItem("==0"));
    const sdata = new FormData(); 
    sdata.append("fid", opportunity.fid); 
    sdata.append("theme", category); 
    sdata.append("email_id", userInfo.email); 
    sdata.append("valid", type); 
    sdata.append("account_id", this.accountId)
    
    this.v3propensityService.opportunitiesAreasFeedBack(sdata).subscribe(
      (res:any)=>{
        if (res['status'] == 200){
          this.opportunitiesAreaData[outerIndex].liked = true;
          this.opportunitiesAreaData[outerIndex].like_count += 1;
          this.opportunitiesAreaData[outerIndex].feedback_given = true;
        }
      },
      (error:any)=>{
        console.log('Err:',error);
      }
    );
  }
  
}
