import { Component, Input, OnInit, SimpleChange } from '@angular/core';
import { Router } from '@angular/router';
import { Subscription } from 'rxjs';
import { CustomerInterfaceService } from 'src/app/competitor-dashboard/services/customer-interface.service';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { ModalService } from 'src/app/shared/services/modal-service/modal.service';
import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';
import { IndustryWallService } from '../../services/industry-wall.service';
@Component({
  selector: 'app-customer-refernce-industry',
  templateUrl: './customer-refernce-industry.component.html',
  styleUrls: ['./customer-refernce-industry.component.css']
})
export class CustomerRefernceIndustryComponent implements OnInit {
  @Input() industrySectionName:string;
  @Input() topFilterValueChange:string;
  selectedFilters: any = {};
  offset: any = 0;  
  getDataSubscription : Subscription;
  getExcelSubscription : Subscription;
  campaignId: any;  
  filterValueList: any = [];
  filterSection: any = [];  
  isOpen = [];
  openIndex = [];
  filterList: any;
  fitersObj: any;
  section: any = '';
  disableFilters: boolean = false;
  showCustomerLoader = true;
  showMarketingLoader = true;
  customerReferenceData = <any>{};
  oldcustomerReferenceData = <any>{};
  showTableLoader =   true;
  refsListData: any = [];
  headings: any=[];
  staticTableHeadings: any = ['Customer Name','Description','Assets','Region','Product ICP','Industry'];
  topHeadings: any = [];
  recordLimit = 10;
  showRefsListTable = false;
  selectedButtons: any={};
  oldSelectedButtons: any={};
  filtericon:string;
  ratingArr = []; //for export excel
  file_link = "";
  exportLoaderText = "";
  disableDownload = true;
  showClearFilter = false;
  displayCountArray: any = [];
  
  
//classes & data for pagination
  activeClassForPagination = "item active";
  classForPagination = "item";
  paginationArray = [];
  showNumbers = 4;
  pageNumber = 1;
  checkPaginationFlag: String = "";
  disableNextArrow = false;
  disablePrevArrow = false;
  recordCount = 0;
  recordOffset = 0;
  stepCount = 0;
  sendBack = false;


