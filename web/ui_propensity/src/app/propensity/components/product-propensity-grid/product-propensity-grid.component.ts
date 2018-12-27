import { Component, OnInit } from '@angular/core';
import { ScrollToService } from 'ng2-scroll-to-el';
import { ProductPropensityGridService } from '../../services/product-propensity-grid.service';
import { ActivatedRoute, Params } from '@angular/router';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';


@Component({
  selector: 'app-product-propensity-grid',
  templateUrl: './product-propensity-grid.component.html',
  styleUrls: ['./product-propensity-grid.component.css']
})
export class ProductPropensityGridComponent implements OnInit {

  winHT: number;
  winWT: number;
  headerHt: number;
  resultHT: number;
  headSpace: number;
  accId = 0;
  opSubscription : Subscription;
   
  logo: any = '';
  account_name: any = '';
  lob_names: any = [];
  products: any = [];
  productsHasData: boolean = false;
  commonLength:number = 4;
  ppr_count: any = 0; 
  ictData: any;
  opportunityId: any;
  total_ict_expenditure: any;
  showICT: boolean;
  ICThasdata: boolean = true;
  vendorData: any;
  contractsinfoHasData: boolean = false;
  filter:any = 'assets/images/filter.svg';


  SoftwareInstall: boolean = false;
  ICTContracts: boolean = false;
  activeProductCategory:any = "Product-button-list active ui button";
  deactiveProductCategory:any = "Product-button-list unactive ui button";
  selectedOption_venders: any = 'All';
  deactivateCategoryArr:any = [];
  showClearVendor:any = false;
  hidevender:any = true;
  hidecontractict:any = true;
  vendersFiltertArr:any = [];
  productCategaryArr:any = [];
  accountsInfoArr:any = [];
  mainAccountsInfoArr:any = [];
  weeklyHasData: boolean = false;
  marketingHasData: boolean = false;
  marketingData:any = {};
  companiesArr:any = [{"name": "Legend1", "class": this.activeProductCategory}, {"name": "Legend2", "class": this.activeProductCategory}];



  contracts_info_data:any = {};
  contractsKey:any = [];
  contractHeadings: any = {};
  contractRows: any = {};
  contractsKeySelected: any;

  relationshipDataTable = {};
  chartData: any;
  RelationshipHasdata = false;
  chartHasData =false;
  AccountHasData = false;
  commonLoader = true;
  headerDataLoaded: boolean = false;
  ictDataLoaded: boolean = false;
  chartDataLoaded: boolean = false;
  intentChart = {};
  matrixOf: any = {y: 3, x: 3};
  propensityinsights: any = [];
  HeadReq: Subscription;
  ictReq: Subscription;
  charReq: Subscription;
  mqlData:any = {};
  mqlArr: any[];
  mqlloader:boolean = true;
  mqlhasdata:boolean = false;
  constructor( 
      private scrollService: ScrollToService,
      private propensityService:ProductPropensityGridService,
      private route: ActivatedRoute,
      private common : CommonServiceService
      ){ }

  ngOnInit() {  
    // console.log("==========> call");
    

    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }
    this.classAddRemovefun('segment', 'add');
    
