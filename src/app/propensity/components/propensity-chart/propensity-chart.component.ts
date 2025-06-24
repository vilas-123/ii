import { Component, OnInit, Input, SimpleChanges, ViewChild, ElementRef, Output, EventEmitter } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { ProductPropensityGridService } from '../../services/product-propensity-grid.service';
import { IPopup } from 'ng2-semantic-ui';
import { ActivatedRoute, Params } from '@angular/router';
import { OpportunitiesService } from 'src/app/shared/services/opportunities-service/opportunities.service';
import { MarketingService } from '../../../marketing-view/services/marketingService/marketing.service';
import { Subscription } from 'rxjs';
import { V3PropensityService } from 'src/app/v3-propensity/services/v3-propensity.service';

@Component({
  selector: 'app-propensity-chart',
  templateUrl: './propensity-chart.component.html',
  styleUrls: ['./propensity-chart.component.css']
})
export class PropensityChartComponent implements OnInit {

  @Input() chartData;
  @Input() matrixOf;
  @Input() productArr;
  @Input() accId;
  @Input() v3Loading;
  @Output() accountsData = new EventEmitter(); //to show accounts data
  // @Output() disableExcelDownloadLink = new EventEmitter(); //to disable link
  setChartData: any = {};
  showStatusBar = false;
  yAxis = [3,2,1];
  xAxis = [0,1,2,3];
  yAxislenght = 3;
  xAxislenght = 3;
  matrixData = {};
  showYaxisLable: boolean = true;
  showLagend: boolean = false;
  color = ['rgb(225, 252, 231)','rgb(168, 247, 185)','rgb(106, 240, 134)','rgb(48, 234, 80)']
  colorObj = {'1':'#dcde1e','2':'#32c96d','3':'#3f86ed'};
  manageHeight: boolean = false;
  
  Level = 'low';
  MLevel = 'low';

  RComment = '';
  MComment = '';
  addProductComment = '';
  productName = '';
  addnewClick = true;
  hideAddFrom = true;
  hideRemoveFrom = true;
  hideModifyFrom = true;
  chartFlag = "";
  getMarketingSubscription: Subscription;
  checkRatingArr = <any>[];
  checkedBoxArr = <any>[];
  chatBlockStyle = {};
  productData = {};
  filterSub: Subscription;

  sectionName: any; //Prerana 30-10-2020
  subSectionName: any; //Prerana 30-10-2020
  widgetName: any; //Prerana 30-10-2020
  localData: any; //Prerana 30-10-2020

  constructor( private elementRef: ElementRef,
               private common: CommonServiceService,
               private propensityService:ProductPropensityGridService,
               private route: ActivatedRoute,
               private opService: OpportunitiesService,
               private marketingService: MarketingService, private propservice: ProductPropensityGridService, private v3propensityService : V3PropensityService) { }

  ngOnInit() {
    this.localData = this.common.getLocalData(0); // get localstorage data Prerana 30-10-2020
  }

  onClickTd(product){
    this.productData = {};
    let accountData = this.propservice.getAccountData();
    let sendfilterData = { accountId: this.accId, product_name: product, type: 'product content grid' };
    this.propservice.productContentFilterData(sendfilterData);

    if (this.filterSub) {
      this.filterSub.unsubscribe();
    }


    this.filterSub = this.propservice.getProductContentFilterData().subscribe((msg: any) => {
      if (!this.common.isEmpty(msg.product_content)) {
        this.productData = Object.assign({}, msg.product_content);
        this.productData['isPopup'] = true;
      }
    });

  }

  sendTrackStatus(e,tag, word){
    e.stopPropagation();
    this.route.params.subscribe((params: Params) => {
      if(params['id']){
        let data = {};
          data['tabname'] = tag;
          data['page'] = 'propensity_page';
          data['opportunityId'] = "";
          data['accountId'] = params['id'];;
          data['source'] = "web";
          data['emailerId'] = "";
          this.opService.saveTrcking(data)
        }
    })

    //Prerana 30-10-2020
    this.sendTrackData(word);
  }