  //variables for steps
  disableNext = false;
  sendInitCall = true;
  tableHeader = "";
  showDownload = false; //show download icon for table
  showExpand = false; //show expand icon for table
  starpath: any;
  insights = [];
  uiTrackingClickLinkAndContact:boolean =  false;
  uiTrackingInfo:any = {};
  mobileView: boolean = false;
  constructor(
    private customerInterfaceService: CustomerInterfaceService,
    public industryWallService: IndustryWallService,
    public common : CommonServiceService, 
    private router: Router, 
    private modalService: ModalService,
    public breakpointObserver: BreakpointObserver
  ) { }
  ngOnInit(){}
  onInitCall() {
    console.log('onInit industry customer reference');
    this.starpath = 'assets/images/star-icon.png';
    this.filtericon = 'assets/images/filter-icon.svg';
    this.breakpointObserver.observe(['(min-width: 769px)']).subscribe((state: BreakpointState) => {
      if (state.matches) {
        this.mobileView = false;
      } else {
        this.mobileView = true;
      }
    });
    this.getCustomerRefsData();
  }
  ngOnChanges(changes: SimpleChange){
    if (changes.hasOwnProperty('industrySectionName')){
      const currentValue_industrySectionName = changes['industrySectionName']['currentValue'];
      if(currentValue_industrySectionName == 'industry_customer_reference'){
        this.showTableLoader = true;
        this.onInitCall();    
      }
    }else if (changes.hasOwnProperty('topFilterValueChange')){
      const currentValue_topFilterValueChange = changes['topFilterValueChange']['currentValue'];
      if(currentValue_topFilterValueChange){
        this.showTableLoader = true;
        this.getCustomerRefsData();  
      }
    }
  }
  getCustomerRefsData(filters= <any>{}, clearFlag = false, paginationCall= false){
    let sendData = {
      'job_type':'widget_data_request',
      'widget_name':'Customer_Ref',
      'sub_widget_name':'',
      'filters' : [{
        'filter_name' : 'Industry',
        'top_filter' : true,
        'widget_filter' : false,
        'sub_widget_filter' : false,
        'filter_values':this.industryWallService.iw_top_selected_filter
      }]
    };
    // ,
    //   {
    //     'filter_name' : 'Customer Reference',
    //     'top_filter' : false,
    //     'widget_filter' : true,
    //     'sub_widget_filter' : false,
    //     'filter_values':this.selectedFilters
    //   }
    if(this.selectedFilters){
      for (var k in this.selectedFilters) {
        if (this.selectedFilters.hasOwnProperty(k)) {
          if(k != 'Industry'){
            var temp = {
               'filter_name' : k,
               'top_filter' : false,
               'widget_filter' : true,
               'widget_name' : 'Customer_Ref',
               'sub_widget_filter' : false,
               'filter_values':this.selectedFilters[k]
             }
             sendData.filters.push(temp);
          }
        }
      }
    }
    // console.log('lllllllllllllll',sendData);
    // sendData['filters'] = this.selectedFilters;
    sendData['offset'] = this.recordOffset;
    this.industryWallService.requestForAsmiIndustryWallFromUItoDev(sendData);
    this.emptyData();

    this.getDataSubscription = this.industryWallService.responseForAsmiIndustryWallFromDevtoUI().subscribe(
      (msg: any)  => {
        // console.log("customer Interface response==>", msg);
        if(!this.common.isEmpty(msg)){
          if(!this.common.isEmpty(msg.widgets_data)){
            if(msg.widgets_data[0]['widget_name'] == 'Customer_Ref')
            {
              this.customerReferenceData = msg.widgets_data[0]['widget_data'];
              // this.customerReferenceData = msg;//get data
              this.showCustomerLoader = false;
              this.showTableLoader = false;
              if(this.customerReferenceData && this.customerReferenceData.filter_section){
                this.filterSection = Object.assign([], this.customerReferenceData.filter_section);
                //console.log("Customer FilterSection=======>",this.filterSection);
              }
      
              if(!this.common.isEmpty(this.customerReferenceData) && !this.common.isEmpty(this.customerReferenceData.filters) && !this.common.isEmpty(this.customerReferenceData.selected_filters)){
                //console.log(" INSIDE FILTERS DATA==========>",this.customerReferenceData.filters);
                this.createFilters(this.customerReferenceData.filters, this.customerReferenceData.selected_filters);
              }
      
              if(!this.common.isEmpty(this.customerReferenceData) && !this.common.isEmpty(this.customerReferenceData.counts)){
                this.displayCountArray = this.customerReferenceData.counts;
              }
              //data for accounts table for modal
              if(!this.common.isEmpty(this.customerReferenceData) && !this.common.isEmpty(this.customerReferenceData.table_view) && !this.common.isEmpty(this.customerReferenceData.table_view.ref_list)){
                
                this.tableHeader = "Customer Reference List";
                this.showDownload = true;
                this.showExpand = true;
                this.showRefsListTable = true;
                this.showTableLoader = false;
      
                this.refsListData = [];
                this.headings = Object.keys(this.customerReferenceData.table_view.ref_list[0]);          
                this.topHeadings = this.customerReferenceData.table_view.top_columns;
                this.refsListData = this.customerReferenceData.table_view.ref_list;
                //create pagination
                this.recordCount = this.customerReferenceData.table_view.total_count;
                this.recordLimit = this.customerReferenceData.table_view.limit;
                this.createPagination();
      
              } else {
                this.showRefsListTable = false;
              }
            }
          }
        } //END OF Empyt msg DATA     
        
      });
  }
  //when filter value changed
  changedMainValue(value, filterValue, i, parentIndex) {
    this.oldcustomerReferenceData = Object.assign({}, this.customerReferenceData);
    if(this.section != "campaigns" || (this.section == "campaigns" && !this.common.isEmpty(value))){
      this.disableNext = false;
    } else if(this.section == "campaigns" && this.common.isEmpty(value)){
      this.disableNext = true;
    }
  
    if(this.section != "campaigns"){
  
        if(this.openIndex.indexOf(parentIndex) == -1){
          this.openIndex.push(parentIndex);
        }
        //for disable exxport excel link
        this.ratingArr = [];
        this.disableDownload = true;
  
        // console.log("changed value", value, filterValue, i, this.filterValueList);
        this.filterValueList[i]= value;
  
        this.setFilterValues();
  
        if(!this.customerReferenceData.hasOwnProperty('account_insights')){
          this.showData();
        }
  
        this.showHideClearFilters();
  
        if(this.section != "tactics"){  
          this.showTableLoader = true;
          //this.showTacticLoader = true;  
          //reset offset value
          this.resetPagination();
  
          this.getCustomerRefsData(this.selectedFilters);
        } else {
          //this.showTacticLoader = false;
        }
      }
  }

