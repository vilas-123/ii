import { Component, OnInit, Input,SimpleChanges } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { V3PropensityService } from '../../services/v3-propensity.service';

@Component({
  selector: 'app-business-impacts',
  templateUrl: './business-impacts.component.html',
  styleUrls: ['./business-impacts.component.css']
})
export class BusinessImpactsComponent implements OnInit {
  @Input () businessImpactData:any; 
  subSectionWidgetData: any = [];
  intialsubSectionWidgetData:any;
  panelOpenState: any = []
  impactsDataNotFound: boolean = false;

  sectionName: any; //prerana 30-10-2020
  subSectionName: any; //prerana 30-10-2020
  widgetName: any; //prerana 30-10-2020
  account_name:any;

  impactCategoryIcon: any = {
    "Internal Processes":"assets/images/v3/impact-internalprocesses.svg",
    "External Factors": "assets/images/v3/impact-externalfactor.svg",
    "HR": "assets/images/v3/impact-humanresources.svg",
    "Management": "assets/images/v3/impact-management.svg",
    "Customer Perspective": "assets/images/v3/impact-customerperspective.svg",
    "Region": "assets/images/v3/region.svg",       
  };
  impactCategoryWhiteIcon: any = {
    "Internal Processes":"assets/images/v3/impact-internalprocesses-white.png",
    "External Factors": "assets/images/v3/impact-externalfactor-white.png",
    "HR": "assets/images/v3/impact-humanresources-white.png",
    "Management": "assets/images/v3/impact-management-white.png",
    "Customer Perspective": "assets/images/v3/impact-customerperspective-white.png",
    "Region": "assets/images/v3/region.png",    
  };
  constructor(private common: CommonServiceService, private v3propensityService : V3PropensityService ) {}  

  //prerana 30-10-2020
  sendTrackData(widget="", filters=[], onClick=''){
    if(widget)
      this.widgetName = widget;
    let localData = this.common.getLocalData(0);
    this.v3propensityService.sendUserActivity(this.common.accountId, localData['email'], localData['username'], this.sectionName, this.subSectionName, this.widgetName, filters, '', onClick);
  }

  toggleWidgetPanel(widgetdata){ 
    if (!this.common.isEmpty(widgetdata.category)) {      
      // this.setCategoryExpandLess(this.intialsubSectionWidgetData, widgetdata.category[0].name); 
      for(let catcounter=0; catcounter < widgetdata.category.length; catcounter++) {
        widgetdata.category[catcounter].togglestatus = !widgetdata.category[catcounter].togglestatus;

        //prerana 30-10-2020
        if(widgetdata.category[catcounter].togglestatus){
          let names = [];
          widgetdata.sub_category_options.forEach((e)=>{
            names.push(e.name);
          })
          this.sendTrackData(widgetdata.category[0]['name'], names);
        }
      } 
    }   
  }

  // setCategoryExpandLess(categoryData, activeCategory){
  //   if (categoryData.length > 0){
  //     categoryData.forEach(data=>{
  //       data['category'].forEach(category=>{
  //         if (category.name != activeCategory)
  //           category.togglestatus = false;
  //       })
  //     })
  //   }
  // }
    
  applySubCategoryOptionFilter(subcategoryOption, widgetdata) {

    //For All insight data will not appear.
    for (let insightdatainc = 0; insightdatainc < widgetdata.data.length;insightdatainc++){
      widgetdata.data[insightdatainc].hot_insight = false;
    }

    //For Toggling subcategory option data .Collect all selected subcategory
    let selectedsubOptions = [];
    for(let subcatopt = 0;subcatopt< widgetdata.sub_category_options.length;subcatopt++ ){
      if (widgetdata.sub_category_options[subcatopt].name.indexOf(subcategoryOption) !== -1){
        widgetdata.sub_category_options[subcatopt].status = !widgetdata.sub_category_options[subcatopt].status;
      }
      if(widgetdata.sub_category_options[subcatopt].status){
        selectedsubOptions.push(widgetdata.sub_category_options[subcatopt].name);
      }
    }

    //Based on Subcategory insight data will appear on view
    for (let selsuboptcnt=0; selsuboptcnt<selectedsubOptions.length; selsuboptcnt++){  
      for (let datacounter = 0; datacounter < widgetdata.data.length; datacounter++){
        if (widgetdata.data[datacounter].sub_categories.indexOf(selectedsubOptions[selsuboptcnt]) !== -1){          
            widgetdata.data[datacounter].hot_insight = true;
          }
      }       
    }
    //console.log("In the impact filter AFTER FOR widgetsdata ==========>",widgetdata); 
    
    this.sendTrackData("", selectedsubOptions); //prerana 30-10-2020
  }

