import { Component, OnInit, Input,SimpleChanges } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';

@Component({
  selector: 'app-business-impacts',
  templateUrl: './business-impacts.component.html',
  styleUrls: ['./business-impacts.component.css']
})
export class BusinessImpactsComponent implements OnInit {
  @Input () businessImpactData:any; 
  subSectionWidgetData:any;
  intialsubSectionWidgetData:any;
  panelOpenState: any = []
  impactCategoryIcon: any = {
    "Internal Processes":"assets/images/v3/impact-internalprocesses.svg",
    "External Factors": "assets/images/v3/impact-externalfactor.svg",
    "HR": "assets/images/v3/impact-humanresources.svg",
    "Management": "assets/images/v3/impact-management.svg",
    "Customer Perspective": "assets/images/v3/impact-customerperspective.svg",     
};
  constructor(private common: CommonServiceService ) {}  
    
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
  }

  ngOnInit() {  
    this.panelOpenState.push({img: "assets/images/v3/customer.svg", title: "Customer Perspective",open: false});
    this.panelOpenState.push({img: "assets/images/v3/organisation.svg", title: "Organization Perspective",open: false});
  }

  ngOnChanges(changes: SimpleChanges){
    //console.log('opSubscription Business Impact Data ===================>', this.businessImpactData); 
    if (!this.common.isEmpty(this.businessImpactData)) {      
      this.intialsubSectionWidgetData = this.businessImpactData['section_data']['sub_section_data']['widgets_data'][0]['widget_data'];
      //console.log('opSubscription Business Impact intialsubSection WidgetData ===================>', this.intialsubSectionWidgetData); 
      //To handle toggle functionality added extra status element in sub_category_option
      for(let catcounter=0; catcounter < this.intialsubSectionWidgetData.length; catcounter++) {
        let tempArray = [];        
        for(let subcatcounter=0; subcatcounter < this.intialsubSectionWidgetData[catcounter]["sub_category_options"].length;subcatcounter++) {            
          tempArray.push({
            name:this.intialsubSectionWidgetData[catcounter]["sub_category_options"][subcatcounter],
            status:false
          });
        }
        this.intialsubSectionWidgetData[catcounter]["sub_category_options"] = tempArray;
      }
      // Final Array After processing assigned to Widget data
      this.subSectionWidgetData = this.intialsubSectionWidgetData;
      console.log('opSubscription Business Impact Widget Data ===================>', this.subSectionWidgetData); 
    }
  }

}