  showData(){    
    this.showRefsListTable = true;    
  }
   //pagination
  resetPagination(){
    this.recordOffset = 0;
    this.pageNumber = 1;
    this.paginationArray = [];
  }

   //change page number
  changePage(item,index){
    this.showTableLoader = true;

    index=parseInt(index);
    if(!this.common.isEmpty(this.paginationArray)){
      for(let i=0; i< this.paginationArray.length; i++){
        if(i == index){
          this.paginationArray[i]['class'] = this.activeClassForPagination;
        } else {
          this.paginationArray[i]['class'] = this.classForPagination;
        }
      }
    }

    this.pageNumber = item.name;
    this.recordOffset = (this.pageNumber == 1) ? 0 : this.pageNumber -1;    
    this.getCustomerRefsData(this.selectedFilters, false, true);
  }

  //set previous next
  setPagination(flag){
    this.showTableLoader = true;
    this.checkPaginationFlag = flag;
    this.pageNumber = this.setPaginationSpan();

    if(flag == "prev"){
      this.recordOffset = (this.paginationArray[0].name - 2);
    } else {
      this.recordOffset = (this.pageNumber == 1) ? 0 : (this.pageNumber -1 );
    }
    // this.getAccountsData();
    this.getCustomerRefsData(this.selectedFilters, false, true);    
  }

  setPaginationSpan(){

    let last_item = 1;
    if(this.checkPaginationFlag != "prev" && this.checkPaginationFlag != "next"){
      return this.paginationArray[0] ? this.paginationArray[0].name : 1;
    }

    if(!this.common.isEmpty(this.paginationArray)){
      if(this.checkPaginationFlag == "next"){
        last_item = this.paginationArray[this.paginationArray.length - 1].name + 1;

      } else{
        last_item = this.paginationArray[0].name;

        if(last_item > this.showNumbers){
           last_item = last_item - this.showNumbers;
        } else {

        }
      }
    }
    return last_item;
  }

  //click on next button
  goNext(){

    this.common.currentCampaignId = this.campaignId;

    this.showMarketingLoader = true;
    //this.showTacticLoader = true;
    this.showTableLoader = true;
    this.sendBack = false;
    this.sendInitCall = true;

    // if(!this.isCampaignDataPresent && !this.flowKeyFrom){
    //   this.stepCount += 2;
    // } else {
    //   this.stepCount += 1;
    // }

    this.updateSection('next');

    this.showData();
    this.getCustomerRefsData(this.selectedFilters);
    


    this.showClearFilter = false;
    this.oldcustomerReferenceData = Object.assign({}, this.customerReferenceData);
  }

  //click on next button
  goBack(){
    this.ratingArr = [];
    //this.selectedCampaignNames = {};
    
    this.disableFilters = false;
    // if(this.section != "tactics"){
    //   this.disableNext = false;
    // }

    this.showCustomerLoader = true;
    //this.showTacticLoader = true;
    this.showTableLoader = true;

    

    this.updateSection('back');
    this.showData();
    this.sendBack = true;
    this.getCustomerRefsData(this.selectedFilters);    
    this.oldcustomerReferenceData = Object.assign({}, this.customerReferenceData);

  }

  updateSection(type){
    this.insights = [];   
    this.tableHeader = "";    
    //clear all filters
    if(["tactics", "campaigns"].indexOf(this.section) == -1 || type == 'back'){
      this.filterSection = [];
      this.selectedButtons={};
      this.selectedFilters={};
      this.filterValueList = [];
    }

    
      this.section = "contacts";
      this.resetPagination();
      this.customerReferenceData = [];
      this.headings = [];
  }

  createPagination(){
    let last_item = this.setPaginationSpan();
    this.paginationArray = [];
    // this.checkPaginationFlag = "";

    if(this.recordCount){
      let j=last_item;
      for(let i=0; ((i< Math.ceil(this.recordCount/this.recordLimit)) && j <= Math.ceil(this.recordCount/this.recordLimit)); i++){
        if(i == 0 || (i% this.showNumbers != 0) ){
          let obj = {"name": j};
          if(j == this.pageNumber && (this.checkPaginationFlag == "" || this.checkPaginationFlag == "next")){
            obj['class'] = this.activeClassForPagination;
          } else {
            obj['class'] = this.classForPagination;
          }

          this.paginationArray.push(obj);
          j++;
        } else {
          break;
        }

      }

      //add active for last page when click on prev button
      if(this.checkPaginationFlag == "prev"){
        this.paginationArray[this.paginationArray.length - 1].class = this.activeClassForPagination;
      }

      //disable next arrow key
      if(j > Math.ceil(this.recordCount/this.recordLimit)){
        this.disableNextArrow = true;
      } else {
        this.disableNextArrow = false;
      }

      //disable previous arrow key
      if(j <= (this.showNumbers + 1)){
        this.disablePrevArrow = true;
      } else {
        this.disablePrevArrow = false;
      }
    }
    this.checkPaginationFlag = "";
  }