  //Prerana 30-10-2020
  sendTrackData(word=""){
    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.widgetName, [], "", word);
  }

  productAction(name,comment,Level,type,popup:IPopup){
    if(type == 'Add'){
      this.hideAddFrom = false;
      setTimeout(() => {
        popup.close();
        this.addProductComment = '';
        this.productName = '';
        this.Level = 'low';
        this.hideAddFrom = true;
        this.addnewClick = true;
      }, 4000);
    }

    if (type == 'Remove') {
      this.hideRemoveFrom = false;
      setTimeout(() => {
        popup.close();
        this.hideRemoveFrom = true;
        this.RComment = '';
      }, 4000);
    }

    if (type == 'Modify') {
      this.hideModifyFrom = false;
      setTimeout(() => {
        popup.close();
        this.hideModifyFrom = true;
        this.MComment = '';
      }, 4000);
    }

    let data = {
      'product_name' : name,
      'comment': comment,
      'confidence_level': Level,
      'action': type
    }

     this.propensityService.sentProductFeedBack({'account_id' : this.accId,"product_feedback":data})
    
    //Prerana 30-10-2020
     this.sendTrackData();
  }

  AddNewProduct(){
    this.productName = '';
    this.addnewClick = !this.addnewClick;
  }

  formsubmet(e){
    console.dir(e);
  }
  ngOnChanges(changes: SimpleChanges) {
    this.checkRatingArr = [];
    if (!this.common.isEmpty(this.matrixOf)) {
      for (const key in this.matrixOf) {
        if (this.matrixOf.hasOwnProperty(key)) {
          const element = this.matrixOf[key];
          if(key === 'y'){
            this.yAxis = [];
            this.yAxislenght = element ;
            for (let y = element; y >= 1; y--) {
              this.yAxis.push(y);
            }
          }else if(key === 'x'){
            this.xAxislenght = element;
            this.xAxis = [];
            for (let x = 0; x <= element; x++) {
              this.xAxis.push(x)
            }
          }
        }
      }
    }

    this.setChartData = {};
    this.setChartData = this.chartData;
    console.log('this.chartData input ==',this.chartData);

    // if (!this.common.isEmpty(this.setChartData)) {
      this.chartinIt(this.setChartData);
    // }
      
  }


  createMatrix(matData){
    if(this.yAxislenght != 1){
      this.showYaxisLable =  true;
      this.showLagend = false;
    }else{
      this.showYaxisLable =  false;
      this.showLagend = true;
      if (this.v3Loading)
        this.manageHeight = true;
    }
    for(let i=1; i<=this.yAxislenght; i++ ) {
      matData[i] = {};
      for(let x=0; x<=this.xAxislenght; x++){
        matData[i][x] = [{ product: "", tooltip: [],color:'',v3flag: false}];
      }
    }
    return matData;
  }

  chartinIt(setChartData) {

    console.log("ssss.......", setChartData)

    this.matrixData = {};
    this.showStatusBar = false;
    let matData = {};
    matData = this.createMatrix(matData);
    console.log('matdata ==',matData);
    if (this.v3Loading){
      this.colorObj['0'] = "#a8a7aa";
    }
    
    for (const key in setChartData) {
      if (setChartData.hasOwnProperty(key) && key != 'data_requests' && key != 'flag' && key != 'checkRatingArr' && key != 'subsection' && key != 'section' && key != 'widget') {

        let tooltipData = (!this.common.isEmpty(setChartData[key].tooltip_data)) ? setChartData[key].tooltip_data : [];
        let productName = (setChartData[key].hasOwnProperty('count')) ? setChartData[key]['count'].toString() : key;

        let color = setChartData[key].color;
        if (this.v3Loading){
          if (color == 'red')
            color = '#a8a7aa';
        }
        let v3Flag = setChartData[key].v3Flag ? setChartData[key].v3Flag : false;
        
        if(setChartData[key].hasOwnProperty('box_type') && setChartData[key].hasOwnProperty('box_type')){
          // if (!color)
          color = this.colorObj[setChartData[key]['box_type']];
          //color = this.colorObj['2'];
          this.chatBlockStyle['padding-top'] = '20px';
        }

        matData[parseInt(setChartData[key].icp_rating)][parseInt(setChartData[key].engagment_rating)].push({"product": productName, "tooltip": tooltipData,'color': color, 'v3Flag': v3Flag} );
        this.matrixData = matData;

        if(this.checkedBoxArr.indexOf(parseInt(setChartData[key].icp_rating)) == -1){
          this.checkedBoxArr[parseInt(setChartData[key].icp_rating)] = [];
        }
        this.checkedBoxArr[parseInt(setChartData[key].icp_rating)][parseInt(setChartData[key].engagment_rating)] = false;
      }

      if(setChartData.hasOwnProperty(key) && key == 'flag'){
        this.chartFlag = setChartData[key];
      }

      //Prerana 30-10-2020
      if(setChartData.hasOwnProperty(key) && key == 'section'){
        this.sectionName = setChartData[key];
      }

      //Prerana 30-10-2020
      if(setChartData.hasOwnProperty(key) && key == 'subsection'){
        this.subSectionName = setChartData[key];
      }

      //Prerana 30-10-2020
      if(setChartData.hasOwnProperty(key) && key == 'widget'){
        this.widgetName = setChartData[key];
      }

    }

    // console.log("matrixData11", this.matrixData);

    this.showStatusBar = true;
  }

  sendFilterData(event, icp_rating, engagement_rating){

    event.preventDefault();
    if(this.chartFlag == "marketing_view" && (event.target.className == "count-text" || event.target.className == "count-number")){
      this.checkRatingArr = [];
      this.marketingService.sendInit({"accounts_view": [{ "icp_rating":icp_rating, "engagment_rating":engagement_rating}], "offset": 0, "table_view": true, "asmi_campaign_id": this.common.currentCampaignId});
      this.common.accountsTableLoader = true;
      if(this.getMarketingSubscription){
        this.getMarketingSubscription.unsubscribe();
      }
      // console.log("rrrrr1", this.checkRatingArr);
      this.getMarketingSubscription = this.marketingService.getMarketingViewData().subscribe(
        (msg: any)  => {

          if(!this.common.isEmpty(msg)){
            msg['is_multiple'] = false;
            msg['show_accounts'] = true;
            // msg['checkRatingArr'] = [{ "icp_rating":icp_rating, "engagment_rating":engagement_rating}];
            msg['checkRatingArr'] = [];
            this.common.accountsTableLoader = false;
            this.accountsData.emit(msg);
          }
        });
    }
  }

  sendCheckedDataNew(icp_rating, engagement_rating){
    let newVal = this.checkedBoxArr[icp_rating][engagement_rating];
    this.checkedBoxArr[icp_rating][engagement_rating] = !newVal;
    this.sendCheckedData(icp_rating, engagement_rating);
  }

  sendCheckedData(icp_rating, engagement_rating){
    console.log("iii", icp_rating, engagement_rating);
    // this.checkedBoxArr.push(icp_rating, engagement_rating);
    // event.preventDefault();
    // if((event.target.className != "count-text" && event.target.className != "count-number")){

        // this.disableExcelDownloadLink.emit("true");
        let obj = <any>{};
        obj = { "icp_rating":icp_rating, "engagment_rating":engagement_rating};

        //create checked checkbox array
        let checkedObjIndex = this.checkRatingArr.findIndex(o => (o.icp_rating == icp_rating) && (o.engagment_rating == engagement_rating)); //find index of object in checkRatingArr
        if(checkedObjIndex != -1){
          //if object present in array remove element from array
          this.checkRatingArr.splice(checkedObjIndex, 1);
          this.checkedBoxArr[icp_rating][engagement_rating] = false;
        } else {
          //add elemnet in array
          this.checkRatingArr.push(obj);
          this.checkedBoxArr[icp_rating][engagement_rating] = true;
        }

        // console.log("rrrrr2", this.checkRatingArr);

        let msg = {};
        msg['checkRatingArr'] = this.checkRatingArr;
        this.accountsData.emit(msg);

      // }
  }

}