    this.route.params.subscribe((params: Params) => {
      if(params['id']){
        this.accId = params['id'];
        let sendquery = {"query": "", "account_id": params['id'],'page':'propensity_page'};
        this.propensityService.sendInit(sendquery);
        //get PropensityData 
        this.HeadReq = this.opSubscription = this.propensityService.getPropensityData().subscribe(
          (msg: any)  => {
            this.commonLoader = false  ;
              console.log('getPropensityData==>',msg);
            if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.propensity_data)) {

              if (!this.common.isEmpty(msg.propensity_data.header_data)) {
                this.headerDataLoaded = true;
                this.AccountHasData = true;
                if(!this.common.isEmpty(msg.propensity_data.header_data.logo_path)){
                  this.logo = msg.propensity_data.header_data.logo_path;
                }
                if(!this.common.isEmpty(msg.propensity_data.header_data.account_name)){
                  this.account_name = msg.propensity_data.header_data.account_name
                }
                if(!this.common.isEmpty(msg.propensity_data.header_data.lob_names)){
                  this.lob_names = msg.propensity_data.header_data.lob_names
                } 
                if(!this.common.isEmpty(msg.propensity_data.header_data.mql_data)){
                  this.products = msg.propensity_data.header_data.mql_data;
                  this.productsHasData = false;
                }else{
                  this.productsHasData = true; 
                }
                if(!this.common.isEmpty(msg.propensity_data.marketing_touch_data)){
                  this.marketingHasData = true;
                  this.marketingData = msg.propensity_data.marketing_touch_data;
                }else{
                  this.marketingHasData = false;
                }
                if(!this.common.isEmpty(msg.propensity_data.header_data.ppr_count)){
                  this.ppr_count = msg.propensity_data.header_data.ppr_count;
                }

                

                // to get vendor_data data
                if (!this.common.isEmpty(msg.propensity_data.vendor_data)) {
                  this.vendorData = msg.propensity_data.vendor_data;
                  this.setVendorData(this.vendorData,false);
                  //show recommendation
                  this.hidevender = false;
                } else {
                  this.hidevender = true
                }
                

                // to get contracts data
                if (!this.common.isEmpty(msg.propensity_data.contracts_info)
                && (!this.common.isEmpty(msg.propensity_data.contracts_info.iot_deployment) || !this.common.isEmpty(msg.propensity_data.contracts_info.contracts)) ) {
                  this.contracts_info_data = msg.propensity_data.contracts_info;
                  this.createContractTable(this.contracts_info_data);
                  this.hidecontractict = false;

                } else {
                  this.hidecontractict = true;
                }
                
                if(!this.hidevender || !this.hidecontractict){
                  this.contractsinfoHasData = true;
                }else{
                  this.contractsinfoHasData = false;
                }
                 // to get products_sold_data
                 if(!this.common.isEmpty(msg.propensity_data.products_sold_data)){
                  this.RelationshipHasdata = true;
                  // debugger;
                  this.relationshipDataTable = msg.propensity_data.products_sold_data;

                  
                 } else {
                  this.RelationshipHasdata = false;
                 }


              }else{
                this.AccountHasData = false;
                this.headerDataLoaded = true;
              }
            }
          });


        //get IctData data
        this.ictReq = this.opSubscription = this.propensityService.getIctData().subscribe(
          (msg: any)  => {
            // console.log('getIctData==>',msg);
            if(!this.common.isEmpty(msg)
                && !this.common.isEmpty(msg.ict_data)
                && !this.common.isEmpty(msg.ict_data.company_data)
                && ( !this.common.isEmpty(msg.ict_data.company_data.byChannel)
                || !this.common.isEmpty(msg.ict_data.company_data.byFunction)
                || !this.common.isEmpty(msg.ict_data.company_data.bySegment))) {
                this.ictDataLoaded = true;
                this.ictData = msg.ict_data;
                this.ictData['opportunity_id'] = this.opportunityId;//set opportunity id for recommendations
                this.total_ict_expenditure = msg.ict_data.widget_data.total_ict_expenditure;
                this.ICThasdata = false;
              } else {
                this.ICThasdata = true
                this.ictDataLoaded = true;
              }
          });

          //get chart data
         this.charReq = this.opSubscription = this.propensityService.getChartData().subscribe(
            (msg: any)  => {
              
                console.log('blended_intent=======>',msg);
              
              // to get Intent chart data
              if (!this.common.isEmpty(msg.blended_intent)
              && ( !this.common.isEmpty(msg.blended_intent.analyst_recommendations)
              || !this.common.isEmpty(msg.blended_intent.intent_data) )) {

                  this.intentChart = msg.blended_intent;
                  this.weeklyHasData = false;

              } else {
                this.weeklyHasData = true;
              }

              if(!this.common.isEmpty(msg.mql_data)){
                this.mqlData = Object.assign({},msg.mql_data);
                this.setMQLData(this.mqlData);
                this.mqlloader = false;
                this.mqlhasdata = false;
              }else {
                this.mqlhasdata = true;
                this.mqlloader = false;
              }
              

              if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.product_propensity_grid)) {
                this.chartHasData = true;
                this.chartDataLoaded = true;
                this.chartData = msg.product_propensity_grid;
                } else {
                this.chartHasData = false; 
                this.chartDataLoaded = true;
              }

              if(!this.common.isEmpty(msg.propensity_grid_matrix)){ 
                // console.log('propensity_grid_matrix',msg.propensity_grid_matrix)
                this.matrixOf = msg.propensity_grid_matrix;
              }

              if(!this.common.isEmpty(msg.propensity_grid_matrix)){ 
                this.propensityinsights = msg.insights;
              }

            });

             // hide loader
            if(this.chartDataLoaded && this.ictDataLoaded && this.headerDataLoaded){
              this.commonLoader = false;
            }else{
              this.commonLoader = true;
            }
       }
    })
  }

  ngOnDestroy()	{

    if (this.HeadReq && this.ictReq && this.charReq) {
      this.HeadReq.unsubscribe();
      this.ictReq.unsubscribe();
      this.charReq.unsubscribe();
    }

  }

  public setMQLData(data){
    this.mqlArr = []
    for (const key in data) {
      if (data.hasOwnProperty(key)) {
        this.mqlArr.push({name: key,vall:data[key]});
      }
    }
    console.log('mqlArr=====>',this.mqlArr);
  }
 
  public createContractTable(object){
    // console.log('contracts_info_data',object);
    for (const key in object) {
      if (object.hasOwnProperty(key) && (key != "analyst_recommendations")) {
        const keyValue = key;
        this.contractsKey.push(keyValue);
        this.contractHeadings[keyValue] = [];
        this.contractHeadings[keyValue] = this.createHeadings(object[key]);
        this.contractRows[keyValue] = [];
        this.contractRows[keyValue] = object[key];
      }
    }
    this.contractsKeySelected = this.contractsKey;
  }



  createHeadings(data) {
    let headings = [];
    if(!this.common.isEmpty(data) && !this.common.isEmpty(data[0])){
      headings = Object.keys(data[0]);
    }
    return headings;
  }
  


  VendorType(e,type) {
    this.expandanim(e,'open','contracts_info_dataTag');
    // console.log('type=========',type);
    if(type === "Software Install"){
      this.ICTContracts = false;
      this.SoftwareInstall = true;
    }
    if(type === "ICT Contracts"){
      this.SoftwareInstall = false;
      this.ICTContracts = true;
    }
  }

  setVendorData(object,flag) {

    this.vendersFiltertArr = ['All'];
    this.productCategaryArr = [];
    this.accountsInfoArr = [];
    for (const key in object) {
      if (!this.common.isEmpty(key) && key != "analyst_recommendations" && key != "default_filter_value") {
        this.vendersFiltertArr.push(key)
        let productTempArr = object[key]['product_categories'];
        let accountsTempArr = object[key]['accounts_info'];
        if(!this.common.isEmpty(productTempArr) && !this.common.isEmpty(accountsTempArr)){
          for (let index = 0; index < productTempArr.length; index++) {
            let obj = {"name": productTempArr[index], "class": this.activeProductCategory}
            this.productCategaryArr.push(obj);
          }
          for (let index = 0; index < accountsTempArr.length; index++) {
            this.accountsInfoArr.push(accountsTempArr[index]);
            this.mainAccountsInfoArr.push(accountsTempArr[index]);
          }
        }
      }
    }

    if(!this.common.isEmpty(object.default_filter_value)  && flag != true ){
      this.selectedOption_venders = object.default_filter_value;
      this.changedvendersValue(this.selectedOption_venders);
    }

  }

  changedvendersValue(e){
    this.selectedOption_venders = e;
    this.changeProductCategaryArr(this.selectedOption_venders);
  }

  changeProductCategaryArr(value){
    this.productCategaryArr = [];
    this.accountsInfoArr = [];
    this.mainAccountsInfoArr = [];
    if(('All' === value)){
      this.setVendorData(this.vendorData,true);
    } else{
      for (const key in this.vendorData) {
        if (!this.common.isEmpty(key) && (key == value)) {
          let productTempArr = this.vendorData[key]['product_categories'];
          let accountsTempArr = this.vendorData[key]['accounts_info'];
          if(!this.common.isEmpty(productTempArr) && !this.common.isEmpty(accountsTempArr)){
              for (let index = 0; index < productTempArr.length; index++) {
                let obj = {"name": productTempArr[index], "class": this.activeProductCategory}
                this.productCategaryArr.push(obj);
              }
              for (let index = 0; index < accountsTempArr.length; index++) {
                this.accountsInfoArr.push(accountsTempArr[index]);
                this.mainAccountsInfoArr.push(accountsTempArr[index]);
              }
          }
        }
      }
    }
  }

  vandarCategaryFilter(item){

    this.accountsInfoArr = [];

    //change class
    item.class = (item.class == this.deactiveProductCategory) ? this.activeProductCategory : this.deactiveProductCategory;

    //add & remove deactivate category from deactivateCategoryArr
    if((item.class == this.deactiveProductCategory) && this.deactivateCategoryArr.indexOf(item.name) == -1){
      this.deactivateCategoryArr.push(item.name);
    } else if((item.class == this.activeProductCategory) && this.deactivateCategoryArr.indexOf(item.name) != -1){
      let elementIndex = this.deactivateCategoryArr.indexOf(item.name);
      this.deactivateCategoryArr.splice(elementIndex, 1);
    }

    //create new accountsInfoArr
    this.mainAccountsInfoArr.forEach(element => {
      let tempArr = element.products_list;

      let productArr = [];
      tempArr.forEach(product => {
        if((item.class == this.activeProductCategory)){

          if(this.deactivateCategoryArr.length == 0){
            productArr.push(product);
          } else if(!this.common.isEmpty(this.deactivateCategoryArr) && (this.deactivateCategoryArr.indexOf(product.category_name) == -1)){
            productArr.push(product);
          }

        } else if((item.class == this.deactiveProductCategory) && (this.deactivateCategoryArr.indexOf(product.category_name) == -1)){
          productArr.push(product);
        }
      });

      if(productArr.length){
        let obj ={};
        obj['vendor_name'] = element.vendor_name;
        obj['products_list'] = productArr;
        this.accountsInfoArr.push(obj);
      }

    });

    if(this.deactivateCategoryArr.length){
      this.showClearVendor = true;
    } else {
      this.showClearVendor = false;
    }

  }

  clearVendorFilters(){

    this.accountsInfoArr = [];

    this.deactivateCategoryArr = [];

    this.productCategaryArr.forEach(element => {
      element.class = this.activeProductCategory;
    });

    //create new accountsInfoArr
    this.mainAccountsInfoArr.forEach(element => {
      let tempArr = element.products_list;

      let productArr = [];
      tempArr.forEach(product => {
            productArr.push(product);

      });

      if(productArr.length){
        let obj ={};
        obj['vendor_name'] = element.vendor_name;
        obj['products_list'] = productArr;
        this.accountsInfoArr.push(obj);
      }

    });

    this.showClearVendor = false;
  }


  public expandanim(expandtag, type, tagName) {

    if (type === 'open') {
      expandtag.id = 'makefull';
      setTimeout(() => {
        expandtag.children[0].firstChild.classList.remove('thumbnailShow');
        expandtag.children[0].firstChild.classList.add('thumbnailHide');
        expandtag.children[0].lastChild.style.display = 'block';
        setTimeout(() => {
          expandtag.children[0].firstChild.style.display = 'none';
        }, 100);
        setTimeout(() => {
          expandtag.children[0].lastChild.classList.remove('slidehide');
          expandtag.children[0].lastChild.classList.add('slideshow');
         }, 300);
         this.scrollToTop(expandtag);
      }, 300);
    }

    if (type === 'close') {
      expandtag.children[0].lastChild.classList.remove('slideshow');
      expandtag.children[0].lastChild.classList.add('slidehide');
      setTimeout(() => {
        expandtag.id = 'custom-padd';
        setTimeout(() => {
          expandtag.children[0].lastChild.style.display = 'none';
          expandtag.children[0].firstChild.classList.remove('thumbnailHide');
          expandtag.children[0].firstChild.classList.add('thumbnailShow');
        }, 300);
        setTimeout(() => {
          expandtag.children[0].firstChild.style.display = 'block';
        }, 100);
      }, 400);
    }
  }

  scrollToTop(element) {
    this.scrollService.scrollTo(element,600,-100);
  }

  classAddRemovefun(classname, type) {
    const animCards = document.getElementsByClassName(classname);
    for (let i = 0; i < animCards.length; i++) {
      if (type === 'add') {
        this.addClass(animCards[i], i, classname);
      }
      if (type === 'remove') {
        this.removeClass(animCards[i], i, classname);
      }
    }
  }

  addClass(el, i, classname) {
    setTimeout (() => {
      if (classname === 'segment') {
        el.classList.add('in');
      }
    }, 60 * i);
  }

  removeClass(el, i, classname) {
    setTimeout (() => {
      if (classname === 'segment') {
        el.classList.remove('in');
      }
    }, 60 * i);
  }

}