  setSelectedFilters(){
    let index = 0;
    this.filterList.forEach(element =>{
      if(this.common.isEmpty(this.selectedFilters[element])){
        this.selectedFilters[element] = (this.section == "tactics") ? "" : [];
      }
      this.selectedFilters[element] = this.filterValueList[index];
      index++;
    });
  }

  setFilterValues(){
    this.selectedFilters = {};
    if(!this.common.isEmpty(this.customerReferenceData.filters)) {
      let allFilters = this.customerReferenceData.filters;
      let index = 0;
      for(let key in allFilters){
        if(!this.common.isEmpty(this.filterValueList[index])){

          if((typeof this.filterValueList).toString() == "array"){
            this.filterValueList[index].forEach(variable => {
                if(this.common.isEmpty(this.selectedFilters[key])){
                  this.selectedFilters[key] = [];
                }
                this.selectedFilters[key].push(variable);
            });
          } else {
            if(this.common.isEmpty(this.selectedFilters[key])){
              this.selectedFilters[key] = "";
            }
            this.selectedFilters[key] = this.filterValueList[index];
          }

        } else {
          //pushed all by default for filter value
          if(this.common.isEmpty(this.filterValueList[index])){
            this.filterValueList[index] = (this.section == "tactics") ? "" : [];
          }

        }
        index++;
      }
    }
  }

   //show or hide clear filters button
  showHideClearFilters(){
    let totalFilters = 0;
    for(let key in this.selectedButtons){
      if(this.selectedButtons[key] != ""){
        totalFilters++;
      }
    }

    this.filterValueList.forEach(element=>{
        if(!this.common.isEmpty(element) && element.length){
          totalFilters++;
        }
    });

    this.showClearFilter = (totalFilters) ? true : false;
  }

  //create filters
  createFilters(data, selectedF){ 
    let filters = [];
    let cnt = 0;

    for(let subrow in data) {      
        filters.push(subrow);
    }

    if(!this.common.isEmpty(this.filterSection)){
      this.filterSection.forEach((element, i)=>{
        this.isOpen[i] = (this.openIndex.indexOf(i) != -1) ? true : false;
      })
    }

    // this.openIndex = [];
    
    this.filterList = Object.assign([], filters);    
    this.fitersObj = data;    
    if(!this.common.isEmpty(selectedF)){
      for(let subrow in selectedF) {
          let value = selectedF[subrow];
          let index = this.filterList.indexOf(subrow);
          if(index !== -1 && !this.common.isEmpty(value)){
            if(!this.showClearFilter){
              this.showClearFilter = true;
            }
            this.filterValueList[index] = value;            
            // this.disableFilters = false;
          } else {
            //if no one selected filter for dropdown then push by default 'all'
            if(this.section == "campaigns"){
              this.disableFilters = false;
            }

            if(data[this.filterList[index]]) {
              if(this.common.isEmpty(this.filterValueList[index])){
                this.filterValueList[index] = (this.section == "tactics") ? "" : [];
              }
            }
          }
      }
    } else {

      //set all for filters
      if(!this.common.isEmpty(data)){
        for(let i=0; i< this.filterList.length; i++){
          if(this.common.isEmpty(this.filterValueList[i])){
            this.filterValueList[i] = (this.section == "tactics") ? "" : [];
          }
        }
      }
    }
  }
  
  //clear filters
  clearFilters(){

    //for disable exxport excel link
    this.ratingArr = [];
    this.disableDownload = true;

    // this.showChart = true;   
    this.showData();
    

    //get filter keys
    let keys = Object.keys(this.selectedFilters);

    this.selectedFilters = {};
    this.filterValueList = (this.section == "tactics") ? [""] : [];    
    this.showClearFilter = false;

    if(this.section != "tactics"){

      
      this.showMarketingLoader = false;
      

      this.showTableLoader = true;
     // this.showTacticLoader = true;
      this.getCustomerRefsData(this.selectedFilters, true);
    } else {
      //this.showTacticLoader = false;
    }

  }


