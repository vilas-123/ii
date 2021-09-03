import { Component, Input, OnInit, SimpleChange } from '@angular/core';
import { Router } from '@angular/router';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { IndustryWallService } from '../../services/industry-wall.service';
declare var $: any;
@Component({
  selector: 'app-value-chain-of-industry',
  templateUrl: './value-chain-of-industry.component.html',
  styleUrls: ['./value-chain-of-industry.component.css']
})
export class ValueChainOfIndustryComponent implements OnInit {
  @Input() industrySectionName:string;
  @Input() topFilterValueChange:string;
  valueChainPageSubscription:Subscription;
  englishIntegers:any = [ "", "one ", "two ", "three ", "four ", "five ", "six ", "seven ", "eight ", "nine ", "ten ", "eleven ", "twelve ", "thirteen ", "fourteen ", "fifteen ", "sixteen ", "seventeen ", "eighteen ", "nineteen "];
  key_stackholder_arr:any = {
    'Customers':'assets/industry-wall/images/key-external/Customers.png',
    'Consumers':'assets/industry-wall/images/key-external/Customers.png',
    'Dealers':'assets/industry-wall/images/key-external/Customers.png',
    'Contract Manufacturers':'assets/industry-wall/images/key-external/Customers.png',
    'Suppliers':'assets/industry-wall/images/key-external/Suppliers.png',
    'Tier 1 Suppliers':'assets/industry-wall/images/key-external/Suppliers.png',
    'Lower Tier Suppliers':'assets/industry-wall/images/key-external/Suppliers.png',
    'Institutes': 'assets/industry-wall/images/key-external/Institutes.png',
    'Research Institutes': 'assets/industry-wall/images/key-external/Institutes.png',
    'Third-party-logistics': 'assets/industry-wall/images/key-external/Third-party-logistics.png',
    'Third-Party Logistics Provider': 'assets/industry-wall/images/key-external/Third-party-logistics.png',
    'Wholesalers': 'assets/industry-wall/images/key-external/Wholesalers.png',
  };
  keyPlayerCarouselOptions = {
    items: 3, 
    dots: false, 
    nav: true, 
    // navText:["<div class='nav-btn prev-slide'></div>","<div class='nav-btn next-slide'></div>"],
    navSpeed: 750,
    margin: 3,
    loop:true,
    autoplaySpeed:1000,
    autoplay:true,
    responsiveClass:true,
    responsive: {
        0: {
          items: 1 
        },
        400: {
          items: 1
        },
        767: {
          items: 2
        },
        1024: {
          items: 3
        }
    },
    onTranslate: () => {
        // console.log()
    }
  };
  keyChallengesCarouselOptions = {
    items: 1, 
    dots: false, 
    nav: true, 
    // navText:["<div class='nav-btn prev-slide'></div>","<div class='nav-btn next-slide'></div>"],
    navSpeed: 750,
    margin: 30,
    loop:false,
    // autoplaySpeed:3000,
    autoplay:false,
    responsiveClass:true,
    responsive: {
        0: {
          items: 1 
        },
        400: {
          items: 1
        },
        767: {
          items: 1
        },
        1024: {
          items: 1
        }
    },
    onTranslate: () => {
        // console.log()
    }
  };
  selectedWidgetFilters:any = [];
  reqWidgetFilters:any = [];
  widgetNameArr:any = [];
  widgetNameArrData:any = {};
  datatosend:any;
  showLoader: boolean = true;
  selectedWidgetTabIndex:number = 0;
  widgetFilter:any = [];
  widget_name = 'Valuechain_input';
  sub_widget_name = '';
  overview_data:any = [];
  key_objective_data:any = [];
  key_technology_data:any = [];
  industry_initiative_data:any = [];
  constructor(
    public industryWallService:IndustryWallService,
    public common: CommonServiceService,
    private router: Router
  ) { }

  ngOnInit() {
    console.log('onnnnnnnnnnnnnnnnnn');
    this.reqWidgetFilters = [{
      'filter_name' : 'Industry',
      'top_filter' : true,
      'widget_filter' : false,
      'sub_widget_filter' : false,
      'filter_values':this.industryWallService.iw_top_selected_filter
    }];
    this.onInitCall();
   }