  ngOnInit() {  
    this.panelOpenState.push({img: "assets/images/v3/customer.svg", title: "Customer Perspective",open: false});
    this.panelOpenState.push({img: "assets/images/v3/organisation.svg", title: "Organization Perspective",open: false});
  }

  ngOnChanges(changes: SimpleChanges){
    //console.log('opSubscription Business Impact Data ===================>', this.businessImpactData); 
    const currentValue = changes['businessImpactData']['currentValue'];
    const previousValue = changes['businessImpactData']['previousValue'];
    if (currentValue !== undefined && previousValue == undefined){ 
      this.impactsDataNotFound = false;
      console.log("inside impacts ",changes);
      if (!this.common.isEmpty(this.businessImpactData)) {

        //prerana 30-10-2020
        if(this.businessImpactData.hasOwnProperty('account_name')){
          this.account_name = this.businessImpactData.account_name;
        }
        this.sectionName = (this.businessImpactData['section_name']) ? this.businessImpactData['section_name'] : "";
        this.subSectionName = (this.businessImpactData['section_data']['sub_section_name']) ? this.businessImpactData['section_data']['sub_section_name'] : "";
        this.widgetName = (this.businessImpactData['section_data']['sub_section_data']['widgets_name'][0]) ? this.businessImpactData['section_data']['sub_section_data']['widgets_name'][0]['widget_name'] : "";

        if(!this.common.isEmpty(this.businessImpactData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'])) {
          this.intialsubSectionWidgetData = this.businessImpactData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
          //console.log('opSubscription Business Impact intialsubSection WidgetData ===================>', this.intialsubSectionWidgetData); 
          //To handle toggle functionality added extra status element in sub_category_option
          for(let catcounter=0; catcounter < this.intialsubSectionWidgetData.length; catcounter++) {
            // To add toggle status along with category name
            let tempcatArray=[]; 
            tempcatArray.push({
              name:this.intialsubSectionWidgetData[catcounter]["category"],
              togglestatus:false
            });
            this.intialsubSectionWidgetData[catcounter]["category"] = tempcatArray;

            // To add all insight show.
            for (let datacounter = 0; datacounter < this.intialsubSectionWidgetData[catcounter]["data"].length; datacounter++){          
            this.intialsubSectionWidgetData[catcounter]["data"][datacounter].hot_insight = true;          
            }

            // To add the status of subcategory status default true.
            let tempArray = [];        
            for(let subcatcounter=0; subcatcounter < this.intialsubSectionWidgetData[catcounter]["sub_category_options"].length;subcatcounter++) {            
              tempArray.push({
                name:this.intialsubSectionWidgetData[catcounter]["sub_category_options"][subcatcounter],
                status:true
              });
            }

            this.intialsubSectionWidgetData[catcounter]["sub_category_options"] = tempArray;
          }
          // Final Array After processing assigned to Widget data
          this.subSectionWidgetData = this.intialsubSectionWidgetData;
          console.log('opSubscription Business Impact Widget Data ===================>', this.subSectionWidgetData);
        } 
      }else{
        this.impactsDataNotFound = true;
      }
    } 
  }
  openMailTo(insightdata){
    var link ="mailto:"+((insightdata.user_email) ? insightdata.user_email : '')+"?subject=Sources requested : "+this.account_name +"&body="+this.sectionName + ' -- '+ this.subSectionName +'%0D%0A%0D%0A'+ insightdata.insight;
    this.sendTrackData('', [] , link );
    const windowRef = window.open(link, '_blank');
    windowRef.focus();
    setTimeout(function(){
      if(!windowRef.document.hasFocus()) {
          windowRef.close();
      }
    }, 500);
  }
}
