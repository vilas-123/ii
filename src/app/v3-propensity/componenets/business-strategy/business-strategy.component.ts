import { Component, OnInit, Input,SimpleChanges } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { V3PropensityService } from '../../services/v3-propensity.service';

@Component({
  selector: 'app-business-strategy',
  templateUrl: './business-strategy.component.html',
  styleUrls: ['./business-strategy.component.css']
})
export class BusinessStrategyComponent implements OnInit {
  @Input () businessStrategyData:any; 
  intialsubSectionWidgetData:any =[];
  subSectionWidgetData: any = [];
  panelOpenState: any = [];
  strategyDataNotFound: boolean = false;

  sectionName: any; //prerana 30-10-2020
  subSectionName: any; //prerana 30-10-2020
  widgetName: any; //prerana 30-10-2020
  account_name:any;
  strategyCategoryIcon: any = {
    "Customer Perspective": "assets/images/v3/strategy-customerperspective.svg",     
    "Organizational Perspective":"assets/images/v3/strategy-organisationperspective.svg",
    "Growth Perspective": "assets/images/v3/strategy-growthperspective.svg",
    "Internal Perspective": "assets/images/v3/strategy-internalperspective.svg",    
    "Region": "assets/images/v3/region.svg",   
    "Sustainability": "assets/images/v3/sustainability.svg",
    "Future Outlook/ Vision": "assets/images/v3/binocular-outline.svg"
  };
  strategyCategoryWhiteIcon: any = {
    "Customer Perspective": "assets/images/v3/strategy-customerperspective-white.png",     
    "Organizational Perspective":"assets/images/v3/strategy-organisationperspective-white.png",
    "Growth Perspective": "assets/images/v3/strategy-growthperspective-white.png",
    "Internal Perspective": "assets/images/v3/strategy-internalperspective-white.png",    
    "Region": "assets/images/v3/region.png", 
    "Sustainability": "assets/images/v3/sustainability-white.svg", 
    "Future Outlook/ Vision": "assets/images/v3/binocular-outline-white.svg", 
  };
  constructor(private common: CommonServiceService, private v3propensityService : V3PropensityService ) {}

  //prerana 30-10-2020
  sendTrackData(widget = "", filters=[], onClick=''){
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
        if(widgetdata.category[catcounter].togglestatus){
          let names = [];
          widgetdata.sub_category_options.forEach((e)=>{
            names.push(e.name);
          });
          
          this.sendTrackData(widgetdata.category[0]['name'], names); // prerana 30-10-2020      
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

    this.sendTrackData("", selectedsubOptions) //prerana 30-10-2020
    //console.log("In the Strategy FOR widgetsdata ==========>",widgetdata);   
  }

  ngOnInit() {
    this.panelOpenState.push({img: "assets/images/v3/customer.svg", title: "Customer Perspective",open: false});
    this.panelOpenState.push({img: "assets/images/v3/organisation.svg", title: "Organization Perspective",open: false}) 
  }

  ngOnChanges(changes: SimpleChanges){
    const currentValue = changes['businessStrategyData']['currentValue'];
    const previousValue = changes['businessStrategyData']['previousValue'];
    if ( currentValue !== undefined && previousValue == undefined){
      this.strategyDataNotFound = false;
      if (!this.common.isEmpty(this.businessStrategyData)) {

        //prerana 30-10-2020
        if(this.businessStrategyData.hasOwnProperty('account_name')){
          this.account_name = this.businessStrategyData.account_name;
        }
        this.sectionName = (this.businessStrategyData['section_name']) ? this.businessStrategyData['section_name'] : "";
        this.subSectionName = (this.businessStrategyData['section_data']['sub_section_name']) ? this.businessStrategyData['section_data']['sub_section_name'] : "";
        this.widgetName = (this.businessStrategyData['section_data']['sub_section_data']['widgets_name'][0]) ? this.businessStrategyData['section_data']['sub_section_data']['widgets_name'][0]['widget_name'] : "";

        if(!this.common.isEmpty(this.businessStrategyData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'])) {          
          this.intialsubSectionWidgetData = this.businessStrategyData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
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
        
          // Final Array After processing assigned to Widget data
          this.subSectionWidgetData = this.intialsubSectionWidgetData;
          console.log('opSubscription Business Strategy Widget Data ===================>', this.subSectionWidgetData); 
          }
      }else{
        this.strategyDataNotFound =true;
        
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