  //download excel
  downloadExcel(e){
    this.showTableLoader = true;
    this.common.accountsTableLoader = true;
    this.exportLoaderText = "Generating Excel.....";

    // if(!this.common.isEmpty(this.ratingArr)){
    this.setSelectedFilters();

    let sendData = {
      'job_type':'widget_data_request',
      'widget_name':'Customer_Ref',
      'sub_widget_name':'',
      'filters' : [{
        'filter_name' : 'Industry',
        'top_filter' : true,
        'widget_filter' : false,
        'sub_widget_filter' : false,
        'filter_values':this.industryWallService.iw_top_selected_filter
      }
      // ,{
      //   'filter_name' : 'Customer Reference',
      //   'top_filter' : false,
      //   'widget_filter' : true,
      //   'sub_widget_filter' : false,
      //   'filter_values':this.selectedFilters
      // }
    ]
    };
    if(this.selectedFilters){
      for (var k in this.selectedFilters) {
        if (this.selectedFilters.hasOwnProperty(k)) {
          if(k != 'Industry'){
            var temp = {
               'filter_name' : k,
               'top_filter' : false,
               'widget_filter' : true,
               'widget_name' : 'Customer_Ref',
               'sub_widget_filter' : false,
               'filter_values':this.selectedFilters[k]
             }
             sendData.filters.push(temp);
          }
        }
      }
    }
    // sendData['filters'] = this.selectedFilters;
    sendData['offset'] = this.recordOffset;
    sendData['export'] = true;
    this.industryWallService.requestForAsmiIndustryWallFromUItoDev(sendData);

    // let newSelectedFilets = Object.assign(this.selectedFilters, this.selectedButtons);     
    // this.customerInterfaceService.sendCustomerReferenceRequest(sendData);    

    if(this.getExcelSubscription){
      this.getExcelSubscription.unsubscribe();
    }

    this.getExcelSubscription = this.industryWallService.responseForAsmiIndustryWallFromDevtoUI().subscribe(
        (msg: any)  => {
          // console.log('EXPORT EXcel====================',msg);
          this.common.accountsTableLoader = false;            
          this.exportLoaderText = "";
          if(!this.common.isEmpty(msg)){
            if(!this.common.isEmpty(msg.widgets_data)){
              msg.widgets_data.forEach(elementCR => {
                if(elementCR.widget_name == 'Customer_Ref') {
                  if(elementCR.widget_data && elementCR.widget_data.excel_path){                  
                    this.file_link = elementCR.widget_data.excel_path;
                    window.open(this.file_link, '_blank');                     
                  }
                }
              });
            }
          }
          // if(!this.common.isEmpty(msg)){
            // this.common.accountsTableLoader = false;            
            // this.exportLoaderText = "";
            //  if(msg && msg.customer_reference_dashboard && msg.customer_reference_dashboard.excel_path){
            //    this.file_link = msg.customer_reference_dashboard.excel_path;
            //    window.open(this.file_link, '_blank');
            //  }
          // }
        }, (err:any)=>{ console.log('download failed error:',err); });
  }

  //clear all elements
  emptyData(){
    // console.log("Empty Data function");
  }

  expandView(){
    this.openModal('custom-modal-1');
  }
  openModal(id: string) {
    this.modalService.open(id);
  }
  closeModal(){
    this.modalService.close('custom-modal-1');
  }
  uiTrackingLink(type, columnName, columnVal, trackingInfo){
    //console.log(type,trackingInfo);
    this.uiTrackingClickLinkAndContact = true;
    this.uiTrackingInfo = trackingInfo;
    let sendData = {};    
    sendData['filters'] = this.selectedFilters;
    sendData['offset'] = this.recordOffset;
    sendData['ui_tracking'] = this.uiTrackingClickLinkAndContact; 
    sendData['tracking_data'] = this.uiTrackingInfo;
    if(type == 'link'){
      sendData['link'] = columnVal;
    }else if(type == 'contact'){
      sendData['contact'] = columnVal;
    }
    sendData['column_name'] = columnName;
    this.customerInterfaceService.sendCustomerReferenceRequest(sendData);
    this.uiTrackingClickLinkAndContact = false;
    this.uiTrackingInfo = {};
    //this.emptyData();
  }
  ngOnDestroy(): void {
    // console.log('on destory customer refernce');
    if(this.getDataSubscription){
      this.getDataSubscription.unsubscribe();
    }
    if(this.getExcelSubscription){
      this.getExcelSubscription.unsubscribe();
    }
  }
}