  // ngOnChanges(changes: SimpleChange){
  //   const currentValue = changes['industrySectionName']['currentValue'];
  //   const previousValue = changes['industrySectionName']['previousValue'];
  //   if (currentValue == 'industry_value_chain'){
  //     this.onInitCall();    
  //   }
  // }
  onInitCall(){
    console.log('value chain first call-----');
    this.setvalueChainCall();
    this.valueChainPageSubscription = this.industryWallService.responseForAsmiIndustryWallFromDevtoUI().subscribe(
      (msg: any)  => {
        var valueChainePageData = msg;
        console.log("Industry wall --- value chain page data :=====> ",msg);
        if(!this.common.isEmpty(valueChainePageData)){
          if(!this.common.isEmpty(valueChainePageData.widgets_data)){
            valueChainePageData.widgets_data.forEach(elv => {
              if(elv.widget_name == 'Valuechain_input'){
                // this.widgetNameArrData = [];
                if(elv.sub_widget_names_datapresent){
                  this.widgetNameArr = elv.sub_widget_names_datapresent;
                  if(elv.sub_widget_name == 'Overview'){
                    this.overview_data = elv.widget_data;
                  }else if(elv.sub_widget_name == 'Key_Challenges_&_Objectives'){
                    this.key_objective_data = elv.widget_data;
                  }else if(elv.sub_widget_name == 'Key_Technology_Trends'){
                    this.key_technology_data = elv.widget_data;
                  }else if(elv.sub_widget_name == 'Industry_Initiatives'){
                    this.industry_initiative_data = elv.widget_data;
                  }
                  // this.widgetNameArrData[elv.sub_widget_name] = elv.widget_data;
                  // console.log('ppppppppppppppppppppppppppppppp'+elv.sub_widget_name,this.widgetNameArrData);
                  this.widgetFilter = elv.filters;
                }
              }
            });
          }
          this.showLoader = false;           
        }else{
          this.showLoader = false;           
        }
      },(error: any) => {
        console.log('API ERROR : ',error); 
        this.showLoader = false;         
      }
    );
  }
  setvalueChainCall(){
    this.datatosend = {
      'job_type':'widget_data_request',
      'widget_name':this.widget_name,
      'sub_widget_name':this.sub_widget_name,
      'filters' : this.reqWidgetFilters
    }
    // if(this.valueChainPageSubscription){ this.valueChainPageSubscription.unsubscribe();    }
    //To send Request
    this.industryWallService.requestForAsmiIndustryWallFromUItoDev(this.datatosend);
  }
  onChangedWidgetFilterValue(event, wideget_filter_v, f_i, w_name){
    this.sub_widget_name = w_name;
    console.log('fffffffffffffffff'+f_i,event);
    if(event){
      this.selectedWidgetFilters[f_i] = event;
      this.reqWidgetFilters = [];
      this.reqWidgetFilters = [{
        'filter_name' : 'Industry',
        'top_filter' : true,
        'widget_filter' : false,
        'sub_widget_filter' : false,
        'filter_values':this.industryWallService.iw_top_selected_filter
      }];
      this.widgetFilter.forEach((elev, k) => {
        if(elev.filter_name != 'Industry' && !this.common.isEmpty(this.selectedWidgetFilters[k])){
          var tmp = {
            'filter_name' : elev.filter_name,
            'top_filter' : false,
            'widget_filter' : false,
            'widget_name' : 'Valuechain_input',
            'sub_widget_filter' : true,
            'sub_widget_name' : w_name,
            'filter_values':this.selectedWidgetFilters[k]
          };
          this.reqWidgetFilters.push(tmp);
        }
      });
      this.setvalueChainCall();
    }
  }
  onChangeWidgetTab(ind, w_name){
    this.selectedWidgetTabIndex = ind;
    this.sub_widget_name = w_name;
    this.selectedWidgetFilters = [];
    this.widgetFilter = [];
    this.showLoader = true;
    this.setvalueChainCall();
  }
  ngOnDestroy(): void {
    // console.log('offfffffffffffffffffff');
    if(this.valueChainPageSubscription){ this.valueChainPageSubscription.unsubscribe();    }
  }
  get_key_stackholder_imgUrl(external_stakeholders_name){
    var tmpStr = external_stakeholders_name.trim();
    if(this.key_stackholder_arr[tmpStr]){
      return this.key_stackholder_arr[tmpStr]
    }else{
      return this.key_stackholder_arr['Customer'];
    }
  }
}
