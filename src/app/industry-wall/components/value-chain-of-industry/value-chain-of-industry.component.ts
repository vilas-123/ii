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
  selectedWidgetFilters:any = [];
  reqWidgetFilters:any = [];
  datatosend:any;
  showLoader: boolean = true;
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
      'widget_name':'Valuechain_input',
      'sub_widget_name':'',
      'filters' : this.reqWidgetFilters
    }
  
    //To send Request
    this.industryWallService.requestForAsmiIndustryWallFromUItoDev(this.datatosend);
  }
  ngOnDestroy(): void {
    // console.log('offfffffffffffffffffff');
    if(this.valueChainPageSubscription){
      this.valueChainPageSubscription.unsubscribe();
    }
  }
}
