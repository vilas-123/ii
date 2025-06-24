import { Component, OnInit } from '@angular/core';
import { Subscription } from 'rxjs';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { ModalService } from '../../../shared/services/modal-service/modal.service';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { CustomerInterfaceService } from '../../services/customer-interface.service';
import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';

@Component({
  selector: 'app-customer-interface',
  templateUrl: './customer-interface.component.html',
  styleUrls: ['./customer-interface.component.css']
})
export class CustomerInterfaceComponent implements OnInit {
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
  uiTrackingInfo:any = {}
  mobileView: boolean = false;

  constructor(private customerInterfaceService: CustomerInterfaceService,public common : CommonServiceService, private router: Router, private modalService: ModalService, private route: ActivatedRoute, public breakpointObserver: BreakpointObserver) { }

  ngOnInit() {
    this.starpath = 'assets/images/star-icon.png';
    this.filtericon = 'assets/images/filter-icon.svg';
    this.breakpointObserver
    .observe(['(min-width: 769px)'])
    .subscribe((state: BreakpointState) => {
      if (state.matches) {
        this.mobileView = false;
      } else {
        this.mobileView = true;
      }
    });
    this.getCustomerRefsData();
  }

  
  getCustomerRefsData(filters= <any>{}, clearFlag = false, paginationCall= false){
    let sendData = {};    
    sendData['filters'] = this.selectedFilters;
    sendData['offset'] = this.recordOffset;
    this.customerInterfaceService.sendCustomerReferenceRequest(sendData);
    this.emptyData();

    this.getDataSubscription = this.customerInterfaceService.getCustomerReferenceResponse().subscribe(
      (msg: any)  => {
        console.log("customer Interface data", msg);
        if(!this.common.isEmpty(msg)){
          this.customerReferenceData = msg;//get data
          this.showCustomerLoader = false;
          this.showTableLoader = false;
        } //END OF Empyt msg DATA     

        if(msg && msg.customer_reference_dashboard && msg.customer_reference_dashboard.filter_section){
          this.filterSection = Object.assign([], this.customerReferenceData.customer_reference_dashboard.filter_section);
          //console.log("Customer FilterSection=======>",this.filterSection);
        }

        if(!this.common.isEmpty(this.customerReferenceData) && !this.common.isEmpty(this.customerReferenceData.customer_reference_dashboard.filters)){
          //console.log(" INSIDE FILTERS DATA==========>",this.customerReferenceData.customer_reference_dashboard.filters);
          this.createFilters(this.customerReferenceData.customer_reference_dashboard.filters, this.customerReferenceData.customer_reference_dashboard.selected_filters);
        }

        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.customer_reference_dashboard) && !this.common.isEmpty(msg.customer_reference_dashboard.counts)){
          this.displayCountArray = this.customerReferenceData.customer_reference_dashboard.counts;
        }
        //data for accounts table for modal
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.customer_reference_dashboard) && !this.common.isEmpty(msg.customer_reference_dashboard.table_view) && !this.common.isEmpty(msg.customer_reference_dashboard.table_view.ref_list)){
          
          this.tableHeader = "Customer Reference List";
          this.showDownload = true;
          this.showExpand = true;
          this.showRefsListTable = true;
          this.showTableLoader = false;

          this.refsListData = [];
          this.headings = Object.keys(this.customerReferenceData.customer_reference_dashboard.table_view.ref_list[0]);          
          this.topHeadings = this.customerReferenceData.customer_reference_dashboard.table_view.top_columns;
          this.refsListData = this.customerReferenceData.customer_reference_dashboard.table_view.ref_list;
          //create pagination
          this.recordCount = this.customerReferenceData.customer_reference_dashboard.table_view.total_count;
          this.recordLimit = this.customerReferenceData.customer_reference_dashboard.table_view.limit;
          this.createPagination();

        } else {
          this.showRefsListTable = false;
        }
        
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
  
        if(!this.customerReferenceData.customer_reference_dashboard.hasOwnProperty('account_insights')){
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
    if(!this.common.isEmpty(this.customerReferenceData.customer_reference_dashboard.filters)) {
      let allFilters = this.customerReferenceData.customer_reference_dashboard.filters;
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

    let sendData = {};    
    sendData['filters'] = this.selectedFilters;
    sendData['offset'] = this.recordOffset;
    sendData['export'] = true;

    let newSelectedFilets = Object.assign(this.selectedFilters, this.selectedButtons);     
    this.customerInterfaceService.sendCustomerReferenceRequest(sendData);    

    if(this.getExcelSubscription){
      this.getExcelSubscription.unsubscribe();
    }

    this.getExcelSubscription = this.customerInterfaceService.getCustomerReferenceResponse().subscribe(
        (msg: any)  => {
          if(!this.common.isEmpty(msg)){
            this.common.accountsTableLoader = false;            
            this.exportLoaderText = "";
             if(msg && msg.customer_reference_dashboard && msg.customer_reference_dashboard.excel_path){
               this.file_link = msg.customer_reference_dashboard.excel_path;
               window.open(this.file_link, '_blank');
             }

          }
        });
  }

  //clear all elements
  emptyData(){
    console.log("Empty Data function");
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
}
