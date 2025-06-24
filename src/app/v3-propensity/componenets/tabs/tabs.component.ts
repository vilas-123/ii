import { Component, OnInit, ViewEncapsulation, Inject } from '@angular/core';
// import { DOCUMENT } from '@angular/platform-browser';
import { DOCUMENT } from '@angular/common';
import { ActivatedRoute, NavigationEnd, Router } from '@angular/router';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { stringify } from '@angular/core/src/util';
import { V3PropensityService } from '../../services/v3-propensity.service';

import pptxgen from "pptxgenjs";
import htmlToImage from 'html-to-image';
import { environment } from 'src/environments/environment';
import { HttpClient } from '@angular/common/http';
import { ToastrService } from 'ngx-toastr';
import { map, filter,} from 'rxjs/operators';
import { Subscription } from 'rxjs/Subscription';
import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';
import 'rxjs/add/operator/filter';  
import { MatDialog } from '@angular/material';
import { NewRequestFormComponent } from 'src/app/shared/components/new-request-form/new-request-form.component';
import { LocalStorageService } from '../../services/local-storage.service';

interface LinksType{
  name: string,
  path: string,
  displayName: string
}

@Component({
  selector: 'app-tabs',
  templateUrl: './tabs.component.html',
  styleUrls: ['./tabs.component.css']
})

export class TabsComponent implements OnInit {

  links: LinksType[] = [
    {name:'Home',path:'', displayName:'Home'},
    {name:'Account Engagement', path:'account-engagement', displayName:'Existing Relationship'}, 
    {name:'Account Overview', path: 'account-overview',displayName:'Account Overview'},
    {name:'Business Perspective', path:'business-perspective',displayName:'Business Perspective'},
    {name:'IT Perspective', path:'it-perspective',displayName:'IT Perspective'},
    // {name:'Customer Intent', path:'customer-intent',displayName:'Customer Intent'},
    {name:'Potential Opportunities', path:'potential-opportunities',displayName:'Potential Opportunities'}
    // {name:'Contacts', path:'contacts'}
  ];
  activeLink = this.links[0];
  accountId: any;
  updateAccIdSub: any;
  v3CompanyLogoImgSrc:string = '';
  v3CompanyLogoName:string = '';
  v3CompanyLogoImgSrcFlag = false;
  private _routerSub = Subscription.EMPTY;
  dataPassedFromChild: any;
  dpsubscription: Subscription;
  mobileView: boolean = false;
  constructor(
    @Inject(DOCUMENT) private _document:Document, 
    private router: Router, 
    public common: CommonServiceService,
    private http: HttpClient,
    private toastr: ToastrService,
    private v3PropensityService: V3PropensityService,
    private localStorageService: LocalStorageService,
    public breakpointObserver: BreakpointObserver,
    public dialog: MatDialog) { 
  }

  ngOnInit() {
    this._document.body.classList.add('bodybg-color');
    this.commonLoader = false;
    this.common.propGridMsg = "Fetching latest data for this account. This may take a minute...";
    // Handle code if account id not found
    this.updateAccIdSub = this.v3PropensityService.updateAccId.subscribe(updateAccId=>{
      if (updateAccId){
        setTimeout(() => this.accountId = updateAccId, 0)
      }
    })
    if (this.common.accountId){
      this.accountId = this.common.accountId;
    }
    let currentPath = this.router.url; 
    let pathArr = currentPath.split("/"); 
    console.log('pathArr===>',pathArr[2]);
    if (pathArr[2]){
      this.activeLink = this.links.find((res: LinksType)=> res.path == pathArr[2]);
      if(typeof this.activeLink === 'undefined'){
        //console.log('this.activeLink===>'+pathArr[2],this.activeLink);
        this.activeLink = this.links[0];
        this.accountId = pathArr[2];
      }
    }
    this._routerSub = this.router.events.pipe(filter(event => event instanceof NavigationEnd)).subscribe((event: NavigationEnd) => {
      console.log("Tabbbbbbb router Changes ::::::::"+event.url, event);
      let currentPath = event.url;
      let pathArr = currentPath.split("/"); 
      if (pathArr[2]){
        this.activeLink = this.links.find((res: LinksType)=> res.path == pathArr[2]);
        if(typeof this.activeLink === 'undefined'){
          this.activeLink = this.links[0];
        }
      }
      var newAccountId = pathArr[(pathArr.length - 1)];
      console.log(this.localStorageService.get('account_id') + '<====>'+ newAccountId);
      if(this.localStorageService.get('account_id') != newAccountId){
        this.localStorageService.set('account_id',newAccountId);
        this.localStorageService.remove('tab_home');     
        this.localStorageService.remove('tab_existing_relationship');
        this.localStorageService.remove('tab_account_overview');
        this.localStorageService.remove('tab_business_perspective');
        this.localStorageService.remove('tab_it_perspective');
        this.localStorageService.remove('tab_customer_intent');
        this.localStorageService.remove('tab_potential_opportunities');
        this._document.defaultView.location.reload();
      }
      this.breakpointObserver
      .observe(['(min-width: 769px)'])
      .subscribe((state: BreakpointState) => {
        if (state.matches) {
          this.mobileView = false;
        } else {
          this.mobileView = true;
        }
      });
    });
    setTimeout(() => {
      this.dpsubscription = this.v3PropensityService.v3GetData().subscribe(x => {                  
        this.v3CompanyLogoImgSrcFlag = true;
        this.dataPassedFromChild = x; 
        var tmpD = this.dataPassedFromChild.split('#@@@#');
        this.v3CompanyLogoImgSrc = tmpD[0];
        this.v3CompanyLogoName =  tmpD[1];
        this.links[0]['displayName'] = this.v3CompanyLogoName;
      });
    }, 0);
  }

  getTruncatedDescription(description: string, limit: number): string {
    if (!description) return '';
    const words = description.split(' ');
    if (words.length <= limit) return description;
    //return words.slice(0, limit).join(' ') + '...';
    return words.slice(0, limit).join(' ');
  }
    
  ngAfterViewInit() {
    console.log('TAB on AfterViewInit',this.accountId);
    if(this.accountId){
      this.http.get<any>(environment.api_url+ '/api/get_product_affinity_matrix?account_id='+this.accountId).subscribe(
        (resData:any) => { 
          console.log('product affinity data=====>', resData);
          if(!this.isEmpty(resData.data)){
            if(!this.isEmpty(resData.data.matrix)){
              this.matrixOfV3 = resData.data.matrix;
              this.showAffinityLegendsV3 = (this.matrixOfV3.y == 1) ? false : true;
            }
            
            if (!this.isEmpty(resData.data.grid_data)) {
              this.chartDataV3 = resData.data.grid_data;
              this.chartDataV3['flag'] = "propensity_grid";
              this.all_product_namesV3 = Object.keys(resData.data.grid_data);
              this.productPropensityGridLoaderV3 = false;
            }
          }
        },(error: any) => {
        console.log('API ERROR : ',error);
      });
    } else{
      this.v3PropensityService.updateAccId.subscribe((updateAccId:any) =>{
        if (updateAccId){
          console.log('updateAccId', updateAccId);
          setTimeout(() => {
            this.accountId = updateAccId;          
            if(this.accountId){
              this.http.get<any>(environment.api_url+ '/api/get_product_affinity_matrix?account_id='+this.accountId).subscribe(
                (resData:any) => { 
                  console.log('product affinity data=====>', resData);
                  if(!this.isEmpty(resData.data)){
                    if(!this.isEmpty(resData.data.matrix)){
                      this.matrixOfV3 = resData.data.matrix;
                      this.showAffinityLegendsV3 = (this.matrixOfV3.y == 1) ? false : true;
                    }
                    
                    if (!this.isEmpty(resData.data.grid_data)) {
                      this.chartDataV3 = resData.data.grid_data;
                      this.chartDataV3['flag'] = "propensity_grid";
                      this.all_product_namesV3 = Object.keys(resData.data.grid_data);
                      this.productPropensityGridLoaderV3 = false;
                    }
                  }
                },(error: any) => {
                console.log('API ERROR : ',error);
              });
            }
          }, 0);
        }
      })
    }
  }
  ngOnDestroy() {
    // remove the class form body tag
    this._document.body.classList.remove('bodybg-color');
    this.updateAccIdSub.unsubscribe();
    this._routerSub.unsubscribe();
    this.dpsubscription.unsubscribe();
    this.v3CompanyLogoImgSrcFlag = false;
    this.localStorageService.remove('tab_home');
    this.localStorageService.remove('tab_existing_relationship');
    this.localStorageService.remove('tab_account_overview');
    this.localStorageService.remove('tab_business_perspective');
    this.localStorageService.remove('tab_it_perspective');
    this.localStorageService.remove('tab_customer_intent');
    this.localStorageService.remove('tab_potential_opportunities');
  }
  openNewRequestForm(){

    let localData = this.common.getLocalData(0);
    this.v3PropensityService.sendUserActivity(this.common.accountId, localData['email'], localData['username'], "Home", "", "New Request");

    var userEmailId:any = '';
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      userEmailId = userData.email;
    }
    const dialogRef = this.dialog.open(NewRequestFormComponent, {
      width: '600px',
      disableClose: true,
      data: {
        accountId: this.accountId,
        accountName: this.v3CompanyLogoName,
        reuesterEmailId: userEmailId
      }
    });

    // dialogRef.afterClosed().subscribe(result => {
    //   console.log('NewRequestFormComponent The dialog was closed',result);
    // });
  }
  onActivate(componentReference) {
    if(componentReference.hasOwnProperty('insightReportItem')){
      console.log('componentReference===>', componentReference);
      componentReference.insightReportItem.subscribe((data) => {
        console.log('call from child',data);
        if(data.key == 'callInsightReportGerenationFunc'){
          this.insightPptGeneration();
        }
      });
    }
  }
  // PPT Report Code STRAT
  commonLoader = true;
  adpReportName = "Account Planning Insights";
  adpAccountName = '';
  showGenerateAdpReport:boolean = true;
  insightReportAccountName = '';
  showGenerateInsightReport: boolean = true;
  chartDataV3: any;
  matrixOfV3: any = { y: 3, x: 3 };
  productPropensityGridLoaderV3: boolean = true;
  showAffinityLegendsV3 = true;
  productGridCategoriesV3 = [{'cat': 'Possibility of a new opportunity', 'class':'possibility-of-opportunity'} , {'cat': 'Possibility to churn competition', 'class': 'possibility-of-competition'}, {'cat': 'Possibility of upsell', 'class': 'possibility-of-upsell'},{'cat': 'Identified Opportunity', 'class':'opportunity_flag'}];
  all_product_namesV3 = [];
  pptGeneration(event){
    
    let localData = this.common.getLocalData(0);
    this.v3PropensityService.sendUserActivity(this.common.accountId, localData['email'], localData['username'], "Home", "", "Account Planning Insights");

    var __this = this;
    __this.commonLoader = true;
    var orignalMsg = this.common.propGridMsg;
    this.common.propGridMsg = "Generating Account Planning Insights...This may take a minute...!";
    var accountId = this.accountId;
    console.log('accountId', accountId);
    this.http.get<any>(environment.api_url+ '/api/get_adp_report_data?account_id='+accountId).subscribe(
      (resData:any) => { 
        console.log('PPT Generation Started - ADP data=====>', resData);
        if(resData.status == 200){
          var pptData = resData.data
          var setFontStyle = 'Trebuchet MS';
          var tblGrayBg = '404040';
          var slideHeaderTitleClr = '1267b5';//'002db3';//pptx.SchemeColor.accent1
          var pptx = new pptxgen();
          pptx.layout = 'LAYOUT_WIDE';

          if(!this.isEmpty(pptData)){
            for (let index = 0; index < pptData.length; index++) {
              const element = pptData[index];
              console.log('element==>', element);
              if(element.page == 1) {
                this.ppt_1_slide(pptx,slideHeaderTitleClr,setFontStyle,element);
              } else if(element.page == 2){
                this.ppt_2_slide(pptx,slideHeaderTitleClr,setFontStyle,tblGrayBg,element);
              } else if(element.page == 3) {
                this.ppt_3_slide(pptx,slideHeaderTitleClr,setFontStyle,tblGrayBg, element);      
              } else if(element.page == 4) {
                this.ppt_4_slide(pptx,slideHeaderTitleClr,setFontStyle,tblGrayBg, element);
              } else if(element.page == 5) {
                this.ppt_5_slide(pptx,slideHeaderTitleClr,setFontStyle)
              } else if(element.page == 6) {
                this.ppt_6_slide(pptx,slideHeaderTitleClr,setFontStyle, element);
              } else if(element.page == 7) {
                this.ppt_7_slide(pptx,slideHeaderTitleClr,setFontStyle, element);
              } else if(element.page == 8) {
                this.ppt_8_slide(pptx,slideHeaderTitleClr,setFontStyle, element);
              } else if(element.page == 9) {
                this.ppt_9_slide(pptx,slideHeaderTitleClr,setFontStyle, element);
              } else if(element.page == 10) {
                this.ppt_10_slide(pptx,slideHeaderTitleClr,setFontStyle, element);
              } else if(element.page == 11) {
                this.ppt_11_slide(pptx,slideHeaderTitleClr,setFontStyle, element);
              } else if(element.page == 12) {
                this.ppt_12_slide(pptx,slideHeaderTitleClr,setFontStyle, element);
              } else if(element.page == 13) {
                this.ppt_13_slide(pptx,slideHeaderTitleClr,setFontStyle, element);
              } else if(element.page == 14) {
                this.ppt_14_slide(pptx,slideHeaderTitleClr,setFontStyle, element);
              } 
            }
          }          
          this.ppt_15_slide(pptx,slideHeaderTitleClr,setFontStyle);
          var newFileName = this.adpReportName.replace(/[^a-z0-9\s]/gi, '').replace(/[_\s]/g, '-') +".pptx";
          pptx.writeFile(newFileName)
            .then(function(fileName){ 
              console.log('Saved! File Name: '+fileName);
              __this.commonLoader = false;
              __this.common.propGridMsg = orignalMsg;
              __this.toastr.success('', 'Account Planning Insights generated successfully!');
            })
            .catch((err:any) =>  {
              console.log("ERROR : ",err);
              __this.commonLoader = false;
              __this.common.propGridMsg = orignalMsg;
              //alert('Something went wrong...Please try again later!');
              __this.toastr.error('', 'Something went wrong...Please try again later !');
            });      
        } else {
          //alert('Something went wrong...Please try again later!');
          __this.commonLoader = false;
          __this.common.propGridMsg = orignalMsg;
          __this.toastr.error('', 'Something went wrong...Please try again later !');
        }
    },(error: any) => {
      console.log('API ERROR : ',error);
      __this.commonLoader = false;
      __this.common.propGridMsg = orignalMsg;
      //alert('Something went wrong...Please try again later!');
      __this.toastr.error('', 'Something went wrong...Please try again later !');
      return false;
    });
    
  }

  ppt_1_slide(pptx,slideHeaderTitleClr,setFontStyle, resData){
    this.adpReportName = resData.data.account_name + ' Account Planning Insights'; 
    this.adpAccountName = resData.data.account_name; 
    pptx.defineSlideMaster({
      title: 'MASTER_SLIDE',
      bkgd:  { path: require('../../../../assets/ppt_img/adp_img.jpg') }  ,
      objects: [
        { 'image': { path: require('../../../../assets/ppt_img/tata_text_logo_black.png'), x:0.7, y:0.2, w: 9, h:1.3, sizing: { type:'contain', w:3, h:1.3 } } },
        { 'image': { path: require('../../../../assets/ppt_img/tata_logo_img.png') , x:'90%', y:'0%' } }
      ],
      //slideNumber: { x:12.2, y:7.1, bold:true, valign:'middle', align:'center', color:'FFFFFF', fontFace:setFontStyle, fontSize:10 }    
    });
    var slide = pptx.addSlide('MASTER_SLIDE');
    slide.addText(resData.heading, { x:0.45, y:1.33, w:10.22, h:0.75, fontSize:40 , color:'ffffff', bold:true, fontFace: setFontStyle});
    slide.addText(
      [
        { text: resData.data.account_name, options:{ fontSize:25.5, color: 'ffffff', breakLine:true,fontFace: setFontStyle } },
        { text: resData.data.month +' - '+ resData.data.year, options:{ fontSize:18, color: 'ffffff',fontFace: setFontStyle } }
      ],
      { x:0.45, y:6.39, w:9.55, h:0.87 }
    );
  }

  ppt_2_slide(pptx,slideHeaderTitleClr,setFontStyle,tblGrayBg, resData){
    pptx.defineSlideMaster({
      title: 'CURRENT_ACCOUNT_RELATIONSHIP_SLIDE',
      bkgd:  'ffffff'  ,
      objects: [
        { 'image': { path: require('../../../../assets/ppt_img/tata_text_logo_blue.png'), x:0.7, y:0.1, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/ppt_img/tata_logo_img_blue.png') , x:'90%', y:'0%' } }
      ]    
    });
    var slide = pptx.addSlide('CURRENT_ACCOUNT_RELATIONSHIP_SLIDE');    
    slide.addText(resData.heading.replace(/'/g, '\''), { x:0.25, y:1, fontSize:20, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });
    if(!this.isEmpty(resData.data)){
      var AlltableQuestionArr = resData.data;
      var question1Data:any = []; 
      var question2Data:any = []; 
      var question3Data:any = []; 
      var question4Data:any = []; 
      var question5Data:any = []; 
      var question6Data:any = []; 
      for (const key in AlltableQuestionArr) {
        if (AlltableQuestionArr.hasOwnProperty(key)) {
          if(key == '0'){
            question1Data = AlltableQuestionArr[key];
          } else if(key == '1'){
            question2Data = AlltableQuestionArr[key];
          } else if(key == '2'){
            question3Data = AlltableQuestionArr[key];
          } else if(key == '3'){
            question4Data = AlltableQuestionArr[key];
          } else if(key == '4'){
            question5Data = AlltableQuestionArr[key];
          } else if(key == '5'){
            question6Data = AlltableQuestionArr[key];
          }
        }
      }
      
      // 1st table
      if(!this.isEmpty(question1Data)){
        var arrTabRows:any[] = [
          [{ text: question1Data.question, options: { colspan:2, valign:'middle', align:'left', fontFace:setFontStyle, bold:true,fill: tblGrayBg, color: 'ffffff' } }]
        ];
        var ansData = question1Data.ans_data;
        ansData.forEach(eleKV => {
          arrTabRows.push([
            { text: eleKV.key, options: { valign:'middle', align:'right', fontFace:setFontStyle, bold:true, fill:'2185d0', color: 'ffffff' } },
            { text: eleKV.value, options: { valign:'middle', align:'left', fontFace:setFontStyle, fill:'c5dff3', color: '000000'   } },
          ]);
        });
        slide.addText('Q. 1', { x:0, y:1.9, w:0.55, fontSize:12,  bold:true, fontFace: setFontStyle, color:'003366' });
        slide.addTable(arrTabRows, { x:0.50, y:1.7, w:6, rowH:0.40, fontSize:12, border:{ pt:1, color:'BBCCDD'} });
      }
      // 2nd table replace with 5th question
      if(!this.isEmpty(question2Data)){
        slide.addText('Q. 2', { x:0, y:4.4, w:0.55, fontSize:12,  bold:true, fontFace: setFontStyle, color:'003366' });
        if(!this.isEmpty(question5Data.table_data)){
          var tableData = question5Data.table_data;
            var tableArr = [];
            var tableColArr = [];
            var colKey = [];
            for (const key in tableData) {
              if (tableData.hasOwnProperty(key)) {
                const elementRowCol = tableData[key];
                var colLen = Object.keys(elementRowCol).length;
                var colLabelTxt = '';
                if(tableData.hasOwnProperty("label")){
                  colLabelTxt = tableData['label'];
                }
                if(key == 'columns'){
                  for (const keyCol in elementRowCol) {
                    if (elementRowCol.hasOwnProperty(keyCol)) {
                      colKey.push(keyCol);
                      var colTempArr = { text: elementRowCol[keyCol], options:{valign:'middle',align:'center',fontFace:setFontStyle,bold:true,fill:'1a75ff',color:'FFFFFF' } };
                      tableColArr.push(colTempArr);                  
                    }
                  }
                  if(colLabelTxt){
                    tableArr.push([{ text: colLabelTxt, options:{ colspan: colLen, fontSize:12,fontFace:setFontStyle,bold:true,fill:'434343',color:'FFFFFF', valign:"middle", align:"left"}}]);
                  }
                  tableArr.push(tableColArr);
                } 
                if(key == 'rows'){
                  elementRowCol.forEach((eleRow,j) => {
                    var rowTempArr = [];
                    if (j % 2) { // even
                      for (let index = 0; index < colKey.length; index++) {
                        const Ckey = colKey[index];
                        rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f0ff', color: '000000' }});
                      }
                    }else{  // odd
                      for (let index = 0; index < colKey.length; index++) {
                        const Ckey = colKey[index];
                        rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f2ff', color: '000000' }});
                      }
                    }
                    tableArr.push(rowTempArr);
                  });
                }
              }
            }
            if(!this.isEmpty(tableArr)){
              slide.addTable(tableArr, {  x:0.50, y:4.3, w:6, rowH:0.35, fontSize:12, border:{ pt:1, color:'BBCCDD'} });
            }
        }         
      }
      // 3rd table
      if(!this.isEmpty(question3Data)){
        slide.addText('Q. 3', { x:0, y:5.9, w:0.55, fontSize:12,  bold:true, fontFace: setFontStyle, color:'003366' });
        var arrTabRows3:any[] = [
          [{ text: question3Data.question, options: { colspan:3, align:'left', fontFace:setFontStyle, bold:true,fill: tblGrayBg, color: 'ffffff' } }],
          [
            { text: 'CUSTOMER HEALTH INDICATOR (HAPPY WITH TCL?)', options: { rowspan:3, valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'2185d0', color: 'ffffff', margin:10 } },
            { text: '', options: { align:'center', fontFace:setFontStyle, fill:'FF0000', color: '000000' }},
            { text: '', options: { align:'center', fontFace:setFontStyle, fill:'f1f1f1', color: '000000' }},
          ],
          [
            { text: '', options: { align:'center', fontFace:setFontStyle, fill:'ffbf00', color: '000000' }},
            { text: '', options: { align:'center', fontFace:setFontStyle, fill:'f1f1f1', color: '000000' }}
          ],
          [
            { text: '', options: { align:'center', fontFace:setFontStyle, fill:'4CAF50', color: '000000' }},
            { text: '', options: { align:'center', fontFace:setFontStyle, fill:'f1f1f1', color: '000000' }}
          ]
        ];
        slide.addTable(arrTabRows3, { x:0.50, y:5.8, w:6, rowH:0.35, fontSize:12, border:{ pt:1, color:'BBCCDD'} });
        slide.addText("To be filled by the AM", { x: 2.11, y: 6.3, w: 3.22, h:0.6, fill: 'ffcc00', color: "FFFFFF", fontSize: 12, align:'center', valign:"middle",fontFace:setFontStyle, bold:true });
      }
      // 4th table replace with 2nd question
      var isQues5InNewSlide = false;
      if(!this.isEmpty(question4Data)){
        slide.addText('Q. 4', { x:6.5, y:1.9, w:0.55, fontSize:12,  bold:true, fontFace: setFontStyle, color:'003366' });
        if(!this.isEmpty(question2Data.table_data)){
          var tableData = question2Data.table_data;
            var tableArr = [];
            var tableColArr = [];
            var colKey = [];
            var tableArrTEST = []; var tableArrTemp = [];
            var totalAnnualRevenuBilled = "-";
            for (const key in tableData) {
              if (tableData.hasOwnProperty(key)) {
                const elementRowCol = tableData[key];
                var colLen = Object.keys(elementRowCol).length;
                var colLabelTxt = '';
                if(tableData.hasOwnProperty("label")){
                  colLabelTxt = tableData['label'];
                }
                if(key == 'columns'){
                  for (const keyCol in elementRowCol) {
                    if (elementRowCol.hasOwnProperty(keyCol)) {
                      colKey.push(keyCol);
                      var colTempArr = { text: elementRowCol[keyCol], options:{valign:'middle',align:'center',fontFace:setFontStyle,bold:true,fill:'1a75ff',color:'FFFFFF' } };
                      tableColArr.push(colTempArr); 
                    }
                  }
                  if(colLabelTxt){
                    tableArrTEST.push([{ text: colLabelTxt, options:{ colspan: colLen, fontSize:12,fontFace:setFontStyle,bold:true,fill:'434343',color:'FFFFFF', valign:"middle", align:"left"}}]);
                    tableArr.push([{ text: colLabelTxt, options:{ colspan: colLen, fontSize:12,fontFace:setFontStyle,bold:true,fill:'434343',color:'FFFFFF', valign:"middle", align:"left"}}]);
                  }
                  tableArr.push(tableColArr);
                } 
                if(key == 'rows'){
                  var pageSize = 15;
                  if(elementRowCol.length >= pageSize) {
                    isQues5InNewSlide = true;
                    var pageCount =  Math.ceil(elementRowCol.length / pageSize);
                    
                    for (let pg = 1; pg <= pageCount; pg++) {
                      var page = pg;                  
                      tableArrTEST.push(tableColArr);
                      elementRowCol.forEach((eleRow,j) => {
                        var rowTempArr = [];
                        if (j >= pageSize * (page - 1) && j < pageSize * page){
                          var rowTempArr = [];
                          if (j % 2) { // even
                            for (let index = 0; index < colKey.length; index++) {
                              const Ckey = colKey[index];
                              rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f0ff', color: '000000' }});
                            }
                          }else{  // odd
                            for (let index = 0; index < colKey.length; index++) {
                              const Ckey = colKey[index];
                              rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'f0f5f5', color: '000000' }});
                            }
                          }
                          if(rowTempArr){
                            tableArrTEST.push(rowTempArr);
                          }
                        }
                      });  
                      if(tableArrTEST){
                        tableArrTemp.push(tableArrTEST);   
                        tableArrTEST = [];           
                      }
                    }
                  } else {
                    if(elementRowCol.length > 6){
                      isQues5InNewSlide = true;
                    }
                    elementRowCol.forEach((eleRow,j) => {
                      var rowTempArr = [];
                      if (j % 2) { // even
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f0ff', color: '000000' }});
                        }
                      }else{  // odd
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f2ff', color: '000000' }});
                        }
                      }
                      tableArr.push(rowTempArr);
                    });
                  }
                }
                if(key == 'total'){
                  if (tableData[key].hasOwnProperty('acv')) {
                    totalAnnualRevenuBilled = tableData[key].acv;
                  }
                }
              }
            }
            if(!this.isEmpty(tableArrTemp)){
              var leftRightFlag = ''; 
              for (let k = 0; k < tableArrTemp.length; k++) {
                const eleTBL = tableArrTemp[k];
                if(k==0){
                  slide.addTable(eleTBL, {  x:7, y:1.7, w:6, fontSize:12, border:{ pt:1, color:'FFFFFF'} });
                  leftRightFlag = 'left';
                } else {
                  if(k == 1 || k % 2 == 1){
                    var slide = pptx.addSlide('CURRENT_ACCOUNT_RELATIONSHIP_SLIDE'); 
                    slide.addText(resData.heading.replace(/'/g, '\''), { x:0.25, y:1, fontSize:20, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });
                  }
                  if(leftRightFlag == 'left'){
                    var leftOpt = {  x:0.30, y:1.3, w:6, margin:5, fontSize:12, border:{ pt:1, color:'FFFFFF'} };
                    leftRightFlag = 'right';
                  }else{
                    var leftOpt = {  x:7, y:1.3, w:6, margin:5, fontSize:12, border:{ pt:1, color:'FFFFFF'} };
                    leftRightFlag = 'left';
                  }
                  if(k == (tableArrTemp.length - 1)) {
                    eleTBL.push([
                      { text: 'TOTAL ANNUAL REVENUE BILLED ', options: { valign:'center', align:'center', fontFace:setFontStyle, bold:true, fill:'2185d0', color: 'ffffff'}},
                      { text: totalAnnualRevenuBilled, options: { align:'center', fontFace:setFontStyle, bold:true, fill: tblGrayBg, color: 'ffffff'}}
                    ]);
                    slide.addTable(eleTBL, leftOpt);
                  } else {
                    // var slide = pptx.addSlide('CURRENT_ACCOUNT_RELATIONSHIP_SLIDE'); 
                    // slide.addText(resData.heading.replace(/'/g, '\''), { x:0.25, y:1, fontSize:20, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });
                    slide.addTable(eleTBL, leftOpt);
                  }
                }
              }
            } else if(!this.isEmpty(tableArr)){
              tableArr.push([
                { text: 'TOTAL ANNUAL REVENUE BILLED ', options: { valign:'center', align:'center', fontFace:setFontStyle, bold:true, fill:'2185d0', color: 'ffffff'}},
                { text: totalAnnualRevenuBilled , options: { align:'center', fontFace:setFontStyle, bold:true, fill: tblGrayBg, color: 'ffffff'}}
              ]);
              slide.addTable(tableArr, { x:7, y:1.7, w:6, rowH:0.35, fontSize:12, border:{ pt:1, color:'BBCCDD'} });
            }
        }        
      }
      // 5th table replace with 4nd question
      if(!this.isEmpty(question5Data)){
        var ques5OptTxt = { x:6.5, y:5.4, w:0.55, fontSize:12,  bold:true, fontFace: setFontStyle, color:'003366' };
        var ques5TblOpt = {  x:7, y:5.4, w:6, rowH:0.35, fontSize:12, border:{ pt:1, color:'BBCCDD'} };
        if(isQues5InNewSlide) {
          var slide = pptx.addSlide('CURRENT_ACCOUNT_RELATIONSHIP_SLIDE');    
          ques5OptTxt = { x:0, y:1.5, w:0.55, fontSize:12,  bold:true, fontFace: setFontStyle, color:'003366' };
          ques5TblOpt = {  x:0.50, y:1.4, w:6, rowH:0.35, fontSize:12, border:{ pt:1, color:'BBCCDD'} };
        }
        slide.addText('Q. 5', ques5OptTxt);
        if(!this.isEmpty(question4Data.table_data)){
          var tableData = question4Data.table_data;
            var tableArr = []; var tableColArr = []; var colKey = [];
            var tableArrTEST = []; var tableArrTemp = [];
            var tableColArrNxtPage = [];
            var totalProductACV = ""; var totalProductMRC = "";
            for (const key in tableData) {
              if (tableData.hasOwnProperty(key)) {
                const elementRowCol = tableData[key];
                var colLen = Object.keys(elementRowCol).length;
                var colLabelTxt = '';
                if(tableData.hasOwnProperty("label")){
                  colLabelTxt = tableData['label'];
                }
                if(key == 'columns'){
                  for (const keyCol in elementRowCol) {
                    if (elementRowCol.hasOwnProperty(keyCol)) {
                      colKey.push(keyCol);
                      var colTempArr = { text: elementRowCol[keyCol], options:{valign:'middle',align:'center',fontFace:setFontStyle,bold:true,fill:'1a75ff',color:'FFFFFF' } };
                      tableColArr.push(colTempArr);  
                      tableColArrNxtPage.push(colTempArr);                
                    }
                  }
                  if(colLabelTxt){
                    tableArr.push([{ text: colLabelTxt, options:{ colspan: colLen, fontSize:12,fontFace:setFontStyle,bold:true,fill:'434343',color:'FFFFFF', valign:"middle", align:"left"}}]);
                    tableArrTEST.push([{ text: colLabelTxt, options:{ colspan: colLen, fontSize:12,fontFace:setFontStyle,bold:true,fill:'434343',color:'FFFFFF', valign:"middle", align:"left"}}]);
                  }
                  tableArr.push(tableColArr);
                } 
                if(key == 'rows'){
                  var pageSize = 12;
                  if(elementRowCol.length >= pageSize) {
                    isQues5InNewSlide = false;
                    var pageCount =  Math.ceil(elementRowCol.length / pageSize);
                    
                    for (let pg = 1; pg <= pageCount; pg++) {
                      var page = pg;                  
                      //console.log('page===>',page);
                      tableArrTEST.push(tableColArr);
                      elementRowCol.forEach((eleRow,j) => {
                        var rowTempArr = [];
                        if (j >= pageSize * (page - 1) && j < pageSize * page){
                          var rowTempArr = [];
                          if (j % 2) { // even
                            for (let index = 0; index < colKey.length; index++) {
                              const Ckey = colKey[index];
                              rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f0ff', color: '000000' }});
                            }
                          }else{  // odd
                            for (let index = 0; index < colKey.length; index++) {
                              const Ckey = colKey[index];
                              rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'f0f5f5', color: '000000' }});
                            }
                          }
                          if(rowTempArr){
                            tableArrTEST.push(rowTempArr);
                          }
                        }
                      });  
                      if(tableArrTEST){
                        tableArrTemp.push(tableArrTEST);   
                        tableArrTEST = [];           
                      }
                    }
                  } else {
                    elementRowCol.forEach((eleRow,j) => {
                      var rowTempArr = [];
                      if (j % 2) { // even
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f0ff', color: '000000' }});
                        }
                      }else{  // odd
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f2ff', color: '000000' }});
                        }
                      }
                      tableArr.push(rowTempArr);
                    });
                  }
                }
                if(key == 'total'){
                  if (tableData[key].hasOwnProperty('acv')) {
                    totalProductACV = tableData[key].acv;
                  }
                  if(tableData[key].hasOwnProperty('mrc')){
                    totalProductMRC = tableData[key].mrc;
                  }
                }
              }
            }
            if(!this.isEmpty(tableArrTemp)){
              var leftRightFlag = ''; 
              for (let k = 0; k < tableArrTemp.length; k++) {
                const eleTBL = tableArrTemp[k];
                if(k==0){
                  slide.addText(resData.heading.replace(/'/g, '\''), { x:0.25, y:1, fontSize:20, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });
                  slide.addTable(eleTBL, ques5TblOpt);
                  if(isQues5InNewSlide) {
                    leftRightFlag = 'left';
                  }
                }else{
                  if(k == 2 || k % 2 == 0){
                    var slide = pptx.addSlide('CURRENT_ACCOUNT_RELATIONSHIP_SLIDE'); 
                    slide.addText(resData.heading.replace(/'/g, '\''), { x:0.25, y:1, fontSize:20, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });
                  }
                  if(leftRightFlag == 'left'){
                    var leftOpt = {  x:0.50, y:1.4, w:6, margin:5, fontSize:12, border:{ pt:1, color:'FFFFFF'} };
                    leftRightFlag = 'right';
                  }else{
                    var leftOpt = {  x:7, y:1.4, w:6, margin:5, fontSize:12, border:{ pt:1, color:'FFFFFF'} };
                    leftRightFlag = 'left';
                  }
                  if(k == (tableArrTemp.length - 1)){
                    eleTBL.push([
                      { text: 'TOTAL ACV POTENTIAL ($)', options: { valign:'middle', align:'center', fontFace:setFontStyle, fill:'2185d0', color: 'FFFFFF',bold:true }},
                      { text: totalProductACV, options: { valign:'middle', align:'center', fontFace:setFontStyle, fill:tblGrayBg, color: 'ffffff', bold:true }},
                      { text: totalProductMRC, options: { valign:'middle', align:'center', fontFace:setFontStyle, fill:tblGrayBg, color: 'ffffff', bold:true }}
                    ]);
                    slide.addTable(eleTBL, leftOpt);
                  } else {
                    slide.addTable(eleTBL, leftOpt);
                  }
                }
              }
            } else if(!this.isEmpty(tableArr)){
              tableArr.push([
                { text: 'TOTAL ACV POTENTIAL ($)', options: { valign:'middle', align:'center', fontFace:setFontStyle, fill:'2185d0', color: 'FFFFFF',bold:true }},
                { text: totalProductACV, options: { valign:'middle', align:'center', fontFace:setFontStyle, fill:tblGrayBg, color: 'ffffff', bold:true }},
                { text: totalProductMRC, options: { valign:'middle', align:'center', fontFace:setFontStyle, fill:tblGrayBg, color: 'ffffff', bold:true }}
              ]);
              slide.addTable(tableArr, ques5TblOpt);
            }
        }    
      }
      // 6th table
      if(!this.isEmpty(question6Data)){     
        var ques6OptTxt; var ques6TblOpt;
        var leftRightFlag = '';
        if(isQues5InNewSlide) {
          ques6OptTxt = { x:6.5, y:1.4, w:0.55, fontSize:12,  bold:true, fontFace: setFontStyle, color:'003366' };
          ques6TblOpt = {  x:7, y:1.4, w:6, rowH:0.35, fontSize:12, border:{ pt:1, color:'BBCCDD'} };
        } else {
          var slide = pptx.addSlide('CURRENT_ACCOUNT_RELATIONSHIP_SLIDE');    
          ques6OptTxt = { x:0, y:1.5, w:0.55, fontSize:12,  bold:true, fontFace: setFontStyle, color:'003366' };
          ques6TblOpt = {  x:0.50, y:1.4, w:6, rowH:0.35, fontSize:12, border:{ pt:1, color:'BBCCDD'} };
        }  
        slide.addText(resData.heading.replace(/'/g, '\''), { x:0.25, y:1, fontSize:20, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });
        slide.addText('Q. 6', ques6OptTxt);
        if(!this.isEmpty(question6Data.table_data)){
          var tableData = question6Data.table_data;
            var tableArr = []; var tableColArr = []; var colKey = [];
            var tableArrTEST = []; var tableArrTemp = [];
            var tableColArrNxtPage = [];
            var ictBudget = question6Data.ict_budget;
            for (const key in tableData) {
              if (tableData.hasOwnProperty(key)) {
                const elementRowCol = tableData[key];
                var colLen = Object.keys(elementRowCol).length;
                var colLabelTxt = '';
                if(tableData.hasOwnProperty("label")){
                  colLabelTxt = tableData['label'];
                }
                if(key == 'columns'){
                  for (const keyCol in elementRowCol) {
                    if (elementRowCol.hasOwnProperty(keyCol)) {
                      colKey.push(keyCol);
                      var colTempArr = { text: elementRowCol[keyCol], options:{valign:'middle',align:'center',fontFace:setFontStyle,bold:true,fill:'1a75ff',color:'FFFFFF' } };
                      tableColArr.push(colTempArr);   
                      tableColArrNxtPage.push(colTempArr);               
                    }
                  }
                  if(colLabelTxt){
                    tableArr.push([{ text: colLabelTxt, options:{ colspan: colLen, fontSize:12,fontFace:setFontStyle,bold:true,fill:'434343',color:'FFFFFF', valign:"middle", align:"left"}}]);
                    tableArrTEST.push([{ text: colLabelTxt, options:{ colspan: colLen, fontSize:12,fontFace:setFontStyle,bold:true,fill:'434343',color:'FFFFFF', valign:"middle", align:"left"}}]);
                  }
                  tableArr.push([{ text: 'ICT SPEND OF '+ this.adpAccountName +' IN $ M', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'2185d0', color: 'FFFFFF'} },
                  { text: ictBudget, options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'c5dff3', color: '000000' }}]);
                  tableArrTEST.push([{ text: 'ICT SPEND OF '+ this.adpAccountName +' IN $ M', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'2185d0', color: 'FFFFFF'} },
                  { text: ictBudget, options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'c5dff3', color: '000000' }}]);
                  tableArr.push(tableColArr);
                } 
                if(key == 'rows'){
                  var pageSize = 14;
                  if(elementRowCol.length >= pageSize) {
                    var pageCount =  Math.ceil(elementRowCol.length / pageSize);
                    
                    for (let pg = 1; pg <= pageCount; pg++) {
                      var page = pg;                  
                      tableArrTEST.push(tableColArr);
                      elementRowCol.forEach((eleRow,j) => {
                        var rowTempArr = [];
                        if (j >= pageSize * (page - 1) && j < pageSize * page){
                          var rowTempArr = [];
                          if (j % 2) { // even
                            for (let index = 0; index < colKey.length; index++) {
                              const Ckey = colKey[index];
                              rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f0ff', color: '000000' }});
                            }
                          }else{  // odd
                            for (let index = 0; index < colKey.length; index++) {
                              const Ckey = colKey[index];
                              rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'f0f5f5', color: '000000' }});
                            }
                          }
                          if(rowTempArr){
                            tableArrTEST.push(rowTempArr);
                          }
                        }
                      });  
                      if(tableArrTEST){
                        tableArrTemp.push(tableArrTEST);   
                        tableArrTEST = [];           
                      }
                    }
                  } else {
                    elementRowCol.forEach((eleRow,j) => {
                      var rowTempArr = [];
                      if (j % 2) { // even
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f0ff', color: '000000' }});
                        }
                      }else{  // odd
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f2ff', color: '000000' }});
                        }
                      }
                      tableArr.push(rowTempArr);
                    });
                  }
                }
              }
            }
            if(!this.isEmpty(tableArrTemp)){
              for (let k = 0; k < tableArrTemp.length; k++) {
                const eleTBL = tableArrTemp[k];
                if(k==0){
                  slide.addTable(eleTBL, ques6TblOpt);
                  if(isQues5InNewSlide){
                    leftRightFlag = 'left';
                  }else{
                    leftRightFlag = 'right';
                  }
                }else{
                  if(k == 2 || k % 2 == 0){
                    var slide = pptx.addSlide('CURRENT_ACCOUNT_RELATIONSHIP_SLIDE'); 
                    slide.addText(resData.heading.replace(/'/g, '\''), { x:0.25, y:1, fontSize:20, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });
                  }
                  
                  if(leftRightFlag == 'left'){
                    var leftOpt = {  x:0.50, y:1.4, w:6, margin:5, fontSize:12, border:{ pt:1, color:'FFFFFF'} };
                    leftRightFlag = 'right';
                  } else {
                    var leftOpt = {  x:7, y:1.4, w:6, margin:5, fontSize:12, border:{ pt:1, color:'FFFFFF'} };
                    leftRightFlag = 'left';
                  }
                  // var slide = pptx.addSlide('CURRENT_ACCOUNT_RELATIONSHIP_SLIDE'); 
                  // slide.addText(resData.heading.replace(/'/g, '\''), { x:0.25, y:1, fontSize:20, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });
                  slide.addTable(eleTBL, leftOpt);
                }
              }
            } else if(!this.isEmpty(tableArr)){
              slide.addTable(tableArr, ques6TblOpt);
            }
        }
      }
    }
  }

  ppt_3_slide(pptx,slideHeaderTitleClr,setFontStyle,tblGrayBg,resData){
    pptx.defineSlideMaster({
      title: 'GLOBAL_PRESENSE_SLIDE',
      bkgd:  'ffffff'  ,
      objects: [
        { 'image': { path: require('../../../../assets/ppt_img/tata_text_logo_blue.png'), x:0.7, y:0.1, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/ppt_img/tata_logo_img_blue.png') , x:'90%', y:'0%' } }
      ]    
    });
    var slide = pptx.addSlide('GLOBAL_PRESENSE_SLIDE');    
    slide.addText(resData.heading, { x:0.25, y:1.2, fontSize:20, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });
    slide.addImage({ path: require('../../../../assets/ppt_img/global_presense.png') , x:0.87, y:1.97, w:11.4, h:4.83 });
    if(!this.isEmpty(resData.data)){
      var contryData = resData.data;
      for (let index = 0; index < contryData.length; index++) {
        var regionName = contryData[index]['region'].toUpperCase();
        var strTemp = contryData[index]['region']+'\n #Office : '+contryData[index]['num_offices']+'\n#Employees : '+contryData[index]['num_employees']+'\n#Countries : '+contryData[index]['num_countries'];
        if(regionName == 'INDIA'){
          slide.addText(strTemp, { x:8.45, y:3.85, w:2.26, h:0.71, fontSize:12, bold:true, color: '000000', breakLine:true, fontFace: setFontStyle });
        } else if(regionName == 'EUROPE'){
          slide.addText(strTemp, { x:8.35, y:2.69, w:2.26, h:0.71, fontSize:12, bold:true, color: '000000', breakLine:true, fontFace: setFontStyle });
        } else if(regionName == 'MECAA'){
          slide.addText(strTemp, { x:7.03, y:3.81, w:2.26, h:0.80, fontSize:12, bold:true, color: '000000', breakLine:true, fontFace: setFontStyle });
        } else if(regionName == 'AMERICAS'){
          slide.addText(strTemp, { x:2.72, y:3.28, w:2.26, h:0.80, fontSize:12, bold:true, color: '000000', breakLine:true, fontFace: setFontStyle });
        } else if(regionName == 'APAC'){
          slide.addText(strTemp, { x:9.69, y:4.32, w:2.26, h:0.71, fontSize:12, bold:true, color: '000000', breakLine:true, fontFace: setFontStyle });
        }
      }
    }
  }

  ppt_4_slide(pptx,slideHeaderTitleClr,setFontStyle,tblGrayBg, resData){
    pptx.defineSlideMaster({
      title: 'CURRENT_ACCOUNT_RELATIONSHIP_1_SLIDE',
      bkgd:  'ffffff'  ,
      objects: [
        { 'image': { path: require('../../../../assets/ppt_img/tata_text_logo_blue.png'), x:0.7, y:0.1, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/ppt_img/tata_logo_img_blue.png') , x:'90%', y:'0%' } }
      ]    
    });
    if(!this.isEmpty(resData.question_data)){      
      var slide = pptx.addSlide('CURRENT_ACCOUNT_RELATIONSHIP_1_SLIDE');    
      slide.addText(resData.heading, { x:0.25, y:1, fontSize:20, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });

      var strArr = resData.question_data;
      var ansArr = [];
      for (let index = 0; index < strArr.length; index++) {
        const quesAnsArr = strArr[index];
        ansArr.push({ text: quesAnsArr.que ,options:{fontSize:16,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true,breakLine:true,bullet:{type:'number'}}});
        for (let i = 0; i < quesAnsArr.ans.length; i++) {
          const eleAns = quesAnsArr.ans[i];
          if(eleAns.hasOwnProperty('warning')){
            if(eleAns.warning){
              var tmp = { text: eleAns.text, options:{fontSize:12,fontFace:setFontStyle,color:'CC0000',bold:true, bullet:true,indentLevel:1 }};
              ansArr.push(tmp);
            }
          }else{
            var tmp1 = { text: eleAns.text, options:{fontSize:12,fontFace:setFontStyle,color:'555555',bullet:true,indentLevel:1 }};
            ansArr.push(tmp1);
          }
        }
      }
      slide.addText(ansArr,{ x:0.16, y:1.4, w:12.99, h:5.9,lineSpacing:25, valign:'top' });
    }
    
    if(!this.isEmpty(resData.table_data)){
      var slide = pptx.addSlide('CURRENT_ACCOUNT_RELATIONSHIP_1_SLIDE');    
      slide.addText(resData.heading, { x:0.25, y:1, fontSize:20, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });
      var tableData = resData.table_data;
        var tableArr = [];
        var tableColArr = [];
        var colKey = [];
        for (const key in tableData) {
          if (tableData.hasOwnProperty(key)) {
            const elementRowCol = tableData[key];
            var colLen = Object.keys(elementRowCol).length;
            var colLabelTxt = '';
            if(tableData.hasOwnProperty("label")){
              colLabelTxt = tableData['label'];
            }
            if(key == 'columns'){
              var tmpCnt = 1;
              for (const keyCol in elementRowCol) {
                if (elementRowCol.hasOwnProperty(keyCol)) {
                  colKey.push(keyCol);
                  if(tmpCnt == 1){
                    tableArr.push([
                      { text: elementRowCol[keyCol], options:{ rowspan:2, valign:'middle',align:'center',fontFace:setFontStyle,bold:true,fill:'1a75ff',color:'FFFFFF' } },
                      { text: 'SUPPORT REQUIRED', options:{ colspan: colLen-1, fontSize:14,fontFace:setFontStyle,bold:true,fill:'434343',color:'FFFFFF', valign:"middle", align:"center"}}
                    ]);    
                  }else{
                    var colTempArr = { text: elementRowCol[keyCol], options:{valign:'middle',align:'center',fontFace:setFontStyle,bold:true,fill:'1a75ff',color:'FFFFFF' } };
                    tableColArr.push(colTempArr);              
                  }
                  tmpCnt++;
                }
              }
              // if(colLabelTxt){
              //   tableArr.push([{ text: colLabelTxt, options:{ colspan: colLen, fontSize:14,fontFace:setFontStyle,bold:true,fill:'434343',color:'FFFFFF', valign:"middle", align:"left"}}]);
              // }
              tableArr.push(tableColArr);
            } 
            if(key == 'rows'){
              elementRowCol.forEach((eleRow,j) => {
                var rowTempArr = [];
                if (j % 2) { // even
                  for (let index = 0; index < colKey.length; index++) {
                    const Ckey = colKey[index];
                    rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f0ff', color: '000000' }});                    
                  }
                }else{  // odd
                  for (let index = 0; index < colKey.length; index++) {
                    const Ckey = colKey[index];
                    rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f2ff', color: '000000' }});                    
                  }
                }
                tableArr.push(rowTempArr);
              });
            }
          }
        }
        if(!this.isEmpty(tableArr)){
          slide.addTable(tableArr, { x:0.31, y:1.4, w:12.84, margin:5, fontSize:12, border:{ pt:1, color:'FFFFFF'} });          
        }
    }
    slide.addTable([
      [
        { text: 'TOTAL CHURN RISK (MRC) - $ M', options: { fontFace:setFontStyle, align:"left", bold:true, fill:'3366ff', color: 'FFFFFF'} },
        { text: '-', options: { fontFace:setFontStyle, align:"left", fill:'ffffff', color: '000000' }}
      ],
      [
        { text: 'OVERALL STATUS (RAG)', options: { fontFace:setFontStyle, align:"left", bold:true, fill:'3366ff', color: 'FFFFFF'} },
        { text: '', options: { fontFace:setFontStyle, align:"left",fill:'FF0000', color: 'FFFFFF' }}
      ],
    ], {  x:0.35, y:4.8, w:6.6, rowH:0.40, fontSize:12, border:{ pt:2, color:'b4b1b1'} });

    slide.addTable([
      [
        { text: 'CONTRACT \nACV - $ M', options: { fontFace:setFontStyle, valign:"middle", align:"center", bold:true, fill:'3366ff', color: 'FFFFFF'} },
        { text: 'END DATE', options: { fontFace:setFontStyle, valign:"middle", align:"center", bold:true,fill:'3366ff', color: 'FFFFFF' }},
        { text: 'STATUS \n(RAG)', options: { fontFace:setFontStyle, valign:"middle", align:"center", bold:true,fill:'3366ff', color: 'FFFFFF' }},
        { text: 'PRODUCTS', options: { fontFace:setFontStyle, valign:"middle", align:"center", bold:true,fill:'3366ff', color: 'FFFFFF' }},
        { text: 'OWNER(S)', options: { fontFace:setFontStyle, valign:"middle", align:"center", bold:true,fill:'3366ff', color: 'FFFFFF' }},
        { text: 'ACTIONS', options: { fontFace:setFontStyle, valign:"middle", align:"center", bold:true,fill:'3366ff', color: 'FFFFFF' }},
        { text: 'HELP NEEDED', options: { fontFace:setFontStyle, valign:"middle", align:"center", bold:true,fill:'3366ff', color: 'FFFFFF' }},
      ],
      [
        { text: '', options: { fontFace:setFontStyle, fill:'33cc33', color: '000000'} },
        { text: '', options: { fontFace:setFontStyle, fill:'33cc33', color: '000000' }},
        { text: '', options: { fontFace:setFontStyle, fill:'33cc33', color: '000000' }},
        { text: '', options: { fontFace:setFontStyle, fill:'33cc33', color: '000000' }},
        { text: '', options: { fontFace:setFontStyle, fill:'33cc33', color: '000000' }},
        { text: '', options: { fontFace:setFontStyle, fill:'33cc33', color: '000000' }},
        { text: '', options: { fontFace:setFontStyle, fill:'33cc33', color: '000000' }},
      ],
      [
        { text: '', options: { fontFace:setFontStyle, fill:'e6e5e5', color: '000000'} },
        { text: '', options: { fontFace:setFontStyle, fill:'e6e5e5', color: '000000' }},
        { text: '', options: { fontFace:setFontStyle, fill:'e6e5e5', color: '000000' }},
        { text: '', options: { fontFace:setFontStyle, fill:'e6e5e5', color: '000000' }},
        { text: '', options: { fontFace:setFontStyle, fill:'e6e5e5', color: '000000' }},
        { text: '', options: { fontFace:setFontStyle, fill:'e6e5e5', color: '000000' }},
        { text: '', options: { fontFace:setFontStyle, fill:'e6e5e5', color: '000000' }},
      ],
    ], {  x:0.35, y:5.5, w:12.6, rowH:[0.8, 0.40, 0.40],colW: [1.4, 1.4, 1.4, 1.4, 1.4, 2.8, 2.8], fontSize:12, border:{ pt:2, color:'f2f2f2'} });
    slide.addText("To be filled by the AM", { x: 1, y: 5.2, w: 3.29, h:0.6, fill: 'ffcc00', color: "FFFFFF", fontSize: 12, align:'center', valign:"middle",fontFace:setFontStyle, bold:true });
  }

  ppt_5_slide(pptx,slideHeaderTitleClr,setFontStyle){
    pptx.defineSlideMaster({
      title: 'CUSTOMER_ENGAGEMENT_MATRIX_SLIDE',
      bkgd:  'ffffff'  ,
      objects: [
        { 'image': { path: require('../../../../assets/ppt_img/tata_text_logo_blue.png'), x:0.7, y:0.1, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/ppt_img/tata_logo_img_blue.png') , x:'90%', y:'0%' } }
      ]    
    });
    var slide = pptx.addSlide('CUSTOMER_ENGAGEMENT_MATRIX_SLIDE');    
    slide.addText('CUSTOMER ENGAGEMENT MATRIX – INFORMATION TECHNOLOGY', { x:0.25, y:1.2, fontSize:20, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });
    slide.addText('Name \nDesignation',{ shape:pptx.ShapeType.rect, x:5.0, y:2.5, w:3.0, h:1.0, fill:'99cc00', color:'FFFFFF', align:'center', fontSize:13, fontFace: setFontStyle }); 
    slide.addText('Name \nDesignation',{ shape:pptx.ShapeType.rect, x:0.40, y:4.4, w:1.8, h:1.0, fill:'0088CC', color:'FFFFFF', align:'center', fontSize:13, fontFace: setFontStyle }); 
    slide.addText('',{ shape:pptx.ShapeType.rect, x:2.5, y:4.4, w:1.8, h:1.0, fill:'0088CC', color:'FFFFFF', align:'center', fontSize:13, fontFace: setFontStyle }); 
    slide.addText('',{ shape:pptx.ShapeType.rect, x:4.6, y:4.4, w:1.8, h:1.0, fill:'0088CC', color:'FFFFFF', align:'center', fontSize:13, fontFace: setFontStyle }); 
    slide.addText('',{ shape:pptx.ShapeType.rect, x:6.8, y:4.4, w:1.8, h:1.0, fill:'0088CC', color:'FFFFFF', align:'center', fontSize:13, fontFace: setFontStyle }); 
    slide.addText('',{ shape:pptx.ShapeType.rect, x:9.0, y:4.4, w:1.8, h:1.0, fill:'0088CC', color:'FFFFFF', align:'center', fontSize:13, fontFace: setFontStyle }); 
    slide.addText('',{ shape:pptx.ShapeType.rect, x:11.1, y:4.4, w:1.8, h:1.0, fill:'0088CC', color:'FFFFFF', align:'center', fontSize:13, fontFace: setFontStyle }); 
    slide.addText('',{ shape:pptx.ShapeType.line, x:1.2, y:4.0, w:10.9, h:0, lineSize:2 });
    slide.addText('',{ shape:pptx.ShapeType.line, x:6.4, y:3.5, w:0, h:0.5, lineSize:2 });
    slide.addText('',{ shape:pptx.ShapeType.line, x:1.2, y:4.0, w:0, h:0.4, lineSize:2 });
    slide.addText('',{ shape:pptx.ShapeType.line, x:3.36, y:4.0, w:0, h:0.4, lineSize:2 });
    slide.addText('',{ shape:pptx.ShapeType.line, x:5.46, y:4.0, w:0, h:0.4, lineSize:2 });
    slide.addText('',{ shape:pptx.ShapeType.line, x:7.66, y:4.0, w:0, h:0.4, lineSize:2 });
    slide.addText('',{ shape:pptx.ShapeType.line, x:9.92, y:4.0, w:0, h:0.4, lineSize:2 });
    slide.addText('',{ shape:pptx.ShapeType.line, x:12.1, y:4.0, w:0, h:0.4, lineSize:2 });
    slide.addText(
      [
        { text:'Module: ', options:{ fontSize:13, valign:'top', fontFace: setFontStyle, color:'363636', bold:true} },
        { text:'IT & Business Decision Makers; ', options:{ fontSize:13, valign:'top', fontFace: setFontStyle, color:'363636' } },
        { text:'Sub module: ', options:{ fontSize:13, valign:'top', fontFace: setFontStyle, color:'363636', bold:true} },
        { text:'Name, Designation, Reporting Manager, Reporting Manager Designation', options:{ fontSize:13, valign:'top', fontFace: setFontStyle, color:'363636', breakLine:true }},
        { text:'', options:{ fontSize:13, valign:'top', fontFace: setFontStyle, color:'363636', breakLine:true } },
        { text:'', options:{ fontSize:13, valign:'top', fontFace: setFontStyle, color:'363636', breakLine:true } },
        { text:'', options:{ fontSize:13, valign:'top', fontFace: setFontStyle, color:'363636', breakLine:true } },
        { text:'> Pull data from DiscoverOrg along with Pictures', options:{ fontSize:13, valign:'bottom', fontFace: setFontStyle, color:'363636', bold:true } }          
      ], { x:0.49, y:5.64, w:12.68, h:1.2  });
  }

  ppt_6_slide(pptx,slideHeaderTitleClr,setFontStyle, resData){
    pptx.defineSlideMaster({
      title: 'CUSTOMER_ENGAGEMENT_MATRIX_1_SLIDE',
      bkgd:  'ffffff'  ,
      objects: [
        { 'image': { path: require('../../../../assets/ppt_img/tata_text_logo_blue.png'), x:0.7, y:0.1, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/ppt_img/tata_logo_img_blue.png') , x:'90%', y:'0%' } }
      ]    
    });
    var tableData = resData.table_data;
    if(!this.isEmpty(tableData)){
      var slide = pptx.addSlide('CUSTOMER_ENGAGEMENT_MATRIX_1_SLIDE');    
      slide.addText(resData.heading, { x:0.25, y:1, fontSize:20, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });
        var tableArr = [];
        var tableArrTEST = []; var tableArrTemp = [];
        var tableColArr = [];
        var colKey = [];
        for (const key in tableData) {
          if (tableData.hasOwnProperty(key)) {
            const elementRowCol = tableData[key];
            if(key == 'columns'){
              for (const keyCol in elementRowCol) {
                if (elementRowCol.hasOwnProperty(keyCol)) {
                  colKey.push(keyCol);
                  var colTempArr = { text: elementRowCol[keyCol], options:{valign:'middle',align:'left',fontFace:setFontStyle,bold:true,fill:'1a75ff',color:'FFFFFF' } };
                  tableColArr.push(colTempArr);                  
                }
              }
              tableArr.push(tableColArr);
            } 
            if(key == 'rows'){
              var pageSize = 6;
              if(elementRowCol.length >= pageSize){
                var pageCount =  Math.ceil(elementRowCol.length / pageSize);
                console.log('pageCount===>',pageCount);
                for (let pg = 1; pg <= pageCount; pg++) {
                  var page = pg;                  
                  //console.log('page===>',page);
                  tableArrTEST.push(tableColArr);
                  elementRowCol.forEach((eleRow,j) => {
                    var rowTempArr = [];
                    if (j >= pageSize * (page - 1) && j < pageSize * page){
                      var rowTempArr = [];
                      if (j % 2) { // even
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'left', fontFace:setFontStyle, fill: 'e6f0ff', color: '000000' }});
                        }
                      }else{  // odd
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'left', fontFace:setFontStyle, fill: 'f0f5f5', color: '000000' }});
                        }
                      }
                      if(rowTempArr){
                        tableArrTEST.push(rowTempArr);
                      }
                    }
                  });  
                  if(tableArrTEST){
                    tableArrTemp.push(tableArrTEST);   
                    tableArrTEST = [];           
                  }
                }
              } else {
                elementRowCol.forEach((eleRow,j) => {
                  var rowTempArr = [];
                  if (j % 2) { // even
                    for (let index = 0; index < colKey.length; index++) {
                      const Ckey = colKey[index];
                      rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'left', fontFace:setFontStyle, fill: 'e6f0ff', color: '000000' }});
                    }
                  }else{  // odd
                    for (let index = 0; index < colKey.length; index++) {
                      const Ckey = colKey[index];
                      rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'left', fontFace:setFontStyle, fill: 'f0f5f5', color: '000000' }});
                    }
                  }
                  tableArr.push(rowTempArr);
                });
              }
            }
          }
        }
        
        if(!this.isEmpty(tableArrTemp)){
          for (let k = 0; k < tableArrTemp.length; k++) {
            const eleTBL = tableArrTemp[k];
            if(k==0){
              slide.addTable(eleTBL, {  x:0.35, y:1.4, w:12.68, margin:5, fontSize:12, border:{ pt:1, color:'FFFFFF'} });
            }else{
              var slide = pptx.addSlide('CUSTOMER_ENGAGEMENT_MATRIX_1_SLIDE'); 
              slide.addText(resData.heading, { x:0.25, y:1, fontSize:20, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });
              slide.addTable(eleTBL, {  x:0.35, y:1.4, w:12.68, margin:5, fontSize:12, border:{ pt:1, color:'FFFFFF'} });
            }
          }
        } else if (!this.isEmpty(tableArr)){
          slide.addTable(tableArr, {  x:0.35, y:1.5, w:12.68, margin:5, fontSize:12, border:{ pt:1, color:'FFFFFF'} });
        }
    }
  }

  ppt_7_slide(pptx,slideHeaderTitleClr,setFontStyle, resData){
    pptx.defineSlideMaster({
      title: 'CUSTOMER_BUSINESS_LANDSCAPE_SLIDE',
      bkgd:  'ffffff'  ,
      objects: [
        {'image':{path:require('../../../../assets/ppt_img/tata_text_logo_blue.png'),x:0.7,y:0.1,w:9,h:1.1,sizing:{type:'contain',w:3,h:1.1}}},
        {'image':{path:require('../../../../assets/ppt_img/tata_logo_img_blue.png'),x:'90%',y:'0%'}}
      ]    
    });
    var slide = pptx.addSlide('CUSTOMER_BUSINESS_LANDSCAPE_SLIDE');    
    slide.addText([
      {text: resData.heading.replace(/'/g, '\'')+' - ',options:{fontSize:20,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true }},
      { text: resData.post_heading.replace(/'/g, '\''),options:{fontSize:18,fontFace:setFontStyle,color:'ff9900',bold:true, italic:true }}
    ],{ x:0.18, y:1.26, w:12.9, h:0.35  });

    slide.addText(resData.sub_heading,{ x:0.16, y:1.61, w:12.9, h:0.67,fontSize:18,fontFace:'Calibri',color:slideHeaderTitleClr });
    
    if(!this.isEmpty(resData.question_data)){
      var strArr = resData.question_data;
      var ansArr = [];
      for (let index = 0; index < strArr.length; index++) {
        const quesAnsArr = strArr[index];
        var qNo = index + 1;
        ansArr.push({ text: quesAnsArr.que ,options:{fontSize:16,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true,breakLine:true,bullet:{type:'number', startAt: qNo }}});
        for (let i = 0; i < quesAnsArr.ans.length; i++) {
          const eleAns = quesAnsArr.ans[i];
          if(eleAns.hasOwnProperty('warning')){
            if(eleAns.warning){
              var tmp = { text: eleAns.text, options:{fontSize:12,fontFace:setFontStyle,color:'CC0000',bold:true, bullet:true,indentLevel:1 }};
              ansArr.push(tmp);
            }
          }else{
            var tmp1 = { text: eleAns.text, options:{fontSize:12,fontFace:setFontStyle,color:'555555',bullet:true,indentLevel:1 }};
            ansArr.push(tmp1);
          }
        }
      }
      console.log('slide 7 QuesAnsArr====================>'+ansArr.length,ansArr);
      //slide.addText(ansArr,{ x:0.16, y:2.27, w:12.99, h:5.1,lineSpacing:25, valign:'top' }); 
      var pageSize = 9;
      var tmpArr = [];
      if(ansArr.length >= pageSize){
          var pageCount =  Math.ceil(ansArr.length / pageSize);
          console.log('pageCount===>',pageCount);
          for (let pg = 1; pg <= pageCount; pg++) {
              var page = pg;                  
              var tmpRw = [];
              ansArr.forEach((eleRow,j) => {
                if (j >= pageSize * (page - 1) && j < pageSize * page){
                  //code
                  tmpRw.push(eleRow);
                }
              });
              tmpArr.push(tmpRw);
          }
      }
      
      console.log('slide 7 Filter====================>'+tmpArr.length,tmpArr);
      if(!this.isEmpty(tmpArr)){
        for (let index = 0; index < tmpArr.length; index++) {
          const element = tmpArr[index];
          if(index == 0){
            slide.addText(element,{ x:0.16, y:2.27, w:12.99, h:5.1,lineSpacing:25, valign:'top' }); 
          }else{
            var slide = pptx.addSlide('CUSTOMER_BUSINESS_LANDSCAPE_SLIDE');    
            slide.addText([
              {text: resData.heading.replace(/'/g, '\'')+' - ',options:{fontSize:20,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true }},
              { text: resData.post_heading.replace(/'/g, '\''),options:{fontSize:18,fontFace:setFontStyle,color:'ff9900',bold:true, italic:true }}
            ],{ x:0.18, y:1.26, w:12.9, h:0.35  });

            slide.addText(resData.sub_heading,{ x:0.16, y:1.61, w:12.9, h:0.67,fontSize:18,fontFace:'Calibri',color:slideHeaderTitleClr });
            slide.addText(element,{ x:0.16, y:2.27, w:12.99, h:5.1,lineSpacing:25, valign:'top' }); 
          }
        }
      }else{
        slide.addText(ansArr,{ x:0.16, y:2.27, w:12.99, h:5.1,lineSpacing:25, valign:'top' }); 
      }
    }
  }
  
  ppt_8_slide(pptx,slideHeaderTitleClr,setFontStyle, resData){
    pptx.defineSlideMaster({
      title: 'CUSTOMER_BUSINESS_LANDSCAPE_1_SLIDE',
      bkgd:  'ffffff'  ,
      objects: [
        { 'image': { path: require('../../../../assets/ppt_img/tata_text_logo_blue.png'), x:0.7, y:0.1, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/ppt_img/tata_logo_img_blue.png') , x:'90%', y:'0%' } }
      ]    
    });
    if(!this.isEmpty(resData.question_data)){
      var slide = pptx.addSlide('CUSTOMER_BUSINESS_LANDSCAPE_1_SLIDE');    
      slide.addText([
        {text: resData.heading.replace(/'/g, '\'')+' - ',options:{fontSize:20,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true }},
        { text: resData.post_heading.replace(/'/g, '\''),options:{fontSize:18,fontFace:setFontStyle,color:'ff9900',bold:true, italic:true }}
      ],{ x:0.18, y:1.26, w:12.9, h:0.35  });
  
      slide.addText(resData.sub_heading,{ x:0.16, y:1.61, w:12.9, h:0.67,fontSize:18,fontFace:'Calibri',color:slideHeaderTitleClr });
      
      var strArr = resData.question_data;
      var ansArr = [];
      for (let index = 0; index < strArr.length; index++) {
        const quesAnsArr = strArr[index];
        var qNo = index + 1;
        ansArr.push({ text: quesAnsArr.que ,options:{fontSize:16,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true,breakLine:true,bullet:{type:'number', startAt: qNo}}});
        for (let i = 0; i < quesAnsArr.ans.length; i++) {
          const eleAns = quesAnsArr.ans[i];
          if(eleAns.hasOwnProperty('warning')){
            if(eleAns.warning){
              var tmp = { text: eleAns.text, options:{fontSize:12,fontFace:setFontStyle,color:'CC0000',bold:true, bullet:true,indentLevel:1 }};
              ansArr.push(tmp);
            }
          }else{
            var tmp1 = { text: eleAns.text, options:{fontSize:12,fontFace:setFontStyle,color:'555555',bullet:true,indentLevel:1 }};
            ansArr.push(tmp1);
          }
        }
      }
      //slide.addText(ansArr,{ x:0.18, y:2.45, w:12.99, h:4.89,lineSpacing:25, valign:'top'  });
      console.log('slide 8 QuesAnsArr====================>'+ansArr.length,ansArr);
      var quesPageSize = 8;
      var tmpArr = [];
      if(ansArr.length >= quesPageSize){
          var quesPageCount =  Math.ceil(ansArr.length / quesPageSize);
          console.log('quesPageCount===>',quesPageCount);
          for (let pg = 1; pg <= quesPageCount; pg++) {
              var page = pg;                
              var tmpRw = [];
              ansArr.forEach((eleRow,j) => {
                if (j >= quesPageSize * (page - 1) && j < quesPageSize * page){
                  tmpRw.push(eleRow);
                }
              });
              tmpArr.push(tmpRw);
          }
      }
      
      console.log('slide 8 Filter====================>'+tmpArr.length,tmpArr);
      if(!this.isEmpty(tmpArr)){
        for (let index = 0; index < tmpArr.length; index++) {
          const element = tmpArr[index];
          if(index == 0){
            slide.addText(element,{ x:0.18, y:2.45, w:12.99, h:4.89,lineSpacing:25, valign:'top'  });
          }else{
            var slide = pptx.addSlide('CUSTOMER_BUSINESS_LANDSCAPE_1_SLIDE');    
            slide.addText([
              {text: resData.heading.replace(/'/g, '\'')+' - ',options:{fontSize:20,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true }},
              { text: resData.post_heading.replace(/'/g, '\''),options:{fontSize:18,fontFace:setFontStyle,color:'ff9900',bold:true, italic:true }}
            ],{ x:0.18, y:1.26, w:12.9, h:0.35  });
        
            slide.addText(resData.sub_heading,{ x:0.16, y:1.61, w:12.9, h:0.67,fontSize:18,fontFace:'Calibri',color:slideHeaderTitleClr });
            slide.addText(element,{ x:0.18, y:2.45, w:12.99, h:4.89,lineSpacing:25, valign:'top'  });
          }
        }
      }else{
        slide.addText(ansArr,{ x:0.18, y:2.45, w:12.99, h:4.89,lineSpacing:25, valign:'top'  });
      }
    }
  }
  
  ppt_9_slide(pptx,slideHeaderTitleClr,setFontStyle, resData){
    pptx.defineSlideMaster({
      title: 'CUSTOMER_BUSINESS_MODEL_SLIDE',
      bkgd:  'ffffff'  ,
      objects: [
        { 'image': { path: require('../../../../assets/ppt_img/tata_text_logo_blue.png'), x:0.7, y:0.1, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/ppt_img/tata_logo_img_blue.png') , x:'90%', y:'0%' } }
      ]    
    });
    var slide = pptx.addSlide('CUSTOMER_BUSINESS_MODEL_SLIDE');    
    slide.addText([
      {text: resData.heading.replace(/'/g, '\'')+' - ',options:{fontSize:20,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true }},
      { text: resData.post_heading.replace(/'/g, '\''),options:{fontSize:18,fontFace:setFontStyle,color:'ff9900',bold:true, italic:true }}
    ],{ x:0.18, y:1, w:12.9, h:0.35  });

    slide.addText(resData.sub_heading,{ x:0.16, y:1.4, w:12.9, h:0.67,fontSize:18,fontFace:'Calibri',color:slideHeaderTitleClr });
    var questionCount = 0;
    if(!this.isEmpty(resData.question_data)){      
      var strArr = resData.question_data;
      var ansArr = [];
      for (let index = 0; index < strArr.length; index++) {
        const quesAnsArr = strArr[index];
        var qNo = index + 1;
        ansArr.push({ text: quesAnsArr.que ,options:{fontSize:16,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true,breakLine:true,bullet:{type:'number', startAt: qNo}}});
        for (let i = 0; i < quesAnsArr.ans.length; i++) {
          const eleAns = quesAnsArr.ans[i];
          if(eleAns.hasOwnProperty('warning')){
            if(eleAns.warning){
              var tmp = { text: eleAns.text, options:{fontSize:12,fontFace:setFontStyle,color:'CC0000',bold:true, bullet:true,indentLevel:1 }};
              ansArr.push(tmp);
            }
          }else{
            var tmp1 = { text: eleAns.text, options:{fontSize:12,fontFace:setFontStyle,color:'555555',bullet:true,indentLevel:1 }};
            ansArr.push(tmp1);
          }
        }
        questionCount++;
      }
      //slide.addText(ansArr,{ x:0.16, y:2.27, w:12.99, h:5.1,lineSpacing:25, valign:'top' });
      console.log('slide 9 QuesAnsArr====================>'+ansArr.length,ansArr);
      var quesPageSize = 8;
      var tmpArr = [];
      if(ansArr.length >= quesPageSize){
          var quesPageCount =  Math.ceil(ansArr.length / quesPageSize);
          console.log('quesPageCount===>',quesPageCount);
          for (let pg = 1; pg <= quesPageCount; pg++) {
              var page = pg;                
              var tmpRw = [];
              ansArr.forEach((eleRow,j) => {
                if (j >= quesPageSize * (page - 1) && j < quesPageSize * page){
                  tmpRw.push(eleRow);
                }
              });
              tmpArr.push(tmpRw);
          }
      }
      
      console.log('slide 9 Filter====================>'+tmpArr.length,tmpArr);
      if(!this.isEmpty(tmpArr)){
        for (let index = 0; index < tmpArr.length; index++) {
          const element = tmpArr[index];
          if(index == 0){
            slide.addText(element,{ x:0.16, y:2.27, w:12.99, h:5.1,lineSpacing:25, valign:'top' });
          }else{
            var slide = pptx.addSlide('CUSTOMER_BUSINESS_MODEL_SLIDE');    
            slide.addText([
              {text: resData.heading.replace(/'/g, '\'')+' - ',options:{fontSize:20,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true }},
              { text: resData.post_heading.replace(/'/g, '\''),options:{fontSize:18,fontFace:setFontStyle,color:'ff9900',bold:true, italic:true }}
            ],{ x:0.18, y:1, w:12.9, h:0.35  });

            slide.addText(resData.sub_heading,{ x:0.16, y:1.4, w:12.9, h:0.67,fontSize:18,fontFace:'Calibri',color:slideHeaderTitleClr });
            slide.addText(element,{ x:0.16, y:2.27, w:12.99, h:5.1,lineSpacing:25, valign:'top' });
          }
        }
      }else{
        slide.addText(ansArr,{ x:0.16, y:2.27, w:12.99, h:5.1,lineSpacing:25, valign:'top' });
      }
    }

    if(!this.isEmpty(resData.table_data)){
      var tableData = resData.table_data;
        var tableArr = [];
        var tableColArr = [];
        var colKey = [];
        var colLabelTxt = '';
        for (const key in tableData) {
          if (tableData.hasOwnProperty(key)) {
            const elementRowCol = tableData[key];
            var colLen = Object.keys(elementRowCol).length;
            if(tableData.hasOwnProperty("label")){
              colLabelTxt = tableData['label'];
            }
            if(key == 'columns'){
              for (const keyCol in elementRowCol) {
                if (elementRowCol.hasOwnProperty(keyCol)) {
                  colKey.push(keyCol);
                  var colTempArr = { text: elementRowCol[keyCol], options:{valign:'middle',align:'center',fontFace:setFontStyle,bold:true,fill:'1a75ff',color:'FFFFFF' } };
                  tableColArr.push(colTempArr);                  
                }
              }
              // if(colLabelTxt){
              //   tableArr.push([{ text: colLabelTxt, options:{ colspan: colLen, fontSize:14,fontFace:setFontStyle,bold:true,fill:'434343',color:'FFFFFF', valign:"middle", align:"left"}}]);
              // }
              tableArr.push(tableColArr);
            } 
            if(key == 'rows'){
              elementRowCol.forEach((eleRow,j) => {
                var rowTempArr = [];
                if (j % 2) { // even
                  for (let index = 0; index < colKey.length; index++) {
                    const Ckey = colKey[index];
                    rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f0ff', color: '000000' }});                    
                  }
                }else{  // odd
                  for (let index = 0; index < colKey.length; index++) {
                    const Ckey = colKey[index];
                    rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f2ff', color: '000000' }});                    
                  }
                }
                tableArr.push(rowTempArr);
              });
            }
          }
        }
        if(!this.isEmpty(tableArr)){
          var slide = pptx.addSlide('CUSTOMER_BUSINESS_MODEL_SLIDE');    
          slide.addText([
            {text: resData.heading.replace(/'/g, '\'')+' - ',options:{fontSize:20,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true }},
            { text: resData.post_heading.replace(/'/g, '\''),options:{fontSize:18,fontFace:setFontStyle,color:'ff9900',bold:true, italic:true }}
          ],{ x:0.18, y:1, w:12.9, h:0.35  });
      
          slide.addText(resData.sub_heading,{ x:0.16, y:1.4, w:12.9, h:0.67,fontSize:18,fontFace:'Calibri',color:slideHeaderTitleClr });
          if(colLabelTxt){
            var strtVal = (questionCount == 0) ? 1 : questionCount + 1;
            slide.addText(colLabelTxt , { x:0.16, y:2, w:12.9, h:0.4, fontSize:16,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true,breakLine:true,bullet:{type:'number', startAt: strtVal}});
          }
          slide.addTable(tableArr, { x:0.31, y:2.4, w:12.84, margin:5, fontSize:12, border:{ pt:1, color:'FFFFFF'} });
        }
    }
  }

  ppt_10_slide(pptx,slideHeaderTitleClr,setFontStyle, resData){
    pptx.defineSlideMaster({
      title: 'CUSTOMER_BUSINESS_MODEL_1_SLIDE',
      bkgd:  'ffffff'  ,
      objects: [
        { 'image': { path: require('../../../../assets/ppt_img/tata_text_logo_blue.png'), x:0.7, y:0.1, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/ppt_img/tata_logo_img_blue.png') , x:'90%', y:'0%' } }
      ]    
    });
    var slide = pptx.addSlide('CUSTOMER_BUSINESS_MODEL_1_SLIDE');    
    slide.addText([
      {text: resData.heading.replace(/'/g, '\'')+' - ',options:{fontSize:20,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true }},{text: resData.post_heading.replace(/'/g, '\''),options:{fontSize:18,fontFace:setFontStyle,color:'ff9900',bold:true, italic:true }}
    ],{ x:0.25, y:0.91, w:12.9, h:0.35  });

    slide.addText(resData.sub_heading,{ x:0.25, y:1.2, w:12.9, h:0.62,fontSize:18,fontFace:'Calibri',color:slideHeaderTitleClr });
    var questionCount = 0;
    if(!this.isEmpty(resData.question_data)){      
      var strArr = resData.question_data;
      var ansArr = [];
      for (let index = 0; index < strArr.length; index++) {
        const quesAnsArr = strArr[index];
        var qNo = index + 1;
        ansArr.push({ text: quesAnsArr.que ,options:{fontSize:16,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true,breakLine:true,bullet:{type:'number', startAt:qNo }}});
        for (let i = 0; i < quesAnsArr.ans.length; i++) {
          const eleAns = quesAnsArr.ans[i];
          if(eleAns.hasOwnProperty('warning')){
            if(eleAns.warning){
              var tmp = { text: eleAns.text, options:{fontSize:12,fontFace:setFontStyle,color:'CC0000',bold:true, bullet:true,indentLevel:1 }};
              ansArr.push(tmp);
            }
          }else{
            var tmp1 = { text: eleAns.text, options:{fontSize:12,fontFace:setFontStyle,color:'555555',bullet:true,indentLevel:1 }};
            ansArr.push(tmp1);
          }
        }
        questionCount++;
        
      }  

      console.log('slide 10 QuesAnsArr====================>'+ansArr.length,ansArr);
      //slide.addText(ansArr,{ x:0, y:1.90, w:13.33, h:5.63,lineSpacing:25, valign:'top' });
      var quesPageSize = 8;
      var tmpArr = [];
      if(ansArr.length >= quesPageSize){
          var quesPageCount =  Math.ceil(ansArr.length / quesPageSize);
          console.log('quesPageCount===>',quesPageCount);
          for (let pg = 1; pg <= quesPageCount; pg++) {
              var page = pg;                
              var tmpRw = [];
              ansArr.forEach((eleRow,j) => {
                if (j >= quesPageSize * (page - 1) && j < quesPageSize * page){
                  tmpRw.push(eleRow);
                }
              });
              tmpArr.push(tmpRw);
          }
      }
      
      console.log('slide 10 Filter====================>'+tmpArr.length,tmpArr);
      if(!this.isEmpty(tmpArr)){
        for (let index = 0; index < tmpArr.length; index++) {
          const element = tmpArr[index];
          if(index == 0){
            slide.addText(element,{ x:0, y:1.90, w:13.33, h:5.63,lineSpacing:25, valign:'top' });
          }else{
            var slide = pptx.addSlide('CUSTOMER_BUSINESS_MODEL_1_SLIDE');    
            slide.addText([
              {text: resData.heading.replace(/'/g, '\'')+' - ',options:{fontSize:20,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true }},{text: resData.post_heading.replace(/'/g, '\''),options:{fontSize:18,fontFace:setFontStyle,color:'ff9900',bold:true, italic:true }}
            ],{ x:0.25, y:0.91, w:12.9, h:0.35  });

            slide.addText(resData.sub_heading,{ x:0.25, y:1.2, w:12.9, h:0.62,fontSize:18,fontFace:'Calibri',color:slideHeaderTitleClr });
            slide.addText(element,{ x:0, y:1.90, w:13.33, h:5.63,lineSpacing:25, valign:'top' });
          }
        }
      }else{
        slide.addText(ansArr,{ x:0, y:1.90, w:13.33, h:5.63,lineSpacing:25, valign:'top' });
      }
    }
    if(!this.isEmpty(resData.table_data)){
      var tableData = resData.table_data;
        var tableArr = [];
        var tableColArr = [];
        var colKey = [];
        var colLabelTxt = '';
        for (const key in tableData) {
          if (tableData.hasOwnProperty(key)) {
            const elementRowCol = tableData[key];
            var colLen = Object.keys(elementRowCol).length;
            if(tableData.hasOwnProperty("label")){
              colLabelTxt = tableData['label'];
            }
            if(key == 'columns'){
              for (const keyCol in elementRowCol) {
                if (elementRowCol.hasOwnProperty(keyCol)) {
                  colKey.push(keyCol);
                  var colTempArr = { text: elementRowCol[keyCol], options:{valign:'middle',align:'center',fontFace:setFontStyle,bold:true,fill:'1a75ff',color:'FFFFFF' } };
                  tableColArr.push(colTempArr);                  
                }
              }
              // if(colLabelTxt){
              //   tableArr.push([{ text: colLabelTxt, options:{ colspan: colLen, fontSize:14,fontFace:setFontStyle,bold:true,fill:'434343',color:'FFFFFF', valign:"middle", align:"left"}}]);
              // }
              tableArr.push(tableColArr);
            } 
            if(key == 'rows'){
              elementRowCol.forEach((eleRow,j) => {
                var rowTempArr = [];
                if (j % 2) { // even
                  for (let index = 0; index < colKey.length; index++) {
                    const Ckey = colKey[index];
                    if(eleRow[Ckey].length && typeof eleRow[Ckey] == 'object'){
                      var newTxt = [];
                      eleRow[Ckey].forEach(eleV => {
                        newTxt.push({text: eleV, options:{ bullet:true, breakLine:true }});
                      });
                      rowTempArr.push({text: newTxt, options:{ valign:'middle', align:'left', fontFace:setFontStyle, fill: 'e6f0ff', color: '000000' }});
                    }else{
                      rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f0ff', color: '000000' }});
                    }
                  }
                }else{  // odd
                  for (let index = 0; index < colKey.length; index++) {
                    const Ckey = colKey[index];
                    if(eleRow[Ckey].length && typeof eleRow[Ckey] == 'object'){
                      var newTxt = [];
                      eleRow[Ckey].forEach(eleV => {
                        newTxt.push({text: eleV, options:{ bullet:true, breakLine:true }});
                      });
                      rowTempArr.push({text: newTxt, options:{ valign:'middle', align:'left', fontFace:setFontStyle, fill: 'e6f2ff', color: '000000' }});
                    }else{
                      rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f2ff', color: '000000' }});
                    }
                  }
                }
                tableArr.push(rowTempArr);
              });
            }
          }
        }
        if(!this.isEmpty(tableArr)){
          var slide = pptx.addSlide('CUSTOMER_BUSINESS_MODEL_1_SLIDE');    
          slide.addText([
            {text: resData.heading.replace(/'/g, '\'')+' - ',options:{fontSize:20,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true }},
            { text: resData.post_heading.replace(/'/g, '\''),options:{fontSize:18,fontFace:setFontStyle,color:'ff9900',bold:true, italic:true }}
          ],{ x:0.18, y:1, w:12.9, h:0.35  });      
          slide.addText(resData.sub_heading,{ x:0.16, y:1.4, w:12.9, h:0.67,fontSize:18,fontFace:'Calibri',color:slideHeaderTitleClr });
          if(colLabelTxt){
            var strtVal = (questionCount == 0) ? 1 : questionCount + 1;
            slide.addText(colLabelTxt , { x:0.16, y:2, w:12.9, h:0.4, fontSize:16,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true,breakLine:true,bullet:{type:'number', startAt: strtVal}});
          }
          slide.addTable(tableArr, { x:0.31, y:2.4, w:12.84, margin:5, fontSize:12, border:{ pt:1, color:'FFFFFF'} });
        }
    }
  }

  ppt_11_slide(pptx,slideHeaderTitleClr,setFontStyle, resData){
    pptx.defineSlideMaster({
      title: 'CUSTOMER_FINANCIAL_METRICS_SLIDE',
      bkgd:  'ffffff'  ,
      objects: [
        { 'image': { path: require('../../../../assets/ppt_img/tata_text_logo_blue.png'), x:0.7, y:0.1, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/ppt_img/tata_logo_img_blue.png') , x:'90%', y:'0%' } }
      ]    
    });
    var slide = pptx.addSlide('CUSTOMER_FINANCIAL_METRICS_SLIDE');    
    slide.addText([
      { text:resData.heading.replace(/'/g, '\'')+' - ',options:{fontSize:20,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true }},
      { text:resData.post_heading.replace(/'/g, '\''),options:{fontSize:18,fontFace:setFontStyle,color:'ff9900',bold:true, italic:true }}
    ],{ x:0.18, y:1, w:12.99, h:0.35  });

    slide.addText(resData.sub_heading.replace(/'/g, '\''),{ x:0.16, y:1.4, w:12.09, h:0.38,fontSize:18,fontFace:'Calibri',color:slideHeaderTitleClr, valign:'top' });
    
    if(!this.isEmpty(resData.question_data)){
      var strArr = resData.question_data;
      var ansArr = [];
      for (let index = 0; index < strArr.length; index++) {
        const quesAnsArr = strArr[index];
        ansArr.push({ text: quesAnsArr.que ,options:{fontSize:16,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true,breakLine:true,bullet:{type:'number'}}});
        for (let i = 0; i < quesAnsArr.ans.length; i++) {
          const eleAns = quesAnsArr.ans[i];
          if(eleAns.hasOwnProperty('warning')){
            if(eleAns.warning){
              var tmp = { text: eleAns.text, options:{fontSize:12,fontFace:setFontStyle,color:'CC0000',bold:true, bullet:true,indentLevel:1 }};
              ansArr.push(tmp);
            }
          }else{
            var tmp1 = { text: eleAns.text, options:{fontSize:12,fontFace:setFontStyle,color:'363636',bullet:true,indentLevel:1 }};
            ansArr.push(tmp1);
          }
        }
      }
      if(ansArr){
        slide.addText(ansArr, { x:0.2, y:1.9, w:12.9, h:1.2, valign:'top', margin:[20,0,0,0] });
      }
    }

    var op_margin = ""; var gross_margin = ""; var bussiness_segment = ""; var last_fy_growth = ""; var priority = "";
    if(!this.isEmpty(resData.data)) {
      op_margin = resData.data.op_margin; 
      gross_margin = resData.data.gross_margin; 
      bussiness_segment = resData.data.bussiness_segment; 
      last_fy_growth = resData.data.last_fy_growth;
      priority = resData.data.priority;
    }
    slide.addTable([
      [
        { text: 'FINANCIAL METRICS',options:{ colspan:2,fontSize:14,fontFace:setFontStyle,bold:true,fill:'6600cc',color:'FFFFFF'}},
      ],[
        { text: 'OPERATING MARGIN %',options:{align:'right', valign:'middle',fontSize:12,fontFace:setFontStyle,bold:true,fill:'1a75ff',color:'FFFFFF'}},
        { text: op_margin, options:{ valign:'middle',align:'left',fontFace:setFontStyle,fill:'e6f0ff',color:'555555',bold:true } },
      ],[
        { text: 'GROSS MARGIN %', options: { valign:'middle', align:'right', fontFace:setFontStyle,bold:true, fill: '1a75ff', color: 'FFFFFF' }},
        { text: gross_margin, options:{ valign:'middle',align:'left',fontFace:setFontStyle,fill:'e6f0ff',color:'555555',bold:true }},
      ],[
        { text: 'MOST PROFITABLE BUSINESS SEGMENT (AMONG THEIR SEGMENTS)', options: { valign:'middle', align:'right', fontFace:setFontStyle,bold:true, fill: '1a75ff', color: 'FFFFFF' } },
        { text: bussiness_segment, options:{ valign:'middle',align:'left',fontFace:setFontStyle,fill:'e6f0ff',color:'555555',bold:true }},
      ],[
        { text: 'GROWTH IN BUSINESS OVER LAST FY (IN %)', options: { valign:'middle', align:'right', fontFace:setFontStyle,bold:true, fill: '1a75ff', color: 'FFFFFF' } },
        { text: last_fy_growth, options:{ valign:'middle',align:'left',fontFace:setFontStyle,fill:'e6f0ff',color:'555555',bold:true }},
      ],[
        { text: 'FINANCIAL PRIORITY FOR CUSTOMER \n(GROWTH, PROFITABILITY, ROI, CASHFLOW)', options: { valign:'middle', align:'right', fontFace:setFontStyle,bold:true, fill: '1a75ff', color: 'FFFFFF' } },
        { text: priority, options:{ valign:'middle',align:'left',fontFace:setFontStyle,fill:'e6f0ff',color:'555555',bold:true }},
      ]
    ], {  x:0.40, y:3.3, w:10.0, rowH:[0.60,0.60,0.60,0.60,0.60,0.85], margin:5, valign:"middle", fontSize:12, border:{ pt:1, color:'FFFFFF'} });
    
    slide.addImage({ x:10.78, y:4.79, w:2.08, h:1.74, path: require('../../../../assets/ppt_img/slide11_img.png') });
  }

  ppt_12_slide(pptx,slideHeaderTitleClr,setFontStyle, resData){
    pptx.defineSlideMaster({
      title: 'CUSTOMER_INSIGHTS_SLIDE',
      bkgd:  'ffffff'  ,
      objects: [
        { 'image': { path: require('../../../../assets/ppt_img/tata_text_logo_blue.png'), x:0.7, y:0.1, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/ppt_img/tata_logo_img_blue.png') , x:'90%', y:'0%' } }
      ]    
    });
    var slide = pptx.addSlide('CUSTOMER_INSIGHTS_SLIDE');    
    
    slide.addText([
      { text: resData.heading + ' - ', options:{fontSize:20,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true }},
      { text: resData.post_heading, options:{fontSize:18,fontFace:setFontStyle,color:'ff9900',bold:true, italic:true }}
    ],{ x:0.18, y:1, w:12.99, h:0.35  });
    
    var moveTblNxtSlide = false;
    if(!this.isEmpty(resData.question_data)){
      var strArr = resData.question_data;
      var ansArr = [];
      for (let index = 0; index < strArr.length; index++) {
        const quesAnsArr = strArr[index];
        var qNo = index + 1;
        ansArr.push({ text: quesAnsArr.que ,options:{fontSize:16,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true,breakLine:true,bullet:{type:'number', startAt: qNo}}});
        for (let i = 0; i < quesAnsArr.ans.length; i++) {
          const eleAns = quesAnsArr.ans[i];
          if(eleAns.hasOwnProperty('warning')){
            if(eleAns.warning){
              var tmp = { text: eleAns.text, options:{fontSize:12,fontFace:setFontStyle,color:'CC0000',bold:true, bullet:true,indentLevel:1 }};
              ansArr.push(tmp);
            }
          }else{
            var tmp1 = { text: eleAns.text, options:{fontSize:12,fontFace:setFontStyle,color:'363636',bullet:true,indentLevel:1 }};
            ansArr.push(tmp1);
          }
        }
      }
      // if(ansArr){
      //   slide.addText(ansArr, { x:0.16, y:1.4, w:12.99, h:1.8, valign:'top', margin:[35,15,0,0] });
      // }
      console.log('slide 12 QuesAnsArr====================>'+ansArr.length,ansArr);
      var quesPageSize = 15;
      var tmpArr = [];
      if(ansArr.length >= quesPageSize){
          moveTblNxtSlide = true;
          var quesPageCount =  Math.ceil(ansArr.length / quesPageSize);
          console.log('quesPageCount===>',quesPageCount);
          for (let pg = 1; pg <= quesPageCount; pg++) {
              var page = pg;                
              var tmpRw = [];
              ansArr.forEach((eleRow,j) => {
                if (j >= quesPageSize * (page - 1) && j < quesPageSize * page){
                  tmpRw.push(eleRow);
                }
              });
              tmpArr.push(tmpRw);
          }
      }
      
      console.log('slide 12 Filter====================>'+tmpArr.length,tmpArr);
      if(!this.isEmpty(tmpArr)){
        for (let index = 0; index < tmpArr.length; index++) {
          const element = tmpArr[index];
          if(index == 0){
            slide.addText(element,{ x:0.16, y:1.4, w:12.99, h:1.8, valign:'top', margin:[35,15,0,0] });
          }else{
            var slide = pptx.addSlide('CUSTOMER_INSIGHTS_SLIDE');        
            slide.addText([
              { text: resData.heading + ' - ', options:{fontSize:20,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true }},
              { text: resData.post_heading, options:{fontSize:18,fontFace:setFontStyle,color:'ff9900',bold:true, italic:true }}
            ],{ x:0.18, y:1, w:12.99, h:0.35  });
            slide.addText(element,{ x:0.16, y:1.4, w:12.99, h:1.8, valign:'top', margin:[35,15,0,0] });
          }
        }
      }else{
        slide.addText(ansArr, { x:0.16, y:1.4, w:12.99, h:1.8, valign:'top', margin:[35,15,0,0] });
      }
    }

    if(!this.isEmpty(resData.table_data)){
      var tableData = resData.table_data;
        var tableArr = [];
        var tableColArr = [];
        var colKey = [];
        for (const key in tableData) {
          if (tableData.hasOwnProperty(key)) {
            const elementRowCol = tableData[key];
            var colLen = Object.keys(elementRowCol).length;
            var colLabelTxt = '';
            if(tableData.hasOwnProperty("label")){
              colLabelTxt = tableData['label'];
            }
            if(key == 'columns'){
              for (const keyCol in elementRowCol) {
                if (elementRowCol.hasOwnProperty(keyCol)) {
                  colKey.push(keyCol);
                  var colTempArr = { text: elementRowCol[keyCol], options:{valign:'middle',align:'center',fontFace:setFontStyle,bold:true,fill:'1a75ff',color:'FFFFFF' } };
                  tableColArr.push(colTempArr);                  
                }
              }
              if(colLabelTxt){
                tableArr.push([{ text: colLabelTxt, options:{ colspan: colLen, fontSize:14,fontFace:setFontStyle,bold:true,fill:'434343',color:'FFFFFF', valign:"middle", align:"left"}}]);
              }
              tableArr.push(tableColArr);
            } 
            if(key == 'rows'){
              elementRowCol.forEach((eleRow,j) => {
                var rowTempArr = [];
                if (j % 2) { // even
                  for (let index = 0; index < colKey.length; index++) {
                    const Ckey = colKey[index];
                    rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f0ff', color: '000000' }});
                  }
                }else{  // odd
                  for (let index = 0; index < colKey.length; index++) {
                    const Ckey = colKey[index];
                    rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: 'e6f2ff', color: '000000' }});
                  }
                }
                tableArr.push(rowTempArr);
              });
            }
          }
        }
        if(!this.isEmpty(tableArr)){
          if(moveTblNxtSlide){
            var slide = pptx.addSlide('CUSTOMER_INSIGHTS_SLIDE');    
            slide.addText([
              { text: resData.heading + ' - ', options:{fontSize:20,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true }},
              { text: resData.post_heading, options:{fontSize:18,fontFace:setFontStyle,color:'ff9900',bold:true, italic:true }}
            ],{ x:0.18, y:1, w:12.99, h:0.35  });
            slide.addTable(tableArr, { x:0.31, y:1.4, w:12.84, margin:5, fontSize:12, border:{ pt:1, color:'FFFFFF'} });
          } else {
            slide.addTable(tableArr, { x:0.31, y:3.34, w:12.84, margin:5, fontSize:12, border:{ pt:1, color:'FFFFFF'} });
          }
        }
    }
      
  }

  ppt_13_slide(pptx,slideHeaderTitleClr,setFontStyle, resData){
    pptx.defineSlideMaster({
      title: 'CUSTOMER_DEVELOPMENT_ROADMAP_SLIDE',
      bkgd:  'ffffff'  ,
      objects: [
        { 'image': { path: require('../../../../assets/ppt_img/tata_text_logo_blue.png'), x:0.7, y:0.1, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/ppt_img/tata_logo_img_blue.png') , x:'90%', y:'0%' } }
      ]    
    });
    var slide = pptx.addSlide('CUSTOMER_DEVELOPMENT_ROADMAP_SLIDE');    
    slide.addImage({ x:0, y:0.24, w:13.33, h:7.3, path: require('../../../../assets/ppt_img/chartBgImg1.png') });
    slide.addText([
        { text: resData.heading+' - '+resData.post_heading,options:{fontSize:20,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true }},
      ],{ x:0.16, y:1, w:12.99, h:0.35  });
    if(!this.isEmpty(resData.data)){
      var fyr1 = '';  var fyr2 = '';  var fyr3 = '';  
      if(!this.isEmpty(resData.data.finyears)){
        fyr1 = resData.data.finyears[0];  
        fyr2 = resData.data.finyears[1];  
        fyr3 = resData.data.finyears[2];  
      }

      var leftCol1 = ''; var leftCol2 = ''; var leftCol3 = ''; var leftCol4 = ''; var leftCol5 = '';  
      if(!this.isEmpty(resData.data.left_column)){
        leftCol1 = resData.data.left_column[0];  
        leftCol2 = resData.data.left_column[1];  
        leftCol3 = resData.data.left_column[2];  
        leftCol4 = resData.data.left_column[3];  
        leftCol5 = resData.data.left_column[4];  
      }
      var fy1ColData = [];var fy12ColData = []; var fy13ColData = [];
      var fy21ColData = [];var fy22ColData = [];var fy23ColData = [];
      if(!this.isEmpty(resData.data.fy_data)){
        var fyData = resData.data.fy_data;
        for (const key in fyData) {
          if (fyData.hasOwnProperty(key)) {
            const fyele = fyData[key];
            if(!this.isEmpty(fyele.triggers)){
              fyele.triggers.forEach(eleData => {
                if(key == fyr1){
                  fy1ColData.push({ text: eleData, options:{ color: "000000", fontSize: 12, fontFace:setFontStyle, bullet:true, breakLine:true }});
                }
                if(key == fyr2){
                  fy12ColData.push({ text: eleData, options:{ color: "000000", fontSize: 12, fontFace:setFontStyle, bullet:true, breakLine:true }});
                }
                if(key == fyr3){
                  fy13ColData.push({ text: eleData, options:{ color: "000000", fontSize: 12, fontFace:setFontStyle, bullet:true, breakLine:true }});
                }
              });
            }
            if(!this.isEmpty(fyele.suggestions)){
              fyele.suggestions.forEach(eleData => {
                if(key == fyr1){
                  fy21ColData.push({ text: eleData, options:{ color: "000000", fontSize: 12, fontFace:setFontStyle, bullet:true, breakLine:true }});
                }
                if(key == fyr2){
                  fy22ColData.push({ text: eleData, options:{ color: "000000", fontSize: 12, fontFace:setFontStyle, bullet:true, breakLine:true }});
                }
                if(key == fyr3){
                  fy23ColData.push({ text: eleData, options:{ color: "000000", fontSize: 12, fontFace:setFontStyle, bullet:true, breakLine:true }});
                }
              });
            }
          }
        }
      }

      slide.addText(fyr1, { x: 1.15, y: 1.5, w: 3.7, h:0.33, fill: '808080', color: "FFFFFF", fontSize: 18, bold:true,align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText(fyr2, { x: 5.31, y: 1.5, w: 3.7, h:0.33, fill: '808080', color: "FFFFFF", fontSize: 18, bold:true,align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText(fyr3, { x: 9.47, y: 1.5, w: 3.7, h:0.33, fill: '808080', color: "FFFFFF", fontSize: 18, bold:true,align:'center', valign:"middle",fontFace:setFontStyle });

      slide.addText(leftCol1, { x: 0.09, y: 1.9, w: 0.99, h:1.5, fill: '4F81BD', color: "FFFFFF", fontSize: 11, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText(fy1ColData, { x: 1.16, y: 1.9, w: 3.7, h:1.5, fill: 'DBE5F1', color: "000000", fontSize: 12, line:{pt:'2',color:'000000'}, align:'left', valign:"middle",fontFace:setFontStyle, shrinkText:true });
      slide.addText(fy12ColData, { x: 5.32, y: 1.9, w: 3.7, h:1.5, fill: 'DBE5F1', color: "000000", fontSize: 12, line:{pt:'2',color:'000000'}, align:'left', valign:"middle",fontFace:setFontStyle, shrinkText:true });
      slide.addText(fy13ColData, { x: 9.48, y: 1.9, w: 3.7, h:1.5, fill: 'DBE5F1', color: "000000", fontSize: 12, line:{pt:'2',color:'000000'}, align:'left', valign:"middle",fontFace:setFontStyle, shrinkText:true });
  
      slide.addText(leftCol2, { x: 0.09, y: 3.5, w: 0.99, h:1.3, fill: 'b11b93', color: "FFFFFF", fontSize: 11, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText(fy21ColData, { x: 1.15, y: 3.5, w: 3.69, h:1.3, fill: 'f8d3f1', color: "000000", fontSize: 12, line:{pt:'2',color:'000000'}, align:'left', valign:"middle",fontFace:setFontStyle, shrinkText:true });
      slide.addText(fy22ColData, { x: 5.31, y: 3.5, w: 3.69, h:1.3, fill: 'f8d3f1', color: "000000", fontSize: 12, line:{pt:'2',color:'000000'}, align:'left', valign:"middle",fontFace:setFontStyle, shrinkText:true });
      slide.addText(fy23ColData, { x: 9.47, y: 3.5, w: 3.69, h:1.3, fill: 'f8d3f1', color: "000000", fontSize: 12, line:{pt:'2',color:'000000'}, align:'left', valign:"middle",fontFace:setFontStyle, shrinkText:true });
  
      slide.addText(leftCol3, { x: 0.09, y: 4.93, w: 0.99, h:1.21, fill: '9BBB59', color: "000000", fontSize: 11, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("", { x: 1.15, y: 4.93, w: 3.69, h:1.21, fill: 'EBF1DE', color: "000000", fontSize: 12, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("", { x: 5.31, y: 4.93, w: 3.69, h:1.21, fill: 'EBF1DE', color: "000000", fontSize: 12, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("", { x: 9.47, y: 4.93, w: 3.69, h:1.21, fill: 'EBF1DE', color: "000000", fontSize: 12, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
  
      slide.addText(leftCol4, { x: 0.09, y: 6.23, w: 0.99, h:0.51, fill: '808080', color: "FFFFFF", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
  
      slide.addText("< $1 M", { x: 1.15, y: 6.23, w: 1.85, h:0.17, fill: 'FFFFFF', color: "000000", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("$1 M - $2 M", { x: 1.15, y: 6.4, w: 1.85, h:0.17, fill: '808080', color: "FFFFFF", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("$2 M - $5 M", { x: 1.15, y: 6.55, w: 1.85, h:0.17, fill: 'FFFFFF', color: "000000", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("$5 M - $10 M", { x: 3, y: 6.23, w: 1.85, h:0.17, fill: 'FFFFFF', color: "000000", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("$10 M - $20 M", { x: 3, y: 6.41, w: 1.85, h:0.16, fill: 'FFFFFF', color: "000000", fontSize: 10, bold:true, line:{pt:'1',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("> $20 M", { x: 3, y: 6.57, w: 1.85, h:0.16, fill: 'FFFFFF', color: "000000", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
  
      slide.addText("< $1 M", { x: 5.31, y: 6.23, w: 1.85, h:0.17, fill: 'FFFFFF', color: "000000", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("$1 M - $2 M", { x: 5.31, y: 6.4, w: 1.85, h:0.17, fill: 'FFFFFF', color: "000000", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("$2 M - $5 M", { x: 5.31, y: 6.57, w: 1.85, h:0.17, fill: '808080', color: "FFFFFF", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("$5 M - $10 M", { x: 7.16, y: 6.23, w: 1.85, h:0.17, fill: 'FFFFFF', color: "000000", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("$10 M - $20 M", { x: 7.16, y: 6.41, w: 1.85, h:0.16, fill: 'FFFFFF', color: "000000", fontSize: 10, bold:true, line:{pt:'1',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("> $20 M", { x: 7.16, y: 6.57, w: 1.85, h:0.16, fill: 'FFFFFF', color: "000000", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
  
      slide.addText("< $1 M", { x: 9.47, y: 6.24, w: 1.85, h:0.17, fill: 'FFFFFF', color: "000000", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("$1 M - $2 M", { x: 9.47, y: 6.4, w: 1.85, h:0.17, fill: 'FFFFFF', color: "000000", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("$2 M - $5 M", { x: 9.47, y: 6.57, w: 1.85, h:0.17, fill: 'FFFFFF', color: "000000", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("$5 M - $10 M", { x: 11.32, y: 6.24, w: 1.85, h:0.17, fill: '808080', color: "FFFFFF", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("$10 M - $20 M", { x: 11.32, y: 6.41, w: 1.85, h:0.16, fill: 'FFFFFF', color: "000000", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("> $20 M", { x: 11.32, y: 6.57, w: 1.85, h:0.16, fill: 'FFFFFF', color: "000000", fontSize: 10, bold:true, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
  
      slide.addText(leftCol5, { x: 0.09, y: 6.83, w: 0.99, h:0.51, bold:true, fill: 'F79646', line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle,fontSize: 10, color: "000000" });
      slide.addText("", { x: 1.15, y: 6.83, w: 3.69, h:0.51, fill: 'FDE9D9', color: "000000", fontSize: 12, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("", { x: 5.31, y: 6.83, w: 3.69, h:0.51, fill: 'FDE9D9', color: "000000", fontSize: 12, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText("", { x: 9.47, y: 6.83, w: 3.69, h:0.51, fill: 'FDE9D9', color: "000000", fontSize: 12, line:{pt:'2',color:'000000'}, align:'center', valign:"middle",fontFace:setFontStyle });
  
      slide.addText("To be filled by the AM", { x: 1.93, y: 5.23, w: 10.38, h:1.8, fill: 'ffcc00', color: "FFFFFF", fontSize: 12, align:'center', valign:"middle",fontFace:setFontStyle, bold:true });
    }
  }
  
  ppt_14_slide(pptx,slideHeaderTitleClr,setFontStyle, resData){
    pptx.defineSlideMaster({
      title: 'QUARTERLY_PLAN_SLIDE',
      bkgd:  'ffffff'  ,
      objects: [
        { 'image': { path: require('../../../../assets/ppt_img/tata_text_logo_blue.png'), x:0.7, y:0.1, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/ppt_img/tata_logo_img_blue.png') , x:'90%', y:'0%' } }
      ]    
    });
    var slide = pptx.addSlide('QUARTERLY_PLAN_SLIDE');    
    slide.addImage({ x:0, y:0.24, w:13.33, h:7.3, path: require('../../../../assets/ppt_img/chartBgImg1.png') });
    slide.addText([
        { text: resData.heading + ' - ' + resData.post_heading ,options:{fontSize:20,fontFace:setFontStyle,color:slideHeaderTitleClr,bold:true }},
      ],{ x:0.16, y:0.9, w:12.99, h:0.35  });

    if(!this.isEmpty(resData.data)){
      var fyr1 = ''; 
      if(!this.isEmpty(resData.data.finyears)){
        fyr1 = resData.data.finyears[0];  
      }
      var fyrq1 = '';  var fyrq2 = '';  var fyrq3 = '';  var fyrq4 = '';  
      if(!this.isEmpty(resData.data.quartes)){
        fyrq1 = resData.data.quartes[0];  
        fyrq2 = resData.data.quartes[1];  
        fyrq3 = resData.data.quartes[2];  
        fyrq4 = resData.data.quartes[3];
      }

      var leftCol1 = ''; var leftCol2 = ''; var leftCol3 = ''; var leftCol4 = ''; var leftCol5 = ''; var leftCol6 = ''; var leftCol7 = '';  
      if(!this.isEmpty(resData.data.left_column)){
        leftCol1 = resData.data.left_column[0];  
        leftCol2 = resData.data.left_column[1];  
        leftCol3 = resData.data.left_column[2];  
        leftCol4 = resData.data.left_column[3];  
        leftCol5 = resData.data.left_column[4];
        leftCol6 = resData.data.left_column[5];
        leftCol7 = resData.data.left_column[6];  
      }
      var fy1stColData = [];
      if(!this.isEmpty(resData.data.triggers)){
        resData.data.triggers.forEach(eleData => {
          fy1stColData.push({ text: eleData, options:{ color: "000000", fontSize: 12, fontFace:setFontStyle, bullet:true, breakLine:true }})
        });
      }
      var fy12stColData = [];
      if(!this.isEmpty(resData.data.suggestions)){
        resData.data.suggestions.forEach(eleData => {
          fy12stColData.push({ text: eleData, options:{ color: "000000", fontSize: 12, fontFace:setFontStyle, bullet:true, breakLine:true }})
        });
      }
      slide.addText(fyr1, { x: 1.96, y: 1.3, w: 11.29, h:0.33, fill: '808080', color: "FFFFFF", fontSize: 18, bold:true,align:'center', valign:"middle",fontFace:setFontStyle });
      
      slide.addText(leftCol1, { x: 0.09, y: 1.7, w: 1.79, h:0.7, fill: '4F81BD', color: "FFFFFF", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText(fy1stColData, { x: 1.97, y: 1.7, w: 11.28, h:0.7, fill: 'DBE5F1', color: "000000", fontSize: 10, align:'left', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'}, shrinkText:true });
  
      slide.addText(leftCol2, { x: 0.09, y: 2.6, w: 1.79, h:0.7, fill: 'b30074', color: "FFFFFF", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText(fy12stColData, { x: 1.96, y: 2.6, w: 11.28, h:0.7, fill: 'DBE5F1', color: "000000", fontSize: 10, align:'left', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'}, shrinkText:true });
  
      slide.addText(fyrq1, { x: 1.96, y: 3.41, w: 2.76, h:0.33, fill: '808080', color: "FFFFFF", fontSize: 18, bold:true,align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText(fyrq2, { x: 4.81, y: 3.41, w: 2.76, h:0.33, fill: '808080', color: "FFFFFF", fontSize: 18, bold:true,align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText(fyrq3, { x: 7.65, y: 3.41, w: 2.76, h:0.33, fill: '808080', color: "FFFFFF", fontSize: 18, bold:true,align:'center', valign:"middle",fontFace:setFontStyle });
      slide.addText(fyrq4, { x: 10.49, y: 3.41, w: 2.76, h:0.33, fill: '808080', color: "FFFFFF", fontSize: 18, bold:true,align:'center', valign:"middle",fontFace:setFontStyle });
  
      slide.addText(leftCol3, { x: 0.09, y: 3.8, w: 1.79, h:0.6, fill: '9BBB59', color: "FFFFFF", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText("", { x: 1.96, y: 3.8, w: 2.76, h:0.6, fill: 'EAF1DD', color: "000000", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText("", { x: 4.81, y: 3.8, w: 2.76, h:0.6, fill: 'EAF1DD', color: "000000", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText("", { x: 7.65, y: 3.8, w: 2.76, h:0.6, fill: 'EAF1DD', color: "000000", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText("", { x: 10.5, y: 3.8, w: 2.76, h:0.6, fill: 'EAF1DD', color: "000000", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
  
      slide.addText(leftCol4, { x: 0.09, y: 4.47, w: 1.79, h:0.6, fill: 'F79646', color: "FFFFFF", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText("", { x: 1.97, y: 4.46, w: 2.76, h:0.6, fill: 'FDE9D9', color: "000000", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText("", { x: 4.81, y: 4.46, w: 2.76, h:0.6, fill: 'FDE9D9', color: "000000", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText("", { x: 7.65, y: 4.46, w: 2.76, h:0.6, fill: 'FDE9D9', color: "000000", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText("", { x: 10.5, y: 4.46, w: 2.76, h:0.6, fill: 'FDE9D9', color: "000000", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
  
      slide.addText(leftCol5, { x: 0.09, y: 5.13, w: 1.79, h:0.82, fill: '4F81BD', color: "FFFFFF", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addTable([
        [
          { text: 'PRODUCT/ SERVICE', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'4F81BD', color: 'FFFFFF'} },
          { text: '$ M - TCV', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'4F81BD', color: 'ffffff' }}
        ],[
            { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'DBE5F1', color: 'FFFFFF'} },
            { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'DBE5F1', color: 'ffffff' }}
        ],[
              { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'DBE5F1', color: 'FFFFFF'} },
              { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'DBE5F1', color: 'ffffff' }}
        ],[
          { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'DBE5F1', color: 'FFFFFF'} },
          { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'DBE5F1', color: 'ffffff' }}
        ]
      ], {  x:1.97, y:5.13, w:2.76, rowH:[0.10,0.05,0.05,0.05], fontSize:7, border:{ pt:1, color:'555555'} });
      slide.addTable([
        [
          { text: 'PRODUCT/ SERVICE', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'4F81BD', color: 'FFFFFF'} },
          { text: '$ M - TCV', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'4F81BD', color: 'ffffff' }}
        ],[
            { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'DBE5F1', color: 'FFFFFF'} },
            { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'DBE5F1', color: 'ffffff' }}
        ],[
              { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'DBE5F1', color: 'FFFFFF'} },
              { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'DBE5F1', color: 'ffffff' }}
        ],[
          { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'DBE5F1', color: 'FFFFFF'} },
          { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'DBE5F1', color: 'ffffff' }}
        ]
      ], {  x:4.81, y:5.13, w:2.76, rowH:[0.10,0.05,0.05,0.05], fontSize:7, border:{ pt:1, color:'555555'} });
      slide.addTable([
        [
          { text: 'PRODUCT/ SERVICE', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'4F81BD', color: 'FFFFFF'} },
          { text: '$ M - TCV', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'4F81BD', color: 'ffffff' }}
        ],[
            { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'DBE5F1', color: 'FFFFFF'} },
            { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'DBE5F1', color: 'ffffff' }}
        ],[
              { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'DBE5F1', color: 'FFFFFF'} },
              { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'DBE5F1', color: 'ffffff' }}
        ],[
          { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'DBE5F1', color: 'FFFFFF'} },
          { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'DBE5F1', color: 'ffffff' }}
        ]
      ], {  x:7.65, y:5.13, w:2.76, rowH:[0.10,0.05,0.05,0.05], fontSize:7, border:{ pt:1, color:'555555'} });
      slide.addTable([
        [
          { text: 'PRODUCT/ SERVICE', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'4F81BD', color: 'FFFFFF'} },
          { text: '$ M - TCV', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'4F81BD', color: 'ffffff' }}
        ],[
            { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'DBE5F1', color: 'FFFFFF'} },
            { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'DBE5F1', color: 'ffffff' }}
        ],[
              { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'DBE5F1', color: 'FFFFFF'} },
              { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'DBE5F1', color: 'ffffff' }}
        ],[
          { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true, fill:'DBE5F1', color: 'FFFFFF'} },
          { text: '', options: { valign:'middle', align:'center', fontFace:setFontStyle, bold:true,fill:'DBE5F1', color: 'ffffff' }}
        ]
      ], {  x:10.5, y:5.13, w:2.76, rowH:[0.10,0.05,0.05,0.05], fontSize:7, border:{ pt:1, color:'555555'} });
  
      slide.addText(leftCol6, { x: 0.09, y: 6.03, w: 1.79, h:0.6, fill: '00B0F0', color: "FFFFFF", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText("", { x: 1.97, y: 6.03, w: 2.76, h:0.6, fill: 'e6f8ff', color: "000000", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText("", { x: 4.81, y: 6.03, w: 2.76, h:0.6, fill: 'e6f8ff', color: "000000", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText("", { x: 7.65, y: 6.03, w: 2.76, h:0.6, fill: 'e6f8ff', color: "000000", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText("", { x: 10.5, y: 6.03, w: 2.76, h:0.6, fill: 'e6f8ff', color: "000000", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
  
      slide.addText(leftCol7, { x: 0.09, y: 6.7, w: 1.79, h:0.6, fill: '808080', color: "FFFFFF", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText("", { x: 1.97, y: 6.7, w: 2.76, h:0.6, fill: 'f2f2f2', color: "000000", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText("", { x: 4.81, y: 6.7, w: 2.76, h:0.6, fill: 'f2f2f2', color: "000000", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText("", { x: 7.65, y: 6.7, w: 2.76, h:0.6, fill: 'f2f2f2', color: "000000", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      slide.addText("", { x: 10.5, y: 6.7, w: 2.76, h:0.6, fill: 'f2f2f2', color: "000000", fontSize: 10, bold:true,align:'center', valign:"middle",fontFace:setFontStyle, line:{pt:'2',color:'000000'} });
      
      slide.addText("To be filled by the AM", { x: 2.48, y: 4.06, w: 10.38, h:2.86, fill: 'ffcc00', color: "FFFFFF", fontSize: 12, align:'center', valign:"middle",fontFace:setFontStyle, bold:true });
    }
  }

  ppt_15_slide(pptx,slideHeaderTitleClr,setFontStyle){
    pptx.defineSlideMaster({
      title: 'THANK_YOU_SLIDE',
      bkgd:  'ffffff'  ,
      objects: [
        { 'image': { path: require('../../../../assets/ppt_img/tata_text_logo_blue.png'), x:0.7, y:0.1, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/ppt_img/tata_logo_img_blue.png') , x:'90%', y:'0%' } }
      ]    
    });
    var slide = pptx.addSlide('THANK_YOU_SLIDE');    
    slide.addText('THANK YOU', { x:1.8, y:1.2,w:10, h:2.5, valign:'bottom', align:'center', fontSize:60, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });
  }

  isEmpty(object) {
    // check empty array
    if(object instanceof Array){
      return object.length > 0 ? false : true;
    } else if(object instanceof Object){ //check empty object
      if(Object.keys(object).length){
        return false;
      } else {
        return true;
      }
    } else {
      return true;
    }
  }

  insightsReportName:string;
  productAffinityMatrixGraphImg:any = "";
  insightPptGeneration(){ 

    let localData = this.common.getLocalData(0);
    this.v3PropensityService.sendUserActivity(this.common.accountId, localData['email'], localData['username'], "Home", "", "Insight Report");

    var __this = this;
    __this.commonLoader = true;
    var orignalMsg = this.common.propGridMsg;
    this.common.propGridMsg = "Generating Insights Report...This may take a minute...!";
    var accountId = this.accountId;
    console.log('accountId', accountId);
    if(this.productPropensityGridLoaderV3 == false){
      let productAffinityMatrixEle: HTMLElement;
      productAffinityMatrixEle = document.getElementsByClassName('productAffinityMatrixEle')[0] as HTMLElement;
      productAffinityMatrixEle.style.display = 'block';
      setTimeout(() => {
        htmlToImage.toPng(document.querySelector("#productAffinityMatrixGraph"))
        .then((dataUrl) => {
          console.log('dataUrl====>',dataUrl);
          this.productAffinityMatrixGraphImg = dataUrl;
          productAffinityMatrixEle.style.display = 'none';
        }).catch(function (error) {
          console.error('oops, something went wrong!', error);
          productAffinityMatrixEle.style.display = 'none';
        });
      }, 2000);
    }
    setTimeout(() => {
      this.http.get<any>(environment.api_url+ '/api/get_insight_report_data?account_id='+accountId).subscribe(
        (resData:any) => { 
          console.log('Insight Generation Started - ADP data=====>', resData);
          if(resData.status == 200){
            //console.log('Insight PPT Generation Started - ADP data=====>', resData);
            var pptData = resData.data;
            var setFontStyle = 'Trebuchet MS';
            var tblGrayBg = '404040';
            var slideHeaderTitleClr = '1267b5';//'002db3';//pptx.SchemeColor.accent1
            var titleBgColor = '974806';
            var titleBackBgColor = '5A5A5A';
            var pptx = new pptxgen();
            pptx.layout = 'LAYOUT_WIDE';
            var pptLen = Object.keys(pptData).length;
            
            if(!this.isEmpty(pptData)){
              if (pptData.hasOwnProperty('account_name')) {
                this.insightReportAccountName = pptData['account_name'];
                this.insightsReportName = pptData['account_name'];
                this.ppt_welcome_header_slide(pptx,setFontStyle);
                var tblCTmp = Object.keys(pptData).filter(obj=>{
                  return obj !== 'account_name';
                });
                var newTbl=[];
                var tblContent = tblCTmp.map((ele)=>{
                  if (ele == 'overview'){
                    newTbl.push('Company Overview');
                  } else if(ele == 'global_presence'){
                    newTbl.push('Global Presence');
                  } else if(ele == 'decision_makers'){
                    newTbl.push('IT and Business Decision Makers');
                  } else if(ele == 'business_strategy'){
                    newTbl.push('Business Strategy');
                  } else if(ele == 'business_impacts'){
                    newTbl.push('Business Impacts');
                  } else if(ele == 'opportunity_areas'){
                    newTbl.push('Opportunity Areas');
                  } else if(ele == 'digital_strategy'){
                    newTbl.push('Digital Strategy');
                  } else if(ele == 'vendor_landscape'){
                    newTbl.push('ICT and Vendor Landscape');
                  } else if(ele == 'industry_trends'){
                    newTbl.push('Industry Trends');
                  } else if(ele == 'relationship_data'){
                    newTbl.push('Relationship With Tata Comm');
                  } else if(ele == 'it_challenges'){
                    newTbl.push('IT Challenges');
                  }
                })
                this.ppt_table_of_content_slide(pptx,setFontStyle, newTbl);
              }
              for (const key in pptData) {
                if (pptData.hasOwnProperty(key)) {
                  const element = pptData[key];
                  console.log('element==>'+key, element);
                  if(key == 'account_name'){
                    this.insightReportAccountName = element;
                    this.insightsReportName = element;
                  } else if (key == 'overview'){
                    this.ppt_companyOverview_slide(pptx,setFontStyle,titleBackBgColor,titleBgColor,element);  
                  } else if(key == 'global_presence'){
                    this.ppt_globalPresense_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, element);
                  } else if(key == 'decision_makers'){
                    this.ppt_itnBusinessDecisionMakers_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, element);
                  } else if(key == 'business_strategy'){
                    this.ppt_businessStrategy_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, element);
                  } else if(key == 'business_impacts'){
                    this.ppt_businessImpact_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, element);
                  } else if(key == 'opportunity_areas'){
                    this.ppt_opportunityAreas_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, element);
                  } else if(key == 'digital_strategy'){
                    this.ppt_digitalStrategy_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, element);
                  } else if(key == 'vendor_landscape'){
                    this.ppt_ictVendors_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, element);
                  } else if(key == 'industry_trends'){
                    this.ppt_industryTrends_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, element);
                  } else if(key == 'relationship_data'){
                    this.ppt_relationshipData_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, element);
                  } else if(key == 'it_challenges'){
                    this.ppt_itChallenges_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, element);
                  }
                }
              }
              this.ppt_thanksYou_slide(pptx,slideHeaderTitleClr,setFontStyle);
              var newFileName = this.insightsReportName.replace(/[^a-z0-9\s]/gi, '').replace(/[_\s]/g, '-') +".pptx";
              pptx.writeFile(newFileName)
                .then(function(fileName){ 
                  console.log('Saved! File Name: '+fileName);
                  __this.commonLoader = false;
                  __this.common.propGridMsg = orignalMsg;
                  __this.toastr.success('', 'Insights report generated successfully!');
                })
                .catch((err:any) =>  {
                  console.log("ERROR : ",err);
                  __this.commonLoader = false;
                  __this.common.propGridMsg = orignalMsg;
                  //alert('Something went wrong...Please try again later!');
                  __this.toastr.error('', 'Something went wrong...Please try again later !');
                });      
            } else {
              __this.commonLoader = false;
              __this.common.propGridMsg = orignalMsg;
              __this.toastr.error('', 'Something went wrong...Please try again later !');
            }
          } else {
            __this.commonLoader = false;
            __this.common.propGridMsg = orignalMsg;
            __this.toastr.error('', 'Something went wrong...Please try again later !');
          }
      },(error: any) => {
        console.log('API ERROR : ',error);
        __this.commonLoader = false;
        __this.common.propGridMsg = orignalMsg;
        //alert('Something went wrong...Please try again later!');
        __this.toastr.error('', 'Something went wrong...Please try again later !');
        return false;
      });
    }, 2500);
  }
  
  ppt_welcome_header_slide(pptx,setFontStyle){
    if(this.insightReportAccountName){
      this.insightsReportName = this.insightReportAccountName;
    } else {
      this.insightsReportName = 'INSIGHT REPORT'; 
    }
    pptx.defineSlideMaster({
      title: 'MASTER_SLIDE',
      bkgd:  { path: require('../../../../assets/insight_ppt_img/insight_bg_img.jpg') }  ,
      objects: [
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_text_logo_black.png'), x:0.7, y:0.1, w: 9, h:1.3, sizing: { type:'contain', w:3, h:1.3 } } },
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_logo_img.png') , x:'90%', y:'0%' } }
      ]  
    });
    var m_names = ['January', 'February', 'March','April', 'May', 'June', 'July','August', 'September', 'October', 'November', 'December'];

    var d = new Date();
    var monthName = m_names[d.getMonth()].toUpperCase(); 
    var monthNameYrTxt = monthName +' '+d.getFullYear(); 
    var welcomeSliderName = this.insightsReportName;
    var slide = pptx.addSlide('MASTER_SLIDE');
    slide.addText(welcomeSliderName, { x:0.69, y:2.4, w:12.0, h:1.3, fontSize:54.7 , color:'ffffff', fontFace: setFontStyle});
    // slide.addText("PRESENTATION VIEW", { x:0.7, y:3.81, w:9.55, h:0.55, fontSize:28, color: 'ffffff', breakLine:true,fontFace: setFontStyle });
    slide.addText(monthNameYrTxt, { x:0.66, y:6.2, w:8.12, h:0.31, fontSize:18.7, color: 'ffffff',fontFace: setFontStyle } );
  }

  ppt_table_of_content_slide(pptx,setFontStyle, tbl_of_contentData){
    console.log(tbl_of_contentData);
    pptx.defineSlideMaster({
      title: 'TABLE_OF_CONTENT_SLIDE',
      bkgd:  { path: require('../../../../assets/insight_ppt_img/insight_bg_img.jpg') }  ,
      objects: [
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_text_logo_black.png'), x:0.7, y:0.1, w: 9, h:1.3, sizing: { type:'contain', w:3, h:1.3 } } },
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_logo_img.png') , x:'90%', y:'0%' } }
      ]    
    });
    if(tbl_of_contentData){
      var slide = pptx.addSlide('TABLE_OF_CONTENT_SLIDE');
      slide.addText('TABLE OF CONTENTS', { x:0.45, y:1.5, w:12.36, h:1, fontSize:54 , color:'ffffff', bold:true, fontFace: setFontStyle});
      var tblCtxt = tbl_of_contentData.join('\n');
      slide.addText(tblCtxt, { x:1.04, y:2.8, w:6, h:4.2, valign: 'top', fontSize:20 , color:'ffffff', bold:true, fontFace: setFontStyle,bullet: { type:'number' }});
    }
  }

  ppt_header_slide(pptx,slideHeaderTitleName,setFontStyle){
    pptx.defineSlideMaster({
      title: 'HEADER_SLIDE',
      bkgd:  { path: require('../../../../assets/insight_ppt_img/insight_bg_img.jpg') }  ,
      objects: [
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_text_logo_black.png'), x:0.7, y:0.1, w: 9, h:1.3, sizing: { type:'contain', w:3, h:1.3 } } },
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_logo_img.png') , x:'90%', y:'0%' } }
      ]    
    });
    var slide = pptx.addSlide('HEADER_SLIDE');
    slide.addText(slideHeaderTitleName, { x:0.45, y:6.23, w:12.36, h:1, fontSize:48 , color:'ffffff', bold:true, fontFace: setFontStyle});
  }

  ppt_companyOverview_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, resData){
    var borderColor = 'E36C09';
    var txtClr = '595959';
    pptx.defineSlideMaster({
      title: 'COMPANY_OVERVIEW_SLIDE',
      background: { color: "FFFFFF" },
      objects: [{ 'image': { path: require('../../../../assets/insight_ppt_img/tata_text_logo_blue.png'), x:0.1, y:0, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_logo_img_blue.png') , x:'92%', y:'0%' } }]    
    });
    if(!this.isEmpty(resData)){
      var descriptionTxt = '';
      var firmographicsTxt = { headquarter: "-",industry: "-",sub_industry: "-",num_employees: "-",turnover: "-",domain: "-" };
      var customer_segments = { business_segment: "-", regional_performance: "-", customer_segment: "-", core_competencies: "-" };
      var financial_info_segments = { operating_margin : " ", gross_margin: " ", net_profit_margin: " ", ebitda: " ", net_income: " "};
      var employee_insights = '';
      if(resData.hasOwnProperty('description')){
        descriptionTxt = resData.description; 
      }
      if(resData.hasOwnProperty('finance')){
        financial_info_segments.operating_margin = (resData.finance.operating_margin) ? resData.finance.operating_margin + "%" : ' '; 
        financial_info_segments.gross_margin = (resData.finance.gross_margin) ? resData.finance.gross_margin + "%" : '';
        financial_info_segments.net_profit_margin = (resData.finance.net_profit_margin) ? resData.finance.net_profit_margin + "%" : ' ';
        financial_info_segments.ebitda = (resData.finance.ebitda) ? resData.finance.ebitda + "%" : ' ';
        financial_info_segments.net_income = (resData.finance.net_income) ? resData.finance.net_income : ' ';
      }
      if(resData.hasOwnProperty('firmographics')){
        firmographicsTxt.headquarter = resData.firmographics.headquarter; 
        firmographicsTxt.industry = resData.firmographics.industry;
        firmographicsTxt.sub_industry = resData.firmographics.sub_industry;
        firmographicsTxt.num_employees = resData.firmographics.num_employees;
        firmographicsTxt.turnover = resData.firmographics.turnover;
        firmographicsTxt.domain = resData.firmographics.domain;
      }
      if(resData.hasOwnProperty('customer_segments')){
        customer_segments.business_segment = resData.customer_segments.business_segment;
        customer_segments.regional_performance = resData.customer_segments.regional_performance;
        customer_segments.customer_segment = resData.customer_segments.customer_segment;
        customer_segments.core_competencies = resData.customer_segments.core_competencies;
      }
      if(resData.hasOwnProperty('employee_insights')){
        employee_insights = resData.employee_insights.join(' \n'); 
      }
      this.ppt_header_slide(pptx,'COMPANY OVERVIEW',setFontStyle);  
      // 1st page - company overview
      var slide = pptx.addSlide('COMPANY_OVERVIEW_SLIDE');    
      slide.addShape( pptx.ShapeType.line, { x:0.58, y:1.24, w:12.26, h:0, lineSize:2, line: titleBackBgColor,lineHead:'oval', lineTail:'oval' });
      slide.addShape( pptx.ShapeType.roundRect, { x:3.68, y:1.15, w:5.97, h:0.19, fill: titleBackBgColor, rectRadius:10 });
      slide.addText('COMPANY OVERVIEW', { shape:pptx.ShapeType.roundRect, x:3.79, y:1.04, w:5.75, h:0.40, valign:'middle', align:'center', fontSize:20, fill: titleBgColor,color:'ffffff', fontFace: setFontStyle, bold:true, rectRadius:10, lineSize:4, line:'ffffff' });
  
      slide.addText( '', { shape:pptx.ShapeType.rect, x:0.17, y:2.01, w:13.03, h:5.33, fill: 'ffffff', shadow: { type: "outer", color: "C7C7C7",size:2, blur: 4, offset: 2, angle: 90 }}); //, line:{pt:'2',color:'C7C7C7'}
      if(resData.hasOwnProperty('company_logo')){
        slide.addImage({ path:resData.company_logo, x:0.57, y:2.2, w:1.6, h:1.6, line:{pt:'1',color: titleBgColor}, valign:'middle', align:'center' });
      }else{
        slide.addText( 'Company Logo', { shape:pptx.ShapeType.rect, x:0.57, y:2.2, w:1.6, h:1.6, fontFace: setFontStyle,fontSize:18,  color: txtClr, line:{pt:'1',color: titleBgColor}, valign:'middle', align:'center', shadow: { type: "outer", color: "C7C7C7", blur: 2, offset: 3, angle: 45 }}); 
      }
  
      slide.addText( 'COMPANY DESCRIPTION', { shape:pptx.ShapeType.rect, x:2.43, y:2.2, w:6.02, h:0.27, fontFace: setFontStyle,fontSize:16,bold:true, color: titleBgColor, line:{ pt:'1',color: titleBgColor}, valign:'middle', align:'center', charSpacing: 3 }); 
      
      slide.addImage({ path: require('../../../../assets/insight_ppt_img/hooks.png') , h:0.34, w:5.52, x:2.59, y:2.34 });
      
      slide.addText( this.getTruncatedDescription(descriptionTxt , 50), { shape:pptx.ShapeType.rect, x:2.43, y:2.53, w:6.02, h:1.26, fontFace: setFontStyle, fontSize:12, color: txtClr, line:{ pt:'1',color: titleBgColor}, valign:'top', align:'left', autoFit:true }); 

      
      slide.addText( 'REVENUE AND OTHER FINANCIAL INFORMATION', { shape:pptx.ShapeType.rect, x:0.57, y:4.01, w:7.88, h:0.27, fontFace: setFontStyle,fontSize:16,bold:true, color: titleBgColor, line:{ pt:'1',color: titleBgColor}, valign:'middle', align:'center', charSpacing: 3 }); 
      
      slide.addImage({ path: require('../../../../assets/insight_ppt_img/hooks.png') , h:0.34, w:7.23, x:0.89, y:4.17 });
      
      slide.addText( '', { shape:pptx.ShapeType.rect, x:0.57, y:4.35, w:7.88, h:2.77, fontFace: setFontStyle,fontSize:16,bold:true, color: titleBgColor, line:{ pt:'1',color: titleBgColor}, valign:'middle', align:'center', charSpacing: 3 }); 
  
      var arrBorder = [ 
        { type:'none', pt:0, color:'FFFFFF'}, 
        { type:'none', pt:0, color:'FFFFFF'}, 
        { type:'dash', pt:1, color:'717171'}, 
        { type:'none',pt:0, color:'FFFFFF'} 
      ];
  
      var arrBorderLast = [ 
        { type:'none', pt:0, color:'FFFFFF'}, 
        { type:'none', pt:0, color:'FFFFFF'}, 
        { type:'dash', pt:1, color:'FFFFFF'}, 
        { type:'none',pt:0, color:'FFFFFF'} 
      ];
  
      slide.addTable([
        [
          { text: "Operating Margin %", options: { fontSize: 12, bold:true, border:arrBorder } },
          { text: financial_info_segments.operating_margin, options: { fontFace: setFontStyle, fontSize: 12, border:arrBorder } },
        ],[
          { text: "Gross Margin %", options: { fontSize: 12, bold:true, border:arrBorder } },
          { text: financial_info_segments.gross_margin, options: { fontFace: setFontStyle, fontSize: 12, border:arrBorder } },
        ],[
          { text: "Growth In Business Over Last FY (in %)", options: { fontSize: 12, bold:true, border:arrBorder } },
          { text: financial_info_segments.net_profit_margin, options: { fontFace: setFontStyle, fontSize: 12, border:arrBorder } },
        ],[
          { text: "EBITDA Growth %", options: { fontSize: 12, bold:true, border:arrBorder } },
          { text: financial_info_segments.ebitda, options: { fontFace: setFontStyle, fontSize: 12, border:arrBorder } },
        ],[
          { text: "Net Income", options: { fontSize: 12, bold:true, border:arrBorderLast } },
          { text: financial_info_segments.net_income, options: { fontFace: setFontStyle, fontSize: 12, border:arrBorderLast } },
        ] 
      ], { x:0.60, y:4.5, w:7.8, h:2.5, color: "717171", valign:'middle', align:'left',border:{ pt:1, type:'dash', color:'FFFFFF' } });
  
      slide.addText( 'FIRMOGRAPHICS', { shape:pptx.ShapeType.rect, x:8.66, y:2.19, w:4.18, h:0.27, fontFace: setFontStyle,fontSize:16,bold:true, color: titleBgColor, line:{ pt:'1',color: titleBgColor}, valign:'middle', align:'center', charSpacing: 3 }); 
      
      slide.addImage({ path: require('../../../../assets/insight_ppt_img/hooks.png') , h:0.34, w:3.38, x:9.08, y:2.28 });
      
      slide.addText( '', { shape:pptx.ShapeType.rect, x:8.66, y:2.52, w:4.18, h:4.59, fontFace: setFontStyle,fontSize:16,bold:true, color: titleBgColor, line:{ pt:'1',color: titleBgColor}, valign:'middle', align:'center', charSpacing: 3 }); 
  
      slide.addTable([
        [
          { text: "Headquarters", options: { fontSize: 12, bold:true, border:arrBorder } },
          { text: firmographicsTxt.headquarter, options: { fontFace: setFontStyle, fontSize: 12, border:arrBorder } },
        ],[
          { text: "Industry", options: { fontSize: 12, bold:true, border:arrBorder } },
          { text: firmographicsTxt.industry, options: { fontFace: setFontStyle, fontSize: 12, border:arrBorder } },
        ],[
          { text: "Sub-industry", options: { fontSize: 12, bold:true, border:arrBorder } },
          { text: firmographicsTxt.sub_industry, options: { fontFace: setFontStyle, fontSize: 12, border:arrBorder } },
        ],[
          { text: "No. of Employees", options: { fontSize: 12, bold:true, border:arrBorder } },
          { text: firmographicsTxt.num_employees, options: { fontFace: setFontStyle, fontSize: 12, border:arrBorder } },
        ],[
          { text: "Latest Turnover (in $ Mn)", options: { fontSize: 12, bold:true, border:arrBorder } },
          { text: firmographicsTxt.turnover, options: { fontFace: setFontStyle, fontSize: 12, border:arrBorder } },
        ],[
          { text: "Domain", options: { fontSize: 12, bold:true, border:arrBorderLast } },
          { text: firmographicsTxt.domain, options: { fontFace: setFontStyle, fontSize: 12, border:arrBorderLast } },
        ] 
      ], { x:8.80, y:3.05, w:3.81, h:3.6, color: "717171", valign:'middle', align:'left',border:{ pt:1, type:'dash', color:'FFFFFF' } });
  
      // 2nd page - business segment
      if(!this.isEmpty(resData.customer_segments)) {
        var slide = pptx.addSlide('COMPANY_OVERVIEW_SLIDE');    
        this.headerSection(pptx, slide, setFontStyle, 'COMPANY OVERVIEW', titleBackBgColor, titleBgColor);
        slide.addText( '', { shape:pptx.ShapeType.rect, x:0.17, y:1.6, w:13.03, h:5.7, fill: 'ffffff', shadow: { type: "outer", color: "C7C7C7",size:2, blur: 4, offset: 2, angle: 90 }});
    
        slide.addText( 'BUSINESS AND CUSTOMER SEGMENTS', { shape:pptx.ShapeType.rect, x:0.57, y:1.7, w:12.2, h:0.3, fontFace: setFontStyle,fontSize:16,bold:true, color: titleBgColor, line:{ pt:'1',color: titleBgColor}, valign:'middle', align:'center', charSpacing: 3 }); 
        
        slide.addImage({ path: require('../../../../assets/insight_ppt_img/hooks.png') , h:0.34, w:6.1, x:3.5, y:1.85 });
        
        slide.addText( '', { shape:pptx.ShapeType.rect, x:0.57, y:2.08, w:12.2, h:5, fontFace: setFontStyle,fontSize:16,bold:true, color: titleBgColor, line:{ pt:'1',color: titleBgColor}, valign:'middle', align:'center', charSpacing: 3 }); 
        slide.addTable([
          [
            { text: "Business Segments", options: { fontFace: setFontStyle, fontSize: 12, bold:true, border:arrBorder } },
            { text: this.getTruncatedDescription(customer_segments.business_segment,30), options: { fontFace: setFontStyle, fontSize: 12, border:arrBorder } },
          ],[
            { text: "Regional Performance", options: { fontFace: setFontStyle,fontSize: 12, bold:true, border:arrBorder } },
            { text: this.getTruncatedDescription(customer_segments.regional_performance,40), options: { fontFace: setFontStyle, fontSize: 12, border:arrBorder } },
          ],[
            { text: "Customer Segments", options: { fontFace: setFontStyle, fontSize: 12, bold:true, border:arrBorder } },
            { text: this.getTruncatedDescription(customer_segments.customer_segment,40), options: { fontFace: setFontStyle, fontSize: 12, border:arrBorder } },
          ],[
            { text: "Core Competencies", options: { fontFace: setFontStyle, fontSize: 12, bold:true, border:arrBorderLast } },
            { text: this.getTruncatedDescription(customer_segments.core_competencies,40), options: { fontFace: setFontStyle, fontSize: 12, border:arrBorderLast } },
          ] 
        ], { x:0.67, y:2.10, w:12, h:4.9, color: "717171", margin:5, colW:[3,9], valign:'middle', align:'left', autoPage:true, newSlideStartY:1.0, border:{ pt:1, type:'dash', color:'FFFFFF' },  });
      }
      
      if(employee_insights != '' || !this.isEmpty(resData.competitors)){
        var slide = pptx.addSlide('COMPANY_OVERVIEW_SLIDE');    
        this.headerSection(pptx, slide, setFontStyle, 'COMPANY OVERVIEW', titleBackBgColor, titleBgColor);
        slide.addText( '', { shape:pptx.ShapeType.rect, x:0.17, y:1.6, w:13.03, h:5.7, fill: 'ffffff', shadow: { type: "outer", color: "C7C7C7",size:2, blur: 4, offset: 2, angle: 90 }});
        
        if(!this.isEmpty(resData.competitors)){
          var companyName = this.insightsReportName.toUpperCase() ;
          var competitorName = (companyName != 'INSIGHT REPORT') ? companyName +' COMPETITORS' : 'COMPETITORS';
          slide.addText( competitorName, { shape:pptx.ShapeType.rect, x:0.57, y:1.75, w:12.2, h:0.3, fontFace: setFontStyle,fontSize:16,bold:true, color: titleBgColor, line:{ pt:'1',color: titleBgColor}, valign:'middle', align:'center', charSpacing: 3 }); 
          
          slide.addImage({ path: require('../../../../assets/insight_ppt_img/hooks.png') , h:0.35, w:5.53, x:3.8, y:1.9 });
          
          slide.addText( '', { shape:pptx.ShapeType.rect, x:0.57, y:2.12, w:12.2, h:1.5, fontFace: setFontStyle,fontSize:16,bold:true, color: titleBgColor, line:{ pt:'1',color: titleBgColor}, valign:'middle', align:'center', charSpacing: 3 }); 
          resData.competitors.forEach((eleComp,indx) => {
            if(indx == 0){
              if(eleComp.hasOwnProperty('logo')){
                slide.addImage({ path:eleComp.logo, x:0.8, y:2.4, w:0.75, h:0.86, line:{pt:'1',color: titleBgColor}, valign:'middle', align:'center' });
              } else {
                slide.addText( 'Company Logo', { shape:pptx.ShapeType.rect, x:0.8, y:2.4, w:0.75, h:0.86, fontFace: setFontStyle,fontSize:9,color: '717171', line:{ pt:'1',color: titleBgColor}, valign:'middle', align:'center', }); 
              }
              slide.addText( eleComp.account_name, { x:1.64, y:2.5, h:0.55, w:0.95, fontFace: setFontStyle,fontSize:10,color: '717171', valign:'middle', align:'center', underline:true }); 
              slide.addText( [{ text: 'ASMI Link', options:{ underline:true, hyperlink: { url: eleComp.asmi_link }}} ], 
              { x:2.71, y:2.6, w:0.92, h:0.36, fontFace: setFontStyle,fontSize:10, color: '717171', valign:'middle', align:'center' }); 
            } else if(indx == 1){
              if(eleComp.hasOwnProperty('logo')){
                slide.addImage({ path:eleComp.logo, x:3.77, y:2.4, w:0.75, h:0.86, line:{pt:'1',color: titleBgColor}, valign:'middle', align:'center' });
              } else {
                slide.addText( 'Company Logo', { shape:pptx.ShapeType.rect, x:3.77, y:2.4, w:0.75, h:0.86, fontFace: setFontStyle,fontSize:9,color: '717171', line:{ pt:'1',color: titleBgColor}, valign:'middle', align:'center', }); 
              }
              slide.addText( eleComp.account_name, { x:4.59, y:2.6, h:0.55, w:0.95, fontFace: setFontStyle,fontSize:10,color: '717171', valign:'middle', align:'center', underline:true }); 
              slide.addText( [{ text: 'ASMI Link', options:{ underline:true, hyperlink: { url: eleComp.asmi_link }}} ], 
              { x:5.67, y:2.6, w:0.92, h:0.36, fontFace: setFontStyle,fontSize:10, color: '717171', valign:'middle', align:'center' }); 
            } else if(indx == 2){
              if(eleComp.hasOwnProperty('logo')){
                slide.addImage({ path:eleComp.logo, x:6.95, y:2.4, w:0.75, h:0.86, line:{pt:'1',color: titleBgColor}, valign:'middle', align:'center' });
              } else {
                slide.addText( 'Company Logo', { shape:pptx.ShapeType.rect, x:6.95, y:2.4, w:0.75, h:0.86, fontFace: setFontStyle,fontSize:9,color: '717171', line:{ pt:'1',color: titleBgColor}, valign:'middle', align:'center', }); 
              }
              slide.addText( eleComp.account_name, { x:7.79, y:2.6, h:0.55, w:0.95, fontFace: setFontStyle,fontSize:10,color: '717171', valign:'middle', align:'center', underline:true }); 
              slide.addText( [{ text: 'ASMI Link', options:{ underline:true, hyperlink: { url: eleComp.asmi_link }}} ], 
              { x:8.86, y:2.6, w:0.92, h:0.36, fontFace: setFontStyle,fontSize:10, color: '717171', valign:'middle', align:'center' }); 
            } else if(indx == 3){
              if(eleComp.hasOwnProperty('logo')){
                slide.addImage({ path:eleComp.logo, x:9.97, y:2.4, w:0.75, h:0.86, line:{pt:'1',color: titleBgColor}, valign:'middle', align:'center' });
              } else {
                slide.addText( 'Company Logo', { shape:pptx.ShapeType.rect, x:9.97, y:2.4, w:0.75, h:0.86, fontFace: setFontStyle,fontSize:9,color: '717171', line:{ pt:'1',color: titleBgColor}, valign:'middle', align:'center', }); 
              }
              slide.addText( eleComp.account_name, { x:10.79, y:2.6, h:0.55, w:0.92, fontFace: setFontStyle,fontSize:10,color: '717171', valign:'middle', align:'center', underline:true }); 
              slide.addText( [{ text: 'ASMI Link', options:{ underline:true, hyperlink: { url: eleComp.asmi_link }}} ], 
              { x:11.87, y:2.6, w:0.92, h:0.36, fontFace: setFontStyle,fontSize:10, color: '717171', valign:'middle', align:'center' }); 
            }
          });
        }

        if(employee_insights != '' && !this.isEmpty(resData.employee_insights)){
          var hdrSec = { x:0.57, y:3.8, w:12.2, h:0.3, fontFace: setFontStyle,fontSize:16,bold:true, color: titleBgColor, line:{ pt:'1',color: titleBgColor}, valign:'middle', align:'center', charSpacing: 3 };
          var hookSec = { path: require('../../../../assets/insight_ppt_img/hooks.png') , h:0.35, w:5.53, x:3.8, y:3.96 };
          var tSec = { shape:pptx.ShapeType.rect, x:0.57, y:4.18, w:12.2, h:3, fontFace: setFontStyle,fontSize:12, color: txtClr, line:{ pt:'1',color: titleBgColor}, valign:'top', align:'left', bullet:true, autoFit:true };
          if(this.isEmpty(resData.competitors)){
            hdrSec.y = 1.75;
            hookSec.y = 1.9;
            tSec.y = 2.12; tSec.h = 5;
          }
          slide.addText( 'EMPLOYEE INSIGHTS', hdrSec );
          slide.addImage(hookSec);
          slide.addText( employee_insights, tSec); 
        }

      }
    }
  }

  ppt_globalPresense_slide(pptx,setFontStyle,titleBackBgColor, titleBgColor, resData){
    pptx.defineSlideMaster({
      title: 'GLOBAL_PRESENSE_SLIDE',
      background: { color: "FFFFFF" },
      objects: [{ 'image': { path: require('../../../../assets/insight_ppt_img/tata_text_logo_blue.png'), x:0.1, y:0, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_logo_img_blue.png') , x:'92%', y:'0%' } }]    
    });
    this.ppt_header_slide(pptx,'GLOBAL PRESENCE',setFontStyle);  
    if(resData.hasOwnProperty('insights') && !this.common.isEmpty(resData.insights)){
      var slide = pptx.addSlide('GLOBAL_PRESENSE_SLIDE');    
      this.headerSection(pptx, slide, setFontStyle, 'GLOBAL PRESENCE', titleBackBgColor, titleBgColor);
      slide.addText('GLOBAL PRESENCE INSIGHTS', { x:0.17, y:1.55, w:12.53, h:0.57, valign:'middle', align:'left', fontSize:20, fontFace: setFontStyle, color: '1a73e8', bold:true, autoFit:true });
      slide.addText( '', { shape:pptx.ShapeType.rect, x:0.17, y:2.01, w:13.03, h:5.33, fill: 'ffffff', shadow: { type: "outer", color: "696969",size:2, blur: 4, offset: 3, angle: 90 }});
      var subDataCatPoints = []; var subDataCatPointsMain = [];
      var charLendPerSlide = 150; var LinesPerSlide = 24;
      resData.insights.forEach((mainsubDataEle,k) => {
        var resArr = this.splitIntoLines(mainsubDataEle, charLendPerSlide);
        if(resArr){
          for (let index = 0; index < resArr.length; index++) {
            const newLTxt = resArr[index];
            if(index == 0 && (resArr.length == 1)){
              subDataCatPoints.push({text: newLTxt, options: { fontSize:12, bullet:true, breakLine: true}});  
            }else if(index == 0){
              subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:12, bullet:{ code:"25BA" }}});  
            }else{
              if ( (index + 1) == resArr.length ) {
                subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:" "}, breakLine: true }});
              }else{
                subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:" "} }});
              }  
            }
          }
          if(k == (resData.insights.length - 1)){
            console.log('GP ===========================>'+LinesPerSlide, subDataCatPoints);
            if(subDataCatPoints){
              subDataCatPointsMain = this.chunkArr(subDataCatPoints,LinesPerSlide);
              subDataCatPoints = [];
            }
          }
        }
      });
      console.log('GP ===========================>', subDataCatPointsMain);
      if(subDataCatPointsMain){
        for (let indx = 0; indx < subDataCatPointsMain.length; indx++) {
          const elemP = subDataCatPointsMain[indx];
          if(indx == 0){
            slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.4, y:2.2, w:12.6, h:5, fontFace: setFontStyle, color: '595959', valign:'top', align:'left'});      
          }else{
            var slide = pptx.addSlide('GLOBAL_PRESENSE_SLIDE');    
            this.headerSection(pptx, slide, setFontStyle, 'GLOBAL PRESENCE', titleBackBgColor, titleBgColor);
            slide.addText('GLOBAL PRESENCE INSIGHTS', { x:0.17, y:1.55, w:12.53, h:0.57, valign:'middle', align:'left', fontSize:20, fontFace: setFontStyle, color: '1a73e8', bold:true, autoFit:true });
            slide.addText( '', { shape:pptx.ShapeType.rect, x:0.17, y:2.01, w:13.03, h:5.33, fill: 'ffffff', shadow: { type: "outer", color: "696969",size:2, blur: 4, offset: 3, angle: 90 }});
            slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.4, y:2.2, w:12.6, h:5, fontFace: setFontStyle, color: '595959', valign:'top', align:'left'});      
          }
        }
      }
      // var gpsubDataCatPoints = [];
      // if(!this.isEmpty(resData.insights)){
      //   resData.insights.forEach((gpVal,k) => {
      //     gpsubDataCatPoints.push({text: gpVal, options: { fontSize:12, bullet:true, breakLine:true }});
      //   });
      //   slide.addText(gpsubDataCatPoints, { shape:pptx.ShapeType.rect, x:0.4, y:2.2, w:12.6, h:5, fontFace: setFontStyle, color: '595959', valign:'top', align:'left'});
      // }
    }
    var slide = pptx.addSlide('GLOBAL_PRESENSE_SLIDE');    
    this.headerSection(pptx, slide, setFontStyle, 'GLOBAL PRESENCE', titleBackBgColor, titleBgColor);
    slide.addText( '', { shape:pptx.ShapeType.rect, x:0.17, y:2.01, w:13.03, h:5.33, fill: 'ffffff', shadow: { type: "outer", color: "696969",size:2, blur: 4, offset: 3, angle: 90 }});
    slide.addImage({ path: require('../../../../assets/insight_ppt_img/global_presense.png') , x:0.87, y:2.11, w:11.4, h:4.83 });
    if(!this.isEmpty(resData.data)){
      var contryData = resData.data;
      for (let index = 0; index < contryData.length; index++) {
        var regionName = contryData[index]['region'].toUpperCase();
        var strTemp = contryData[index]['region']+'\n #Office : '+contryData[index]['num_offices']+'\n#Employees : '+contryData[index]['num_employees']+'\n#Countries : '+contryData[index]['num_countries'];
        if(regionName == 'INDIA'){
          slide.addText(strTemp, { x:8.45, y:3.85, w:2.26, h:0.71, fontSize:12, bold:true, color: '000000', breakLine:true, fontFace: setFontStyle });
        } else if(regionName == 'EUROPE'){
          slide.addText(strTemp, { x:8.35, y:2.69, w:2.26, h:0.71, fontSize:12, bold:true, color: '000000', breakLine:true, fontFace: setFontStyle });
        } else if(regionName == 'MECAA'){
          slide.addText(strTemp, { x:7.03, y:3.81, w:2.26, h:0.80, fontSize:12, bold:true, color: '000000', breakLine:true, fontFace: setFontStyle });
        } else if(regionName == 'AMERICAS'){
          slide.addText(strTemp, { x:2.72, y:3.28, w:2.26, h:0.80, fontSize:12, bold:true, color: '000000', breakLine:true, fontFace: setFontStyle });
        } else if(regionName == 'APAC'){
          slide.addText(strTemp, { x:9.69, y:4.32, w:2.26, h:0.71, fontSize:12, bold:true, color: '000000', breakLine:true, fontFace: setFontStyle });
        }
      }
    }
    if(resData.hasOwnProperty('countries') && resData.countries != '' && resData.countries != 0 ){
      slide.addText( 'Global Footprint (Total Countries):' + resData.countries, { shape:pptx.ShapeType.rect, x:0.36, y:6.46, w:3.43, h:0.47, color:'FF0000', fill: 'ffffff',fontSize:12, fontFace: setFontStyle, bold:true, line:{ pt:'1', color: titleBackBgColor}});
    }
  }

  ppt_itnBusinessDecisionMakers_slide(pptx,setFontStyle,titleBackBgColor, titleBgColor, resData){
    pptx.defineSlideMaster({
      title: 'IT_AND_BUSINESS_DECISION_MAKERS_SLIDE',
      bkgd:  'ffffff'  ,
      objects: [{ 'image': { path: require('../../../../assets/insight_ppt_img/tata_text_logo_blue.png'), x:0.1, y:0, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_logo_img_blue.png') , x:'92%', y:'0%' } }]    
    });
    var tableData = resData;
    if(!this.isEmpty(tableData)){
        this.ppt_header_slide(pptx,'IT & BUSINESS DECISION MAKERS',setFontStyle);  
        var slide = pptx.addSlide('IT_AND_BUSINESS_DECISION_MAKERS_SLIDE');    
        this.headerSection(pptx, slide, setFontStyle, 'IT & BUSINESS DECISION MAKERS', titleBackBgColor, titleBgColor);
        var tableArr = [];
        var tableArrTEST = []; var tableArrTemp = [];
        var tableColArr = [];
        var colKey = [];
        for (const key in tableData) {
          if (tableData.hasOwnProperty(key)) {
            const elementRowCol = tableData[key];
            if(key == 'columns'){
              for (const keyCol in elementRowCol) {
                if (elementRowCol.hasOwnProperty(keyCol)) {
                  colKey.push(keyCol);
                  var colTempArr = { text: elementRowCol[keyCol], options:{ valign:'middle',align:'center', fontFace: setFontStyle, fontSize: 10,color:'ffffff',fill:'BA5911', bold:true } };
                  tableColArr.push(colTempArr);                  
                }
              }
              tableArr.push(tableColArr);
            } 
            if(key == 'rows'){
              var pageSize = 1000000;
              if(elementRowCol.length >= pageSize){
                var pageCount =  Math.ceil(elementRowCol.length / pageSize);
                console.log('pageCount===>',pageCount);
                for (let pg = 1; pg <= pageCount; pg++) {
                  var page = pg;                  
                  //console.log('page===>',page);
                  tableArrTEST.push(tableColArr);
                  elementRowCol.forEach((eleRow,j) => {
                    var rowTempArr = [];
                    if (j >= pageSize * (page - 1) && j < pageSize * page){
                      var rowTempArr = [];
                      if (j % 2) { // even
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'left', fontFace: setFontStyle, fontSize: 10, color:'000000',fill:'FBE4D4' }});
                        }
                      }else{  // odd
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'left', fontFace: setFontStyle, fontSize: 10, color:'000000',fill:'ffffff' }});
                        }
                      }
                      if(rowTempArr){
                        tableArrTEST.push(rowTempArr);
                      }
                    }
                  });  
                  if(tableArrTEST){
                    tableArrTemp.push(tableArrTEST);   
                    tableArrTEST = [];           
                  }
                }
              } else {
                elementRowCol.forEach((eleRow,j) => {
                  var rowTempArr = [];
                  if (j % 2) { // even
                    for (let index = 0; index < colKey.length; index++) {
                      const Ckey = colKey[index];
                      rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'left', fontFace: setFontStyle, fontSize: 10, color:'000000',fill:'FBE4D4' }});
                    }
                  }else{  // odd
                    for (let index = 0; index < colKey.length; index++) {
                      const Ckey = colKey[index];
                      rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'left', fontFace: setFontStyle, fontSize: 10, color:'000000',fill:'FFFFFF' }});
                    }
                  }
                  tableArr.push(rowTempArr);
                });
              }
            }
          }
        }
        
        if(!this.isEmpty(tableArrTemp)){
          for (let k = 0; k < tableArrTemp.length; k++) {
            const eleTBL = tableArrTemp[k];
            if(k==0){
              slide.addTable(eleTBL, { x:0.39, y:1.68, w:12.55, margin:[2,2,5,5], valign:'middle', align:'center', border:{ pt:1, color:'F4BC92' }, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true });
            }else{
              var slide = pptx.addSlide('IT_AND_BUSINESS_DECISION_MAKERS_SLIDE');    
              this.headerSection(pptx, slide, setFontStyle, 'IT & BUSINESS DECISION MAKERS', titleBackBgColor, titleBgColor);
              slide.addTable(eleTBL, { x:0.39, y:1.68, w:12.55, margin:[2,2,5,5], valign:'middle', align:'center', border:{ pt:1, color:'F4BC92' }, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true });
            }
          }
        } else if (!this.isEmpty(tableArr)){
          slide.addTable(tableArr, { x:0.39, y:1.68, w:12.55, margin:[2,2,5,5], valign:'middle', align:'center', border:{ pt:1, color:'F4BC92' }, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true });
        }
    }
  }

  ppt_businessStrategy_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, resData){
    pptx.defineSlideMaster({ 
      title: 'BUSINESS_STRATEGY_SLIDE', bkgd:  'ffffff'  ,
      objects: [{ 'image': { path: require('../../../../assets/insight_ppt_img/tata_text_logo_blue.png'), x:0.1, y:0, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_logo_img_blue.png') , x:'92%', y:'0%' } }]    
    });
    this.ppt_header_slide(pptx,'BUSINESS STRATEGY',setFontStyle);  
    var slide = pptx.addSlide('BUSINESS_STRATEGY_SLIDE');    
    this.headerSection(pptx, slide, setFontStyle, 'BUSINESS STRATEGY', titleBackBgColor, titleBgColor = '045F6F');
    var Customer_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_cp_img_bg.png');
    var Growth_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_gp_img_bg.png');
    var Organizational_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_op_img_bg.png');
    var Internal_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_ip_img_bg.png');
    var cp_Clr = '3D86C6'; var op_Clr = '1D4364'; var gp_Clr = '8BB6DD'; var ip_Clr = '2C6496';var fu_Clr = '1D4364';var Region_Clr = '1D4364';var Sus_Clr = '1D4364';
    var cp_Clr_main = '3D86C6'; var op_Clr_main = '1D4364'; var gp_Clr_main = '8BB6DD'; var ip_Clr_main = '2C6496';
    var disabledTxtClr = 'D8D8D8';
    if(!this.isEmpty(resData)){
      if(resData.active_cat){
        if(resData.active_cat.Customer_Perspective) {
          Customer_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_cp_img_bg.png'); 
        } else {
          Customer_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_cp_img_bg_gray.png');
          cp_Clr = 'D8D8D8';
        }

        if(resData.active_cat.Organizational_Perspective) {
          Organizational_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_op_img_bg.png'); 
        } else { 
          Organizational_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_op_img_bg_gray.png'); 
          op_Clr = 'D8D8D8';
        }

        if(resData.active_cat.Growth_Perspective) { 
          Growth_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_gp_img_bg.png'); 
        } else {
          Growth_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_gp_img_bg_gray.png'); 
          gp_Clr = 'D8D8D8';
        } 

        if(resData.active_cat.Internal_Perspective) {
          Internal_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_ip_img_bg.png'); 
        } else {
          Internal_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_ip_img_bg_gray.png'); 
          ip_Clr = 'D8D8D8'; 
        } 

        if(resData.active_cat['Future_Outlook/_Vision']) {
          //Customer_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_cp_img_bg.png'); 
        } else {
          //Customer_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_cp_img_bg_gray.png');
          fu_Clr = 'D8D8D8';
        }

        if(resData.active_cat.Region) {
          //Customer_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_cp_img_bg.png'); 
        } else {
          //Customer_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_cp_img_bg_gray.png');
          Region_Clr = 'D8D8D8';
        }

        if(resData.active_cat.Sustainability) {
          //Customer_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_cp_img_bg.png'); 
        } else {
          //Customer_Perspective_path = require('../../../../assets/insight_ppt_img/business_strategy_cp_img_bg_gray.png');
          Sus_Clr = 'D8D8D8';
        }
      }
      slide.addImage({ path: Customer_Perspective_path, x:4.5, y:1.5, w:2.1, h:2.1}); 
      slide.addImage({ path: Organizational_Perspective_path, x:6.6, y:1.5, w:2.1, h:2.1 }); 
      slide.addImage({ path: Growth_Perspective_path, x:6.6, y:3.6, w:2.1, h:2.1 }); 
      slide.addImage({ path: Internal_Perspective_path, x:4.5, y:3.6, w:2.1, h:2.1 }); 

      slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_strategy_cp_img.png'), x:5.1, y:2.6, w:0.63, h:0.52 }); 
      slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_strategy_op_img.png'), x:7.49, y:2.6, w:0.63, h:0.59 }); 
      slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_strategy_gp_img.png'), x:7.49, y:4.2, w:0.56, h:0.56 }); 
      slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_strategy_ip_img.png'), x:5.1, y:4.2, w:0.71, h:0.37 }); 
      slide.addText('BUSINESS STRATEGY', { x:5.9, y:3.3,w:1.56, h:0.77, valign:'middle', align:'center', fontSize:14, fontFace: setFontStyle, color:'3F3F3F', bold:true, autoFit:true });
      if(!this.isEmpty(resData.status)){
        var mainCat = resData.status;
        for (let index = 0; index < mainCat.length; index++) {
          const mainCategoryPoints = mainCat[index];
          if(mainCategoryPoints.category == 'Customer Perspective'){
            slide.addText('CUSTOMER PERSPECTIVE', { x:0.45, y:1.55,w:3.4, h:0.27, valign:'middle', align:'center', fontSize:14, fontFace: setFontStyle, color: cp_Clr, bold:true, autoFit:true, charSpacing:2 });
            var subCatPoints = [];
            var subCatLen = Object.keys(mainCategoryPoints.sub_categories).length;
            mainCategoryPoints.sub_categories.forEach((mainsubEle,j) => {
              var subCatTxtClr = (mainsubEle.active == true) ? '000000' : disabledTxtClr;
              subCatPoints.push({ text: mainsubEle.sub_category, options: { fontSize:12, color:subCatTxtClr }});
              if((subCatLen-1) != j){
                subCatPoints.push({ text: '-------------------', options: { shape: pptx.ShapeType.line, x:1.12, y:2.43, w:2.33, h:0, valign:'middle', align:'center', lineSize:4, line: '595959', fontSize:12 }});
              }
            });
            slide.addText(subCatPoints, { x:0.3, y:1.9,w:3.95, h:2.1, valign:'top', align:'center', fontFace: setFontStyle, color:'000000', autoFit:true });
          } else if(mainCategoryPoints.category == 'Internal Perspective'){
            slide.addText('INTERNAL PERSPECTIVE', { x:0.26, y:2.9,w:4.05, h:0.27, valign:'middle', align:'center', fontSize:14, fontFace: setFontStyle, color: ip_Clr, bold:true, autoFit:true, charSpacing:2 }); 
            var subCatPoints = [];            var subCatLen = Object.keys(mainCategoryPoints.sub_categories).length;
            mainCategoryPoints.sub_categories.forEach((mainsubEle,j) => {
              var subCatTxtClr = (mainsubEle.active == true) ? '000000' : disabledTxtClr;
              subCatPoints.push({ text: mainsubEle.sub_category, options: { fontSize:12, color:subCatTxtClr }});
              if((subCatLen-1) != j){
                subCatPoints.push({ text: '-------------------', options: { shape: pptx.ShapeType.line, x:0.26, y:2.43, w:2.33, h:0, valign:'middle', align:'center', lineSize:4, line: '595959', fontSize:12 }});
              }
            });
            slide.addText(subCatPoints, { x:0.3, y:3.20, w:3.95, h:2.8, valign:'top', align:'center', fontFace: setFontStyle, color:'000000', autoFit:true });
          } else if(mainCategoryPoints.category == 'Organizational Perspective'){
            slide.addText('ORGANIZATIONAL PERSPECTIVE', { x:0.45, y:5.5, w:3.13, h:0.27, valign:'middle', align:'center', fontSize:14, fontFace: setFontStyle, color: op_Clr, bold:true, autoFit:true, charSpacing:2 });
            var subCatPoints = [];
            var subCatLen = Object.keys(mainCategoryPoints.sub_categories).length;
            mainCategoryPoints.sub_categories.forEach((mainsubEle,j) => {
              var subCatTxtClr = (mainsubEle.active == true) ? '000000' : disabledTxtClr;
              subCatPoints.push({ text: mainsubEle.sub_category, options: { fontSize:12, color:subCatTxtClr }});
              if((subCatLen-1) != j){
                subCatPoints.push({ text: '-------------------', options: { shape: pptx.ShapeType.line, x:1.12, y:2.43, w:2.33, h:0, valign:'middle', align:'center', lineSize:4, line: '595959', fontSize:12 }});
              }
            });
            slide.addText(subCatPoints, { x:0.45, y:6, w:3.95, h:2.8,valign:'top', align:'center', fontFace: setFontStyle, color:'000000', autoFit:true });
          }else if(mainCategoryPoints.category == 'Growth Perspective'){
            slide.addText('GROWTH PERSPECTIVE', { x:8.79, y:1.55, w:4.45, h:0.27, valign:'middle', align:'center', fontSize:14, fontFace: setFontStyle, color: gp_Clr, bold:true, autoFit:true, charSpacing:2 });
            var subCatPoints = [];
            var subCatLen = Object.keys(mainCategoryPoints.sub_categories).length;
            mainCategoryPoints.sub_categories.forEach((mainsubEle,j) => {
              var subCatTxtClr = (mainsubEle.active == true) ? '000000' : disabledTxtClr;
              subCatPoints.push({ text: mainsubEle.sub_category, options: { fontSize:12, color:subCatTxtClr }});
              if((subCatLen-1) != j){
                subCatPoints.push({ text: '-------------------', options: { shape: pptx.ShapeType.line, x:1.12, y:2.43, w:2.33, h:0, valign:'middle', align:'center', lineSize:4, line: '595959', fontSize:12 }});
              }
            });
            slide.addText(subCatPoints, { x:9.2, y:1.85, w:3.95, h:2.1,  valign:'top', align:'center', fontFace: setFontStyle, color:'000000', autoFit:true });
          } else if(mainCategoryPoints.category == 'Region'){
            slide.addText('REGION', { x:8.9, y:3.8, w:4.45, h:0.27, valign:'middle', align:'center', fontSize:14, fontFace: setFontStyle, color: Region_Clr, bold:true, autoFit:true, charSpacing:2 });
            var subCatPoints = [];
            var subCatLen = Object.keys(mainCategoryPoints.sub_categories).length;
            mainCategoryPoints.sub_categories.forEach((mainsubEle,j) => {
              var subCatTxtClr = (mainsubEle.active == true) ? '000000' : disabledTxtClr;
              subCatPoints.push({ text: mainsubEle.sub_category, options: { fontSize:12, color:subCatTxtClr }});
              if((subCatLen-1) != j){
                subCatPoints.push({ text: '-------------------', options: { shape: pptx.ShapeType.line, x:1.12, y:2.43, w:2.33, h:0, valign:'middle', align:'center', lineSize:4, line: '595959', fontSize:12 }});
              }
            });
            slide.addText(subCatPoints, { x:9.2, y:4.1, w:3.95, h:2.1, valign:'top', align:'center', fontFace: setFontStyle, color:'000000', autoFit:true });
          }else if(mainCategoryPoints.category == 'Sustainability'){
            slide.addText('SUSTAINABILITY', { x:8.79, y:6.5, w:4.45, h:0.27, valign:'middle', align:'center', fontSize:14, fontFace: setFontStyle, color: Sus_Clr, bold:true, autoFit:true, charSpacing:2 });
            var subCatPoints = [];
            var subCatLen = Object.keys(mainCategoryPoints.sub_categories).length;
            mainCategoryPoints.sub_categories.forEach((mainsubEle,j) => {
              var subCatTxtClr = (mainsubEle.active == true) ? '000000' : disabledTxtClr;
              subCatPoints.push({ text: mainsubEle.sub_category, options: { fontSize:12, color:subCatTxtClr }});
              if((subCatLen-1) != j){
                subCatPoints.push({ text: '-------------------', options: { shape: pptx.ShapeType.line, x:1.12, y:2.43, w:2.33, h:0, valign:'middle', align:'center', lineSize:4, line: '595959', fontSize:12 }});
              }
            });
            slide.addText(subCatPoints, { x:8.8, y:6.8, w:3.95, h:2.1, valign:'top', align:'center', fontFace: setFontStyle, color:'000000', autoFit:true });
          }else if(mainCategoryPoints.category == 'Future Outlook/ Vision'){
            slide.addText('FUTURE OUTLOOK/ VISION', { x:5.0, y:6.20, w:4.45, h:0.27, valign:'middle', align:'center', fontSize:14, fontFace: setFontStyle, color: fu_Clr, bold:true, autoFit:true, charSpacing:2 });
            var subCatPoints = [];
            var subCatLen = Object.keys(mainCategoryPoints.sub_categories).length;
            mainCategoryPoints.sub_categories.forEach((mainsubEle,j) => {
              var subCatTxtClr = (mainsubEle.active == true) ? '000000' : disabledTxtClr;
              subCatPoints.push({ text: mainsubEle.sub_category, options: { fontSize:12, color:subCatTxtClr }});
              if((subCatLen-1) != j){
                subCatPoints.push({ text: '-------------------', options: { shape: pptx.ShapeType.line, x:1.12, y:2.43, w:2.33, h:0, valign:'middle', align:'center', lineSize:4, line: '595959', fontSize:12 }});
              }
            });
            slide.addText(subCatPoints, { x:5.0, y:6.55, w:3.95, h:2.1, valign:'top', align:'center', fontFace: setFontStyle, color:'000000', autoFit:true });
          }
        }
      }

      if(!this.isEmpty(resData.insights)){
        var LinesPerSlide = 12;
        var charLendPerSlide = 120; // 109 or 125
        var insightSubData = resData.insights;
        for (let index = 0; index < insightSubData.length; index++) {
          const insightBsdata = insightSubData[index];
          
          if(insightBsdata.category ==  'Customer Perspective') {
            // New Logic
            if(!this.isEmpty(insightBsdata.sub_categories)){
              insightBsdata.sub_categories.forEach((mainsubEle,j) => {
                var slide = pptx.addSlide('BUSINESS_STRATEGY_SLIDE');    
                slide.addText('BUSINESS STRATEGY: CUSTOMER PERSPECTIVE', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: cp_Clr_main, bold:true, autoFit:true });
                slide.addImage({path:require('../../../../assets/insight_ppt_img/business_strategy_cp_clr_img.png'),x:6.35,y:1.53,w:0.63,h:0.52}); 
                slide.addShape( pptx.ShapeType.rect , { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: cp_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:cp_Clr_main });
                slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:2.8, y:2.14, w:7.5, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: cp_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });
                
                if(!this.isEmpty(mainsubEle.insight_data)){
                  // var heading = "";
                  // var finalInsightArr = [];
                  // var subDataCatPointsFinal = []; var subDataCatPoints = [];
                  // var countH = 1;
                  // mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                  //   var firstChar = mainsubDataEle.insight.charAt(0);
                  //   if ((mainsubDataEle.insight) && (firstChar == '•')) {
                  //     if(heading){
                  //       finalInsightArr.push(heading);
                  //       heading = "";
                  //       countH = 1;
                  //     }
                  //     heading = mainsubDataEle.insight;
                  //   } else if((mainsubDataEle.insight) && (firstChar == 'o')) {
                  //     heading = heading + ' ' + countH +') '+ mainsubDataEle.insight;
                  //     countH++;
                  //   } else if(heading){
                  //     finalInsightArr.push(heading);
                  //     heading = "";
                  //     countH = 1;
                  //     finalInsightArr.push(mainsubDataEle.insight);  
                  //   } else {
                  //     finalInsightArr.push(mainsubDataEle.insight);
                  //   }
                  // });
                  //console.log('finalInsightArr===========================>', finalInsightArr);

                  var subDataCatPoints = []; var subDataCatPointsMain = [];
                  mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                    var resArr = this.splitIntoLines(mainsubDataEle.insight, charLendPerSlide);
                    if(resArr){
                      for (let index = 0; index < resArr.length; index++) {
                        const newLTxt = resArr[index];
                        if(index == 0 && (resArr.length == 1)){
                          subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:"25BA" }, breakLine: true}});  
                        }else if(index == 0){
                          subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:"25BA" }}});  
                        }else{
                          if ( (index + 1) == resArr.length ) {
                            subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:" "}, breakLine: true }});
                          }else{
                            subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:" "} }});
                          } 
                        }
                      }
                      if(k == (mainsubEle.insight_data.length - 1)){
                        console.log('subDataCatPoints CP ===========================>'+LinesPerSlide, subDataCatPoints);
                        if(subDataCatPoints){
                          subDataCatPointsMain = this.chunkArr(subDataCatPoints,LinesPerSlide);
                          subDataCatPoints = [];
                        }
                      }
                    }
                  });
                  console.log('subDataCatPointsMain CP ===========================>', subDataCatPointsMain);
                  if(subDataCatPointsMain){
                    for (let indx = 0; indx < subDataCatPointsMain.length; indx++) {
                      const elemP = subDataCatPointsMain[indx];
                      if(indx == 0){
                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }else{
                        var slide = pptx.addSlide('BUSINESS_STRATEGY_SLIDE');    
                        slide.addText('BUSINESS STRATEGY: CUSTOMER PERSPECTIVE', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: cp_Clr_main, bold:true, autoFit:true });
                        slide.addImage({path:require('../../../../assets/insight_ppt_img/business_strategy_cp_clr_img.png'),x:6.35,y:1.53,w:0.63,h:0.52}); 
                        slide.addShape( pptx.ShapeType.rect , { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: cp_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:cp_Clr_main });
                        slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:2.8, y:2.14, w:7.5, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: cp_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });
                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }
                    }
                  }                
                }
              });
            }
            // Old Logic
            // if(!this.isEmpty(insightBsdata.sub_categories)){
            //   insightBsdata.sub_categories.forEach((mainsubEle,j) => {
            //     var slide = pptx.addSlide('BUSINESS_STRATEGY_SLIDE');    
            //     slide.addText('BUSINESS STRATEGY: CUSTOMER PERSPECTIVE', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: cp_Clr_main, bold:true, autoFit:true });
            //     slide.addImage({path:require('../../../../assets/insight_ppt_img/business_strategy_cp_clr_img.png'),x:6.35,y:1.53,w:0.63,h:0.52}); 
            //     slide.addShape( pptx.ShapeType.rect , { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: cp_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:cp_Clr_main });
            //     slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:3.8, y:2.14, w:6, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: cp_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });
            //     var subDataCatPoints = [];
            //     if(!this.isEmpty(mainsubEle.insight_data)){
            //       mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
            //         subDataCatPoints.push({text: mainsubDataEle.insight, options: { fontSize:14, bullet:{ code:"25BA" }}});
            //       });
            //       slide.addText(subDataCatPoints, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});
            //     }
            //   });
            // }
          } else if(insightBsdata.category == 'Internal Perspective'){
            if(!this.isEmpty(insightBsdata.sub_categories)){
              insightBsdata.sub_categories.forEach((mainsubEle,j) => {
                var slide = pptx.addSlide('BUSINESS_STRATEGY_SLIDE');    
                slide.addText('BUSINESS STRATEGY: INTERNAL PERSPECTIVE', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: ip_Clr_main, bold:true, autoFit:true });
                slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_strategy_ip_clr_img.png'), x:6.32, y:1.6, w:0.7, h:0.37 }); 
                slide.addShape( pptx.ShapeType.rect, { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: ip_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:ip_Clr_main });
                
                slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:2.8, y:2.14, w:7.5, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: ip_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });
                //NEW CODE START
                if(!this.isEmpty(mainsubEle.insight_data)){
                  var subDataCatPoints = []; var subDataCatPointsMain = [];
                  mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                    var resArr = this.splitIntoLines(mainsubDataEle.insight, charLendPerSlide);
                    if(resArr){
                      for (let index = 0; index < resArr.length; index++) {
                        const newLTxt = resArr[index];
                        if(index == 0 && (resArr.length == 1)){
                          subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:"25BA" }, breakLine: true}});  
                        }else if(index == 0){
                          subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:"25BA" }}});  
                        }else{
                          if ( (index + 1) == resArr.length ) {
                            subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:" "}, breakLine: true }});
                          }else{
                            subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:" "} }});
                          }   
                        }
                      }
                      if(k == (mainsubEle.insight_data.length - 1)){
                        console.log('subDataCatPoints IP ===========================>'+LinesPerSlide, subDataCatPoints);
                        if(subDataCatPoints){
                          subDataCatPointsMain = this.chunkArr(subDataCatPoints,LinesPerSlide);
                          subDataCatPoints = [];
                        }
                      }
                    }
                  });
                  console.log('subDataCatPointsMain IP ===========================>', subDataCatPointsMain);
                  if(subDataCatPointsMain){
                    for (let indx = 0; indx < subDataCatPointsMain.length; indx++) {
                      const elemP = subDataCatPointsMain[indx];
                      if(indx == 0){
                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }else{
                        var slide = pptx.addSlide('BUSINESS_STRATEGY_SLIDE');    
                        slide.addText('BUSINESS STRATEGY: INTERNAL PERSPECTIVE', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: ip_Clr_main, bold:true, autoFit:true });
                        slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_strategy_ip_clr_img.png'), x:6.32, y:1.6, w:0.7, h:0.37 }); 
                        slide.addShape( pptx.ShapeType.rect, { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: ip_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:ip_Clr_main });
                        
                        slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:2.8, y:2.14, w:7.5, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: ip_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });
                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }
                    }
                  }                
                }
                //NEW CODE END
                // OLD CODE
                // var subDataCatPoints = [];
                // if(!this.isEmpty(mainsubEle.insight_data)){
                //   mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                //     subDataCatPoints.push({text: mainsubDataEle.insight, options: { fontSize:14, bullet:{ code:"25BA" }}});
                //   });
                //   slide.addText(subDataCatPoints, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});
                // }
              });
            }
          } else if(insightBsdata.category == 'Growth Perspective'){
            if(!this.isEmpty(insightBsdata.sub_categories)){
              insightBsdata.sub_categories.forEach((mainsubEle,j) => {
                var slide = pptx.addSlide('BUSINESS_STRATEGY_SLIDE');    
                slide.addText('BUSINESS STRATEGY: GROWTH PERSPECTIVE', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: gp_Clr_main, bold:true, autoFit:true });
                slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_strategy_gp_clr_img.png'), x:6.39, y:1.54, w:0.49, h:0.49 }); 
                slide.addShape( pptx.ShapeType.rect, { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: gp_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:gp_Clr_main });
                
                slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:2.8, y:2.14, w:7.5, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: gp_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                //NEW CODE START
                if(!this.isEmpty(mainsubEle.insight_data)){
                  var subDataCatPoints = []; var subDataCatPointsMain = [];
                  mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                    var resArr = this.splitIntoLines(mainsubDataEle.insight, charLendPerSlide);
                    if(resArr){
                      for (let index = 0; index < resArr.length; index++) {
                        const newLTxt = resArr[index];
                        if(index == 0 && (resArr.length == 1)){
                          subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:"25BA" }, breakLine: true}});  
                        }else if(index == 0){
                          subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:"25BA" }}});  
                        }else{
                          if ( (index + 1) == resArr.length ) {
                            subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:" "}, breakLine: true }});
                          }else{
                            subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:" "} }});
                          }  
                        }
                      }
                      if(k == (mainsubEle.insight_data.length - 1)){
                        console.log('subDataCatPoints GP ===========================>'+LinesPerSlide, subDataCatPoints);
                        if(subDataCatPoints){
                          subDataCatPointsMain = this.chunkArr(subDataCatPoints,LinesPerSlide);
                          subDataCatPoints = [];
                        }
                      }
                    }
                  });
                  console.log('subDataCatPointsMain GP ===========================>', subDataCatPointsMain);
                  if(subDataCatPointsMain){
                    for (let indx = 0; indx < subDataCatPointsMain.length; indx++) {
                      const elemP = subDataCatPointsMain[indx];
                      if(indx == 0){
                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }else{
                        var slide = pptx.addSlide('BUSINESS_STRATEGY_SLIDE');    
                        slide.addText('BUSINESS STRATEGY: GROWTH PERSPECTIVE', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: gp_Clr_main, bold:true, autoFit:true });
                        slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_strategy_gp_clr_img.png'), x:6.39, y:1.54, w:0.49, h:0.49 }); 
                        slide.addShape( pptx.ShapeType.rect, { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: gp_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:gp_Clr_main });
                        
                        slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:2.8, y:2.14, w:7.5, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: gp_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }
                    }
                  }                
                }
                //NEW CODE END
                // Old Code
                // var subDataCatPoints = [];
                // if(!this.isEmpty(mainsubEle.insight_data)){
                //   mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                //     subDataCatPoints.push({text: mainsubDataEle.insight, options: { fontSize:14, bullet:{ code:"25BA" }}});
                //   });
                //   slide.addText(subDataCatPoints, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25}); 
                // }
              });
            }
          } else if(insightBsdata.category == 'Organizational Perspective'){
            if(!this.isEmpty(insightBsdata.sub_categories)){
              insightBsdata.sub_categories.forEach((mainsubEle,j) => {
                var slide = pptx.addSlide('BUSINESS_STRATEGY_SLIDE');    
                slide.addText('BUSINESS STRATEGY: ORGANIZATIONAL PERSPECTIVE', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: op_Clr_main, bold:true, autoFit:true });
                slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_strategy_op_clr_img.png'), x:6.35, y:1.51, w:0.62, h:0.57 }); 
                slide.addShape( pptx.ShapeType.rect, { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: op_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:op_Clr_main });
                
                slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:2.8, y:2.14, w:7.5, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: op_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                //NEW CODE START
                if(!this.isEmpty(mainsubEle.insight_data)){
                  var subDataCatPoints = []; var subDataCatPointsMain = [];
                  mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                    var resArr = this.splitIntoLines(mainsubDataEle.insight, charLendPerSlide);
                    if(resArr){
                      for (let index = 0; index < resArr.length; index++) {
                        const newLTxt = resArr[index];
                        if(index == 0 && (resArr.length == 1)){
                          subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:"25BA" }, breakLine: true}});  
                        }else if(index == 0){
                          subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:"25BA" }}});  
                        }else{
                          if ( (index + 1) == resArr.length ) {
                            subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:" "}, breakLine: true }});
                          }else{
                            subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:" "} }});
                          }  
                        }
                      }
                      if(k == (mainsubEle.insight_data.length - 1)){
                        console.log('subDataCatPoints OP ===========================>'+LinesPerSlide, subDataCatPoints);
                        if(subDataCatPoints){
                          subDataCatPointsMain = this.chunkArr(subDataCatPoints,LinesPerSlide);
                          subDataCatPoints = [];
                        }
                      }
                    }
                  });
                  console.log('subDataCatPointsMain OP ===========================>', subDataCatPointsMain);
                  if(subDataCatPointsMain){
                    for (let indx = 0; indx < subDataCatPointsMain.length; indx++) {
                      const elemP = subDataCatPointsMain[indx];
                      if(indx == 0){
                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }else{
                        var slide = pptx.addSlide('BUSINESS_STRATEGY_SLIDE');    
                        slide.addText('BUSINESS STRATEGY: ORGANIZATIONAL PERSPECTIVE', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: op_Clr_main, bold:true, autoFit:true });
                        slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_strategy_op_clr_img.png'), x:6.35, y:1.51, w:0.62, h:0.57 }); 
                        slide.addShape( pptx.ShapeType.rect, { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: op_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:op_Clr_main });
                        
                        slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:2.8, y:2.14, w:7.5, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: op_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }
                    }
                  }                
                }
                //NEW CODE END
                // Old Code
                // var subDataCatPoints = [];
                // if(!this.isEmpty(mainsubEle.insight_data)){
                //   mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                //     subDataCatPoints.push({text: mainsubDataEle.insight, options: { fontSize:14, bullet:{ code:"25BA" }}});
                //   });
                //   slide.addText(subDataCatPoints, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});
                // }
              });
            }
          }else if(insightBsdata.category == 'Region'){
            if(!this.isEmpty(insightBsdata.sub_categories)){
              insightBsdata.sub_categories.forEach((mainsubEle,j) => {
                var slide = pptx.addSlide('BUSINESS_STRATEGY_SLIDE');    
                slide.addText('BUSINESS STRATEGY: REGION', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: op_Clr_main, bold:true, autoFit:true });
                slide.addImage({ path: require('../../../../assets/images/v3/region.svg'), x:6.35, y:1.51, w:0.62, h:0.57 }); 
                slide.addShape( pptx.ShapeType.rect, { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: op_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:op_Clr_main });
                
                slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:2.8, y:2.14, w:7.5, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: op_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                //NEW CODE START
                if(!this.isEmpty(mainsubEle.insight_data)){
                  var subDataCatPoints = []; var subDataCatPointsMain = [];
                  mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                    var resArr = this.splitIntoLines(mainsubDataEle.insight, charLendPerSlide);
                    if(resArr){
                      for (let index = 0; index < resArr.length; index++) {
                        const newLTxt = resArr[index];
                        if(index == 0 && (resArr.length == 1)){
                          subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:"25BA" }, breakLine: true}});  
                        }else if(index == 0){
                          subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:"25BA" }}});  
                        }else{
                          if ( (index + 1) == resArr.length ) {
                            subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:" "}, breakLine: true }});
                          }else{
                            subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:" "} }});
                          }  
                        }
                      }
                      if(k == (mainsubEle.insight_data.length - 1)){
                        console.log('subDataCatPoints OP ===========================>'+LinesPerSlide, subDataCatPoints);
                        if(subDataCatPoints){
                          subDataCatPointsMain = this.chunkArr(subDataCatPoints,LinesPerSlide);
                          subDataCatPoints = [];
                        }
                      }
                    }
                  });
                  console.log('subDataCatPointsMain OP ===========================>', subDataCatPointsMain);
                  if(subDataCatPointsMain){
                    for (let indx = 0; indx < subDataCatPointsMain.length; indx++) {
                      const elemP = subDataCatPointsMain[indx];
                      if(indx == 0){
                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }else{
                        var slide = pptx.addSlide('BUSINESS_STRATEGY_SLIDE');    
                        slide.addText('BUSINESS STRATEGY: REGION', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: op_Clr_main, bold:true, autoFit:true });
                        slide.addImage({ path: require('../../../../assets/images/v3/region.svg'), x:6.35, y:1.51, w:0.62, h:0.57 }); 
                        slide.addShape( pptx.ShapeType.rect, { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: op_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:op_Clr_main });
                        
                        slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:2.8, y:2.14, w:7.5, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: op_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }
                    }
                  }                
                }
                //NEW CODE END
                // Old Code
                // var subDataCatPoints = [];
                // if(!this.isEmpty(mainsubEle.insight_data)){
                //   mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                //     subDataCatPoints.push({text: mainsubDataEle.insight, options: { fontSize:14, bullet:{ code:"25BA" }}});
                //   });
                //   slide.addText(subDataCatPoints, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});
                // }
              });
            }
          }else if(insightBsdata.category == 'Future Outlook/ Vision'){
            if(!this.isEmpty(insightBsdata.sub_categories)){
              insightBsdata.sub_categories.forEach((mainsubEle,j) => {
                var slide = pptx.addSlide('BUSINESS_STRATEGY_SLIDE');    
                slide.addText('BUSINESS STRATEGY: FUTURE OUTLOOK/ VISION', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: op_Clr_main, bold:true, autoFit:true });
                slide.addImage({ path: require('../../../../assets/insight_ppt_img/binocular-outline.png'), x:6.35, y:1.51, w:0.62, h:0.57 }); 
                slide.addShape( pptx.ShapeType.rect, { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: op_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:op_Clr_main });
                
                slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:2.8, y:2.14, w:7.5, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: op_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                //NEW CODE START
                if(!this.isEmpty(mainsubEle.insight_data)){
                  var subDataCatPoints = []; var subDataCatPointsMain = [];
                  mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                    var resArr = this.splitIntoLines(mainsubDataEle.insight, charLendPerSlide);
                    if(resArr){
                      for (let index = 0; index < resArr.length; index++) {
                        const newLTxt = resArr[index];
                        if(index == 0 && (resArr.length == 1)){
                          subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:"25BA" }, breakLine: true}});  
                        }else if(index == 0){
                          subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:"25BA" }}});  
                        }else{
                          if ( (index + 1) == resArr.length ) {
                            subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:" "}, breakLine: true }});
                          }else{
                            subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:" "} }});
                          } 
                        }
                      }
                      if(k == (mainsubEle.insight_data.length - 1)){
                        console.log('subDataCatPoints OP ===========================>'+LinesPerSlide, subDataCatPoints);
                        if(subDataCatPoints){
                          subDataCatPointsMain = this.chunkArr(subDataCatPoints,LinesPerSlide);
                          subDataCatPoints = [];
                        }
                      }
                    }
                  });
                  console.log('subDataCatPointsMain OP ===========================>', subDataCatPointsMain);
                  if(subDataCatPointsMain){
                    for (let indx = 0; indx < subDataCatPointsMain.length; indx++) {
                      const elemP = subDataCatPointsMain[indx];
                      if(indx == 0){
                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }else{
                        var slide = pptx.addSlide('BUSINESS_STRATEGY_SLIDE');    
                        slide.addText('BUSINESS STRATEGY: FUTURE OUTLOOK/ VISION', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: op_Clr_main, bold:true, autoFit:true });
                        slide.addImage({ path: require('../../../../assets/images/v3/binocular-outline.svg'), x:6.35, y:1.51, w:0.62, h:0.57 }); 
                        slide.addShape( pptx.ShapeType.rect, { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: op_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:op_Clr_main });
                        
                        slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:2.8, y:2.14, w:7.5, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: op_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }
                    }
                  }                
                }
                //NEW CODE END
                // Old Code
                // var subDataCatPoints = [];
                // if(!this.isEmpty(mainsubEle.insight_data)){
                //   mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                //     subDataCatPoints.push({text: mainsubDataEle.insight, options: { fontSize:14, bullet:{ code:"25BA" }}});
                //   });
                //   slide.addText(subDataCatPoints, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});
                // }
              });
            }
          }else if(insightBsdata.category == 'Sustainability'){
            if(!this.isEmpty(insightBsdata.sub_categories)){
              insightBsdata.sub_categories.forEach((mainsubEle,j) => {
                var slide = pptx.addSlide('BUSINESS_STRATEGY_SLIDE');    
                slide.addText('BUSINESS STRATEGY: SUSTAINABILITY', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: op_Clr_main, bold:true, autoFit:true });
                slide.addImage({ path: require('../../../../assets/images/v3/sustainability.svg'), x:6.35, y:1.51, w:0.62, h:0.57 }); 
                slide.addShape( pptx.ShapeType.rect, { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: op_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:op_Clr_main });
                
                slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:2.8, y:2.14, w:7.5, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: op_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                //NEW CODE START
                if(!this.isEmpty(mainsubEle.insight_data)){
                  var subDataCatPoints = []; var subDataCatPointsMain = [];
                  mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                    var resArr = this.splitIntoLines(mainsubDataEle.insight, charLendPerSlide);
                    if(resArr){
                      for (let index = 0; index < resArr.length; index++) {
                        const newLTxt = resArr[index];
                        if(index == 0 && (resArr.length == 1)){
                          subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:"25BA" }, breakLine: true}});  
                        }else if(index == 0){
                          subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:"25BA" }}});  
                        }else{
                          if ( (index + 1) == resArr.length ) {
                            subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:" "}, breakLine: true }});
                          }else{
                            subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:" "} }});
                          }  
                        }
                      }
                      if(k == (mainsubEle.insight_data.length - 1)){
                        console.log('subDataCatPoints OP ===========================>'+LinesPerSlide, subDataCatPoints);
                        if(subDataCatPoints){
                          subDataCatPointsMain = this.chunkArr(subDataCatPoints,LinesPerSlide);
                          subDataCatPoints = [];
                        }
                      }
                    }
                  });
                  console.log('subDataCatPointsMain OP ===========================>', subDataCatPointsMain);
                  if(subDataCatPointsMain){
                    for (let indx = 0; indx < subDataCatPointsMain.length; indx++) {
                      const elemP = subDataCatPointsMain[indx];
                      if(indx == 0){
                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }else{
                        var slide = pptx.addSlide('BUSINESS_STRATEGY_SLIDE');    
                        slide.addText('BUSINESS STRATEGY: SUSTAINABILITY', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: op_Clr_main, bold:true, autoFit:true });
                        slide.addImage({ path: require('../../../../assets/images/v3/sustainability.svg'), x:6.35, y:1.51, w:0.62, h:0.57 }); 
                        slide.addShape( pptx.ShapeType.rect, { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: op_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:op_Clr_main });
                        
                        slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:2.8, y:2.14, w:7.5, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: op_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }
                    }
                  }                
                }
                //NEW CODE END
                // Old Code
                // var subDataCatPoints = [];
                // if(!this.isEmpty(mainsubEle.insight_data)){
                //   mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                //     subDataCatPoints.push({text: mainsubDataEle.insight, options: { fontSize:14, bullet:{ code:"25BA" }}});
                //   });
                //   slide.addText(subDataCatPoints, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});
                // }
              });
            }
          }
        }
      }
    }  
  }

  ppt_businessImpact_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, resData){
    pptx.defineSlideMaster({ 
      title: 'BUSINESS_IMPACT_SLIDE', bkgd:  'ffffff'  ,
      objects: [{ 'image': { path: require('../../../../assets/insight_ppt_img/tata_text_logo_blue.png'), x:0.1, y:0, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_logo_img_blue.png') , x:'92%', y:'0%' } }]    
    });
    
    var txt_Clr_main = '068DA5';
    var biSubHeaderTxtClr = '1B60AB';
    var disabledTxtClr = 'D8D8D8';
    var cp_Clr = '068DA5'; var hr_Clr = '068DA5'; var ef_Clr = '068DA5'; var ip_Clr = '068DA5'; var m_Clr = '068DA5';
    var External_Factors_path =  require('../../../../assets/insight_ppt_img/business_impacts_1_bg_img.png'); 
    var Management_path =  require('../../../../assets/insight_ppt_img/business_impacts_2_bg_img.png'); 
    var Customer_Perspective_path =  require('../../../../assets/insight_ppt_img/business_impacts_3_bg_img.png'); 
    var HR_path =  require('../../../../assets/insight_ppt_img/business_impacts_4_bg_img.png'); 
    var Internal_Processes_path = require('../../../../assets/insight_ppt_img/business_impacts_5_bg_img.png'); 
    if(!this.isEmpty(resData)){
      if(resData.active_cat){
        if(resData.active_cat.External_Factors) {
          External_Factors_path = require('../../../../assets/insight_ppt_img/business_impacts_1_bg_img.png'); 
        } else {
          External_Factors_path = require('../../../../assets/insight_ppt_img/business_impacts_1_bg_img_gray.png'); 
          ef_Clr = 'D8D8D8'; 
        }

        if(resData.active_cat.Management) {
          Management_path = require('../../../../assets/insight_ppt_img/business_impacts_2_bg_img.png'); 
        } else {
          Management_path = require('../../../../assets/insight_ppt_img/business_impacts_2_bg_img_gray.png'); 
          m_Clr = 'D8D8D8'; 
        }

        if(resData.active_cat.Customer_Perspective) {
          Customer_Perspective_path = require('../../../../assets/insight_ppt_img/business_impacts_3_bg_img.png'); 
        } else { 
          Customer_Perspective_path = require('../../../../assets/insight_ppt_img/business_impacts_3_bg_img_gray.png'); 
          cp_Clr = 'D8D8D8';
        }

        if(resData.active_cat.HR) { 
          HR_path = require('../../../../assets/insight_ppt_img/business_impacts_4_bg_img.png'); 
        } else {
          HR_path = require('../../../../assets/insight_ppt_img/business_impacts_4_bg_img_gray.png'); 
          hr_Clr = 'D8D8D8';
        }

        if(resData.active_cat.Internal_Processes) {
          Internal_Processes_path = require('../../../../assets/insight_ppt_img/business_impacts_5_bg_img.png'); 
        } else {
          Internal_Processes_path = require('../../../../assets/insight_ppt_img/business_impacts_5_bg_img_gray.png');
          ip_Clr = 'D8D8D8';
        }
         
      }
      this.ppt_header_slide(pptx,'BUSINESS IMPACT',setFontStyle);  
      var slide = pptx.addSlide('BUSINESS_IMPACT_SLIDE');    
      this.headerSection(pptx, slide, setFontStyle, 'BUSINESS IMPACT', titleBackBgColor, titleBgColor = '09BDDD');
      slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_impact_round_arrow_img.png'), x:5.4, y:2.02, w:2.37, h:0.51 }); 
      slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_impact_circle_img.png'), x:5.31, y:2.42, w:2.39, h:2.39 }); 
      slide.addImage({ path: External_Factors_path, x:4.38, y:2.15, w:1.69, h:1.37, rotate:2 }); 
      slide.addImage({ path: Management_path, x:4.49, y:3.6, w:1.58, h:1.43, rotate:5 }); 
      slide.addImage({ path: Customer_Perspective_path, x:5.78, y:4.22, w:1.45, h:1.57, rotate:7 }); 
      slide.addImage({ path: HR_path, x:6.8, y:3.8, w:1.67, h:1.39, rotate:7 }); 
      slide.addImage({ path: Internal_Processes_path, x:6.9, y:2.2, w:1.58, h:1.42 });
      slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_impacts_1_img.png'), x:4.85, y:2.6, w:0.45, h:0.52 }); 
      slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_impacts_2_img.png'), x:4.85, y:4, w:0.54, h:0.56 }); 
      slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_impacts_3_img.png'), x:6.2, y:4.96, w:0.4, h:0.53 }); 
      slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_impacts_4_img.png'), x:7.45, y:4.3, w:0.59, h:0.43 }); 
      slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_impacts_5_img.png'), x:7.6, y:2.65, w:0.53, h:0.57 }); 
      slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_impact_small_circle_img.png'), x:5.81, y:2.92, w:1.38, h:1.39 }); 
      slide.addText('BUSINESS IMPACT', { x:5.84, y:1.71,w:1.41, h:0.67, valign:'middle', align:'center', fontSize:20, fontFace: setFontStyle, color:'3F3F3F', bold:true, autoFit:true, fill:'FFFFFF' });

      if(!this.isEmpty(resData.status)){
        var mainCat = resData.status;
        for (let index = 0; index < mainCat.length; index++) {
          const mainCategoryPoints = mainCat[index];
          if(mainCategoryPoints.category == 'External Factors'){
            slide.addText('EXTERNAL FACTORS', { x:0.3, y:2.1,w:4, h:0.24, valign:'middle', align:'right', fontSize:14, fontFace: setFontStyle, color: ef_Clr, bold:true, autoFit:true, charSpacing:2 });
            var subCatPoints = [];
            var subCatLen = Object.keys(mainCategoryPoints.sub_categories).length;
            mainCategoryPoints.sub_categories.forEach((mainsubEle,j) => {
              var subCatTxtClr = (mainsubEle.active == true) ? '000000' : disabledTxtClr;
              subCatPoints.push({ text: mainsubEle.sub_category, options: { fontSize:14, color:subCatTxtClr, bullet:{ code:"25BA" }, breakLine: true }});
            });
            slide.addText(subCatPoints, { x:0.3, y:2.47,w:4, h:1.5, valign:'top', align:'left', fontFace: setFontStyle, color:'000000', autoFit:true });
          } else if(mainCategoryPoints.category == 'Management'){
            slide.addText('MANAGEMENT', { x:1, y:4.18, w:3.3, h:0.24, valign:'middle', align:'right', fontSize:14, fontFace: setFontStyle, color: m_Clr, bold:true, autoFit:true, charSpacing:2 });
            var subCatPoints = [];
            var subCatLen = Object.keys(mainCategoryPoints.sub_categories).length;
            mainCategoryPoints.sub_categories.forEach((mainsubEle,j) => {
              var subCatTxtClr = (mainsubEle.active == true) ? '000000' : disabledTxtClr;
              subCatPoints.push({ text: mainsubEle.sub_category, options: { fontSize:14, color:subCatTxtClr, bullet:{ code:"25BA" }, breakLine: true }});
            });
            slide.addText(subCatPoints, { x:0.8, y:4.5, w:3.95, h:1.4, valign:'top', align:'left', fontFace: setFontStyle, color:'000000', autoFit:true });
          } else if(mainCategoryPoints.category == 'Customer Perspective'){
            slide.addText('CUSTOMER PERSPECTIVE', { x:4.98, y:5.82, w:4, h:0.24, valign:'middle', align:'left', fontSize:14, fontFace: setFontStyle, color: cp_Clr, bold:true, autoFit:true, charSpacing:2 });
            var subCatPoints = [];
            var subCatLen = Object.keys(mainCategoryPoints.sub_categories).length;
            mainCategoryPoints.sub_categories.forEach((mainsubEle,j) => {
              var subCatTxtClr = (mainsubEle.active == true) ? '000000' : disabledTxtClr;
              subCatPoints.push({ text: mainsubEle.sub_category, options: { fontSize:14, color:subCatTxtClr, bullet:{ code:"25BA" }, breakLine: true }});
            });
            slide.addText(subCatPoints, { x:5, y:6.1, w:4.5, h:1.3, valign:'top', align:'left', fontFace: setFontStyle, color:'000000', autoFit:true });
          } else if(mainCategoryPoints.category == 'HR'){
            slide.addText('HUMAN RESOURCE', { x:8.5, y:4.33, w:3, h:0.24, valign:'middle', align:'left', fontSize:14, fontFace: setFontStyle, color: hr_Clr, bold:true, autoFit:true, charSpacing:2 });
            var subCatPoints = [];
            var subCatLen = Object.keys(mainCategoryPoints.sub_categories).length;
            mainCategoryPoints.sub_categories.forEach((mainsubEle,j) => {
              var subCatTxtClr = (mainsubEle.active == true) ? '000000' : disabledTxtClr;
              subCatPoints.push({ text: mainsubEle.sub_category, options: { fontSize:14, color:subCatTxtClr, bullet:{ code:"25BA" }, breakLine: true }});
              // if((subCatLen-1) != j){
              //   subCatPoints.push({ text: '-------------', options: { shape: pptx.ShapeType.line, x:1.12, y:2.43, w:2.33, h:0, valign:'middle', align:'center', lineSize:4, line: '595959', fontSize:14, breakLine:false }});
              // }
            });
            slide.addText(subCatPoints, { x:8.5, y:4.7, w:4, h:1.4, valign:'top', align:'left', fontFace: setFontStyle, color:'000000', autoFit:true });
          } else if(mainCategoryPoints.category == 'Internal Processes'){
            slide.addText('INTERNAL PROCESSES', { x:8.48, y:2.1,w:3, h:0.24, valign:'middle', align:'center', fontSize:14, fontFace: setFontStyle, color: ip_Clr, bold:true, autoFit:true, charSpacing:2 });
            var subCatPoints = [];
            var subCatLen = Object.keys(mainCategoryPoints.sub_categories).length;
            mainCategoryPoints.sub_categories.forEach((mainsubEle,j) => {
              var subCatTxtClr = (mainsubEle.active == true) ? '000000' : disabledTxtClr;
              subCatPoints.push({ text: mainsubEle.sub_category, options: { fontSize:14, color:subCatTxtClr, bullet:{ code:"25BA" }, breakLine: true }});
            });
            slide.addText(subCatPoints, { x:8.7, y:2.4, w:4, h:1.8, valign:'top', align:'left', fontFace: setFontStyle, color:'000000', autoFit:true });
          } 
        }
      }

      // Business Impacts - SUB Slide Pages
      if(!this.isEmpty(resData.insights)){
        var LinesPerSlide = 12;
        var charLendPerSlide = 120; // 109 or 125
        var insightSubData = resData.insights;
        for (let index = 0; index < insightSubData.length; index++) {
          const insightBsdata = insightSubData[index];
          
          if(insightBsdata.category ==  'External Factors') {
            if(!this.isEmpty(insightBsdata.sub_categories)){
              insightBsdata.sub_categories.forEach((mainsubEle,j) => {
                var slide = pptx.addSlide('BUSINESS_IMPACT_SLIDE');    
                slide.addText('BUSINESS IMPACT: EXTERNAL FACTORS', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: biSubHeaderTxtClr, bold:true, autoFit:true });
                slide.addImage({path:require('../../../../assets/insight_ppt_img/business_impacts_1_img_clr.png'),x:6.4,y:1.5,w:0.5,h:0.52}); 
                slide.addShape( pptx.ShapeType.rect , { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: txt_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:txt_Clr_main });
                slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:3.8, y:2.14, w:6, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: txt_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                //NEW CODE START
                if(!this.isEmpty(mainsubEle.insight_data)){
                  var subDataCatPoints = []; var subDataCatPointsMain = [];
                  mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                    var resArr = this.splitIntoLines(mainsubDataEle.insight, charLendPerSlide);
                    if(resArr){
                      for (let index = 0; index < resArr.length; index++) {
                        const newLTxt = resArr[index];
                        if(index == 0 && (resArr.length == 1)){
                          subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:"25BA" }, breakLine: true}});  
                        }else if(index == 0){
                          subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:"25BA" }}});  
                        }else{
                          if ( (index + 1) == resArr.length ) {
                            subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:" "}, breakLine: true }});
                          }else{
                            subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:" "} }});
                          }   
                        }
                      }
                      if(k == (mainsubEle.insight_data.length - 1)){
                        console.log('subDataCatPoints OP ===========================>'+LinesPerSlide, subDataCatPoints);
                        if(subDataCatPoints){
                          subDataCatPointsMain = this.chunkArr(subDataCatPoints,LinesPerSlide);
                          subDataCatPoints = [];
                        }
                      }
                    }
                  });
                  console.log('subDataCatPointsMain OP ===========================>', subDataCatPointsMain);
                  if(subDataCatPointsMain){
                    for (let indx = 0; indx < subDataCatPointsMain.length; indx++) {
                      const elemP = subDataCatPointsMain[indx];
                      if(indx == 0){
                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }else{
                        var slide = pptx.addSlide('BUSINESS_IMPACT_SLIDE');    
                        slide.addText('BUSINESS IMPACT: EXTERNAL FACTORS', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: biSubHeaderTxtClr, bold:true, autoFit:true });
                        slide.addImage({path:require('../../../../assets/insight_ppt_img/business_impacts_1_img_clr.png'),x:6.4,y:1.5,w:0.5,h:0.52}); 
                        slide.addShape( pptx.ShapeType.rect , { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: txt_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:txt_Clr_main });
                        slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:3.8, y:2.14, w:6, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: txt_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }
                    }
                  }                
                }
                //NEW CODE END
                // Old Code
                // var subDataCatPoints = [];
                // if(!this.isEmpty(mainsubEle.insight_data)){
                //   mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                //     subDataCatPoints.push({text: mainsubDataEle.insight, options: { fontSize:14, bullet:{ code:"25BA" }}});
                //   });
                //   slide.addText(subDataCatPoints, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});
                // }
              });
            }
          } else if(insightBsdata.category == 'Management'){
            if(!this.isEmpty(insightBsdata.sub_categories)){
              insightBsdata.sub_categories.forEach((mainsubEle,j) => {
                var slide = pptx.addSlide('BUSINESS_IMPACT_SLIDE');    
                slide.addText('BUSINESS IMPACT: MANAGEMENT', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: biSubHeaderTxtClr, bold:true, autoFit:true });
                slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_impacts_2_img_clr.png'), x:6.35, y:1.51, w:0.55, h:0.56 }); 
                slide.addShape( pptx.ShapeType.rect , { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: txt_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:txt_Clr_main });
                
                slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:3.8, y:2.14, w:6, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: txt_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                //NEW CODE START
                if(!this.isEmpty(mainsubEle.insight_data)){
                  var subDataCatPoints = []; var subDataCatPointsMain = [];
                  mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                    var resArr = this.splitIntoLines(mainsubDataEle.insight, charLendPerSlide);
                    if(resArr){
                      for (let index = 0; index < resArr.length; index++) {
                        const newLTxt = resArr[index];
                        if(index == 0 && (resArr.length == 1)){
                          subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:"25BA" }, breakLine: true}});  
                        }else if(index == 0){
                          subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:"25BA" }}});  
                        }else{
                          if ( (index + 1) == resArr.length ) {
                            subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:" "}, breakLine: true }});
                          }else{
                            subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:" "} }});
                          } 
                        }
                      }
                      if(k == (mainsubEle.insight_data.length - 1)){
                        console.log('subDataCatPoints OP ===========================>'+LinesPerSlide, subDataCatPoints);
                        if(subDataCatPoints){
                          subDataCatPointsMain = this.chunkArr(subDataCatPoints,LinesPerSlide);
                          subDataCatPoints = [];
                        }
                      }
                    }
                  });
                  console.log('subDataCatPointsMain OP ===========================>', subDataCatPointsMain);
                  if(subDataCatPointsMain){
                    for (let indx = 0; indx < subDataCatPointsMain.length; indx++) {
                      const elemP = subDataCatPointsMain[indx];
                      if(indx == 0){
                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }else{
                        var slide = pptx.addSlide('BUSINESS_IMPACT_SLIDE');    
                        slide.addText('BUSINESS IMPACT: MANAGEMENT', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: biSubHeaderTxtClr, bold:true, autoFit:true });
                        slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_impacts_2_img_clr.png'), x:6.35, y:1.51, w:0.55, h:0.56 }); 
                        slide.addShape( pptx.ShapeType.rect , { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: txt_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:txt_Clr_main });
                        
                        slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:3.8, y:2.14, w:6, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: txt_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }
                    }
                  }                
                }
                //NEW CODE END
                // Old Code
                // var subDataCatPoints = [];
                // if(!this.isEmpty(mainsubEle.insight_data)){
                //   mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                //     subDataCatPoints.push({text: mainsubDataEle.insight, options: { fontSize:14, bullet:{ code:"25BA" }}});
                //   });
                //   slide.addText(subDataCatPoints, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});
                // }
              });
            }
          } else if(insightBsdata.category ==  'Customer Perspective') {
            if(!this.isEmpty(insightBsdata.sub_categories)){
              insightBsdata.sub_categories.forEach((mainsubEle,j) => {
                var slide = pptx.addSlide('BUSINESS_IMPACT_SLIDE');    
                slide.addText('BUSINESS IMPACT: CUSTOMER PERSPECTIVE', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: biSubHeaderTxtClr, bold:true, autoFit:true });
                slide.addImage({path:require('../../../../assets/insight_ppt_img/business_impacts_3_img_clr.png'),x:6.45,y:1.5,w:0.4, h:0.53}); 
                slide.addShape( pptx.ShapeType.rect , { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: txt_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:txt_Clr_main });
                slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:3.8, y:2.14, w:6, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: txt_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                //NEW CODE START
                if(!this.isEmpty(mainsubEle.insight_data)){
                  var subDataCatPoints = []; var subDataCatPointsMain = [];
                  mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                    var resArr = this.splitIntoLines(mainsubDataEle.insight, charLendPerSlide);
                    if(resArr){
                      for (let index = 0; index < resArr.length; index++) {
                        const newLTxt = resArr[index];
                        if(index == 0 && (resArr.length == 1)){
                          subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:"25BA" }, breakLine: true}});  
                        }else if(index == 0){
                          subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:"25BA" }}});  
                        }else{
                          if ( (index + 1) == resArr.length ) {
                            subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:" "}, breakLine: true }});
                          }else{
                            subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:" "} }});
                          }  
                        }
                      }
                      if(k == (mainsubEle.insight_data.length - 1)){
                        console.log('subDataCatPoints OP ===========================>'+LinesPerSlide, subDataCatPoints);
                        if(subDataCatPoints){
                          subDataCatPointsMain = this.chunkArr(subDataCatPoints,LinesPerSlide);
                          subDataCatPoints = [];
                        }
                      }
                    }
                  });
                  console.log('subDataCatPointsMain OP ===========================>', subDataCatPointsMain);
                  if(subDataCatPointsMain){
                    for (let indx = 0; indx < subDataCatPointsMain.length; indx++) {
                      const elemP = subDataCatPointsMain[indx];
                      if(indx == 0){
                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }else{
                        var slide = pptx.addSlide('BUSINESS_IMPACT_SLIDE');    
                        slide.addText('BUSINESS IMPACT: CUSTOMER PERSPECTIVE', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: biSubHeaderTxtClr, bold:true, autoFit:true });
                        slide.addImage({path:require('../../../../assets/insight_ppt_img/business_impacts_3_img_clr.png'),x:6.45,y:1.5,w:0.4, h:0.53}); 
                        slide.addShape( pptx.ShapeType.rect , { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: txt_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:txt_Clr_main });
                        slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:3.8, y:2.14, w:6, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: txt_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }
                    }
                  }                
                }
                //NEW CODE END
                // var subDataCatPoints = [];
                // if(!this.isEmpty(mainsubEle.insight_data)){
                //   mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                //     subDataCatPoints.push({text: mainsubDataEle.insight, options: { fontSize:14, bullet:{ code:"25BA" }}});
                //   });
                //   slide.addText(subDataCatPoints, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});
                // }
              });
            }
          } else if(insightBsdata.category == 'HR'){
            if(!this.isEmpty(insightBsdata.sub_categories)){
              insightBsdata.sub_categories.forEach((mainsubEle,j) => {
                var slide = pptx.addSlide('BUSINESS_IMPACT_SLIDE');    
                slide.addText('BUSINESS IMPACT: HUMAN RESOURCE', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: biSubHeaderTxtClr, bold:true, autoFit:true });
                slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_impacts_4_img_clr.png'), x:6.4, y:1.5, w:0.6, h:0.43 }); 
                slide.addShape( pptx.ShapeType.rect, { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: txt_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:txt_Clr_main });
                
                slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:3.8, y:2.14, w:6, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: txt_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                //NEW CODE START
                if(!this.isEmpty(mainsubEle.insight_data)){
                  var subDataCatPoints = []; var subDataCatPointsMain = [];
                  mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                    var resArr = this.splitIntoLines(mainsubDataEle.insight, charLendPerSlide);
                    if(resArr){
                      for (let index = 0; index < resArr.length; index++) {
                        const newLTxt = resArr[index];
                        if(index == 0 && (resArr.length == 1)){
                          subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:"25BA" }, breakLine: true}});  
                        }else if(index == 0){
                          subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:"25BA" }}});  
                        }else{
                          if ( (index + 1) == resArr.length ) {
                            subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:" "}, breakLine: true }});
                          }else{
                            subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:" "} }});
                          }  
                        }
                      }
                      if(k == (mainsubEle.insight_data.length - 1)){
                        console.log('subDataCatPoints OP ===========================>'+LinesPerSlide, subDataCatPoints);
                        if(subDataCatPoints){
                          subDataCatPointsMain = this.chunkArr(subDataCatPoints,LinesPerSlide);
                          subDataCatPoints = [];
                        }
                      }
                    }
                  });
                  console.log('subDataCatPointsMain OP ===========================>', subDataCatPointsMain);
                  if(subDataCatPointsMain){
                    for (let indx = 0; indx < subDataCatPointsMain.length; indx++) {
                      const elemP = subDataCatPointsMain[indx];
                      if(indx == 0){
                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }else{
                        var slide = pptx.addSlide('BUSINESS_IMPACT_SLIDE');    
                        slide.addText('BUSINESS IMPACT: HUMAN RESOURCE', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: biSubHeaderTxtClr, bold:true, autoFit:true });
                        slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_impacts_4_img_clr.png'), x:6.4, y:1.5, w:0.6, h:0.43 }); 
                        slide.addShape( pptx.ShapeType.rect, { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: txt_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:txt_Clr_main });
                        
                        slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:3.8, y:2.14, w:6, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: txt_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }
                    }
                  }                
                }
                //NEW CODE END
                // var subDataCatPoints = [];
                // if(!this.isEmpty(mainsubEle.insight_data)){
                //   mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                //     subDataCatPoints.push({text: mainsubDataEle.insight, options: { fontSize:14, bullet:{ code:"25BA" }}});
                //   });
                //   slide.addText(subDataCatPoints, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25}); 
                // }
              });
            }
          } else if(insightBsdata.category == 'Internal Processes'){
            if(!this.isEmpty(insightBsdata.sub_categories)){
              insightBsdata.sub_categories.forEach((mainsubEle,j) => {
                var slide = pptx.addSlide('BUSINESS_IMPACT_SLIDE');    
                slide.addText('BUSINESS IMPACT: INTERNAL PROCESSES', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: biSubHeaderTxtClr, bold:true, autoFit:true });
                slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_impacts_5_img_clr.png'), x:6.41, y:1.5, w:0.53, h:0.57 }); 
                slide.addShape( pptx.ShapeType.rect, { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: txt_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:txt_Clr_main });                
                slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:3.8, y:2.14, w:6, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: txt_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                //NEW CODE START
                if(!this.isEmpty(mainsubEle.insight_data)){
                  var subDataCatPoints = []; var subDataCatPointsMain = [];
                  mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                    var resArr = this.splitIntoLines(mainsubDataEle.insight, charLendPerSlide);
                    if(resArr){
                      for (let index = 0; index < resArr.length; index++) {
                        const newLTxt = resArr[index];
                        if(index == 0 && (resArr.length == 1)){
                          subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:"25BA" }, breakLine: true}});  
                        }else if(index == 0){
                          subDataCatPoints.push({text: newLTxt +" ", options: { fontSize:14, bullet:{ code:"25BA" }}});  
                        }else{
                          if ( (index + 1 ) == resArr.length) {
                            subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:" "}, breakLine: true }});
                          }else{
                            subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:" "} }});
                          }
                             
                        }
                      }
                      if(k == (mainsubEle.insight_data.length - 1)){
                        console.log('subDataCatPoints OP ===========================>'+LinesPerSlide, subDataCatPoints);
                        if(subDataCatPoints){
                          subDataCatPointsMain = this.chunkArr(subDataCatPoints,LinesPerSlide);
                          subDataCatPoints = [];
                        }
                      }
                    }
                  });
                  console.log('subDataCatPointsMain OP ===========================>', subDataCatPointsMain);
                  if(subDataCatPointsMain){
                    for (let indx = 0; indx < subDataCatPointsMain.length; indx++) {
                      const elemP = subDataCatPointsMain[indx];
                      if(indx == 0){
                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }else{
                        var slide = pptx.addSlide('BUSINESS_IMPACT_SLIDE');    
                        slide.addText('BUSINESS IMPACT: INTERNAL PROCESSES', { x:0.44, y:0.84,w:12.26, h:0.57, valign:'middle', align:'left', fontSize:28, fontFace: setFontStyle, color: biSubHeaderTxtClr, bold:true, autoFit:true });
                        slide.addImage({ path: require('../../../../assets/insight_ppt_img/business_impacts_5_img_clr.png'), x:6.41, y:1.5, w:0.53, h:0.57 }); 
                        slide.addShape( pptx.ShapeType.rect, { x:0.55, y:2.28, w:12.32, h:5.01, fill: 'ffffff', shadow: { type: "outer", color: txt_Clr_main, size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:txt_Clr_main });                
                        slide.addText( mainsubEle.sub_category, { shape:pptx.ShapeType.rect, x:3.8, y:2.14, w:6, h:0.27, fontSize:16, fontFace: setFontStyle, fill: 'ffffff',color: txt_Clr_main, bold:true, charSpacing: 2, lineSize:2, line:'ffffff', valign:'middle', align:'center' });

                        slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});      
                      }
                    }
                  }                
                }
                //NEW CODE END
                // var subDataCatPoints = [];
                // if(!this.isEmpty(mainsubEle.insight_data)){
                //   mainsubEle.insight_data.forEach((mainsubDataEle,k) => {
                //     subDataCatPoints.push({text: mainsubDataEle.insight, options: { fontSize:14, bullet:{ code:"25BA" }}});
                //   });
                //   slide.addText(subDataCatPoints, { shape:pptx.ShapeType.rect, x:0.7, y:2.5, w:12, h:4.6, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:25});
                // }
              });
            }
          }
        }
      }
    }

  }

  ppt_opportunityAreas_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, resData){
    pptx.defineSlideMaster({ 
      title: 'OPPORTUNITY_AREAS_SLIDE',
      background: { color: "FFFFFF" },
      objects: [
        { image: { path: require('../../../../assets/insight_ppt_img/tata_text_logo_blue.png'), x:0.1, y:0, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { image: { path: require('../../../../assets/insight_ppt_img/tata_logo_img_blue.png') , x:'92%', y:'0%' } }]    
    });
    if(!this.isEmpty(resData)){
      this.ppt_header_slide(pptx,'OPPORTUNITY AREAS',setFontStyle);  
      for (let index = 0; index < resData.length; index++) {
        const element = resData[index];
        console.log('OPPPPPP'+element.category_key, element);  
        if(element.category_key == 'opp_area_1'){
          console.log('opp_area_1')
          var oppClr = 'FFCD00';
          var txtClr = '7F7F7F';
          var evenRowClr = 'FFFFFF'; var oddRowClr = 'FFF2CC';
          var slide = pptx.addSlide('OPPORTUNITY_AREAS_SLIDE');    
          this.headerSection(pptx, slide, setFontStyle, 'OPPORTUNITY AREAS FOR TATA COMM.', titleBackBgColor, titleBgColor = '3D86C6');
          var oppAreaName = element.category.toUpperCase();
          slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_bg1_icon.png'), x:0.45, y:1.54, w:0.98, h:1.02 }); 
          slide.addText( oppAreaName, { shape:pptx.ShapeType.rect, x:1.54, y:1.8,w:11.33, h:0.47, valign:'middle', align:'center', fontSize:16, fontFace: setFontStyle, color:'FFFFFF', bold:true, autoFit:true, fill: oppClr });
          
          if(!this.isEmpty(element.data)){
            var tableData = element.data;
            var tableArr = [];
            var tableArrTEST = []; var tableArrTemp = [];
            var tableColArr = [];
            var colKey = [];
            for (const key in tableData) {
              if (tableData.hasOwnProperty(key)) {
                const elementRowCol = tableData[key];
                if(key == 'columns'){
                  for (const keyCol in elementRowCol) {
                    if (elementRowCol.hasOwnProperty(keyCol)) {
                      if(keyCol != 'focus_areas'){
                        colKey.push(keyCol);
                        var colTempArr = { text: elementRowCol[keyCol], options:{valign:'middle',align:'center',fontFace:setFontStyle,bold:true,fill:'FFFFFF',color:'000000', charSpacing:2, fontSize:14, margin:10 } };
                        tableColArr.push(colTempArr);                  
                      }
                    }
                  }
                  tableArr.push(tableColArr);
                } 
                if(key == 'rows'){
                  var pageSize = 600000000;
                  if(elementRowCol.length >= pageSize){
                    var pageCount =  Math.ceil(elementRowCol.length / pageSize);
                    console.log('pageCount===>',pageCount);
                    for (let pg = 1; pg <= pageCount; pg++) {
                      var page = pg;                  
                      //console.log('page===>',page);
                      tableArrTEST.push(tableColArr);
                      elementRowCol.forEach((eleRow,j) => {
                        var rowTempArr = [];
                        if (j >= pageSize * (page - 1) && j < pageSize * page){
                          var rowTempArr = [];
                          if (j % 2) { // even
                            for (let index = 0; index < colKey.length; index++) {
                              const Ckey = colKey[index];
                              if(typeof eleRow[Ckey] == 'object'){
                                var rwtxt =  eleRow[Ckey].join('\n'); 
                                rowTempArr.push({text: rwtxt, options:{ valign:'middle', align:'left', fontFace:setFontStyle, fill: evenRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                              } else {
                                rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: evenRowClr, color: '000000' }});
                              }                              
                            }
                          }else{  // odd
                            for (let index = 0; index < colKey.length; index++) {
                              const Ckey = colKey[index];
                              if(typeof eleRow[Ckey] == 'object'){
                                var rwtxt =  eleRow[Ckey].join('\n'); 
                                rowTempArr.push({text: rwtxt, options:{ valign:'middle', align:'left', fontFace:setFontStyle, fill: oddRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                              } else {
                                rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: oddRowClr, color: '000000' }});
                              }
                            }
                          }
                          if(rowTempArr){
                            tableArrTEST.push(rowTempArr);
                          }
                        }
                      });  
                      if(tableArrTEST){
                        tableArrTemp.push(tableArrTEST);   
                        tableArrTEST = [];           
                      }
                    }
                  } else {
                    elementRowCol.forEach((eleRow,j) => {
                      var rowTempArr = [];
                      if (j % 2) { // even
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          if(typeof eleRow[Ckey] == 'object'){
                            var rwtxt =  eleRow[Ckey].join('\n'); 
                            rowTempArr.push({text: rwtxt, options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: evenRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                          } else {
                            rowTempArr.push({text: eleRow[Ckey], options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: evenRowClr, color: '000000' }});
                          }
                        }
                      }else{  // odd
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          if(typeof eleRow[Ckey] == 'object'){
                            var rwtxt =  eleRow[Ckey].join('\n'); 
                            rowTempArr.push({text: rwtxt, options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: oddRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                          } else {
                            rowTempArr.push({text: eleRow[Ckey], options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: oddRowClr, color: '000000' }});
                          }
                        }
                      }
                      tableArr.push(rowTempArr);
                    });
                  }
                }
              }
            }
            console.log('opp_area_1 2 tableArrTemp------------->',tableArrTemp);
            console.log('opp_area_1 2 tableArr------------->',tableArr);
            if(!this.isEmpty(tableArrTemp)){
              for (let k = 0; k < tableArrTemp.length; k++) {
                const eleTBL = tableArrTemp[k];
                if(k==0){
                  slide.addTable(eleTBL, {  x:0.5, y:2.80, w:12.4, colW:[5.4,2.5,2,2.5], margin:5, fontSize:10, border:{ pt:2, color: oppClr }, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true });
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:3.73, y:3.01, w:0.36, h:0.35 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:6.25, y:3.01, w:0.36, h:0.35 }); 
                  // slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:10.23, y:3.01, w:0.36, h:0.35 }); 
                }else{
                  var slide = pptx.addSlide('OPPORTUNITY_AREAS_SLIDE'); 
                  this.headerSection(pptx, slide, setFontStyle, 'OPPORTUNITY AREAS FOR TATA COMM.', titleBackBgColor, titleBgColor = '3D86C6');
                  var oppAreaName = element.category.toUpperCase();
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_bg1_icon.png'), x:0.45, y:1.54, w:0.98, h:1.02 }); 
                  slide.addText( oppAreaName, { shape:pptx.ShapeType.rect, x:1.54, y:1.8,w:11.33, h:0.47, valign:'middle', align:'center', fontSize:16, fontFace: setFontStyle, color:'FFFFFF', bold:true, autoFit:true, fill: oppClr });
                  slide.addTable(eleTBL, {  x:0.5, y:2.80, w:12.4, colW:[5.4,2.5,2,2.5], margin:5, fontSize:10, border:{ pt:2, color: oppClr}, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true });
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:3.73, y:3.01, w:0.36, h:0.35 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:6.25, y:3.01, w:0.36, h:0.35 }); 
                  // slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:10.23, y:3.01, w:0.36, h:0.35 }); 
                }
              }
            } else if (!this.isEmpty(tableArr)){
              slide.addTable(tableArr, {  x:0.5, y:2.80, w:12.4, colW:[4.3,2.6,5.4], margin:5, fontSize:10, border:{ pt:2, color:oppClr}, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true }); //colW:[5.4,2.5,2,2.5],
              slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:3.63, y:2.9, w:0.36, h:0.35 }); 
              slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:6.75, y:2.9, w:0.36, h:0.35 }); 
              // slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:10.23, y:3.01, w:0.36, h:0.35 }); 
            }
          }

        } else if(element.category_key == 'opp_area_2'){
          console.log('opp_area_2');
          console.log('opp_area_2');
          var oppClr = 'AF328A';
          var evenRowClr = 'FFFFFF'; var oddRowClr = 'f9ebf5';//'f4d7eb';
          var slide = pptx.addSlide('OPPORTUNITY_AREAS_SLIDE');    
          this.headerSection(pptx, slide, setFontStyle, 'OPPORTUNITY AREAS FOR TATA COMM.', titleBackBgColor, titleBgColor = '3D86C6');
          var oppAreaName = element.category.toUpperCase();
          slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_dce2_icon.png'), x:0.45, y:1.54, w:0.98, h:1.02 }); 
          slide.addText( oppAreaName, { shape:pptx.ShapeType.rect, x:1.54, y:1.8,w:11.33, h:0.47, valign:'middle', align:'center', fontSize:16, fontFace: setFontStyle, color:'FFFFFF', bold:true, autoFit:true, fill: oppClr });

          if(!this.isEmpty(element.data)){
            var tableData = element.data;
            var tableArr = [];
            var tableArrTEST = []; var tableArrTemp = [];
            var tableColArr = [];
            var colKey = [];
            for (const key in tableData) {
              if (tableData.hasOwnProperty(key)) {
                const elementRowCol = tableData[key];
                if(key == 'columns'){
                  for (const keyCol in elementRowCol) {
                    if (elementRowCol.hasOwnProperty(keyCol)) {
                      if(keyCol != 'focus_areas'){
                        colKey.push(keyCol);
                        var colTempArr = { text: elementRowCol[keyCol], options:{valign:'middle',align:'center',fontFace:setFontStyle,bold:true,fill:'FFFFFF',color:'000000', charSpacing:2, fontSize:14, margin:10 } };
                        tableColArr.push(colTempArr);                  
                      }
                    }
                  }
                  tableArr.push(tableColArr);
                } 
                if(key == 'rows'){
                  var pageSize = 600000000;
                  if(elementRowCol.length >= pageSize){
                    var pageCount =  Math.ceil(elementRowCol.length / pageSize);
                    console.log('pageCount===>',pageCount);
                    for (let pg = 1; pg <= pageCount; pg++) {
                      var page = pg;                  
                      //console.log('page===>',page);
                      tableArrTEST.push(tableColArr);
                      elementRowCol.forEach((eleRow,j) => {
                        var rowTempArr = [];
                        if (j >= pageSize * (page - 1) && j < pageSize * page){
                          var rowTempArr = [];
                          if (j % 2) { // even
                            for (let index = 0; index < colKey.length; index++) {
                              const Ckey = colKey[index];
                              if(typeof eleRow[Ckey] == 'object'){
                                var rwtxt =  eleRow[Ckey].join('\n'); 
                                rowTempArr.push({text: rwtxt, options:{ valign:'middle', align:'left', fontFace:setFontStyle, fill: evenRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                              } else {
                                rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: evenRowClr, color: '000000' }});
                              }
                              
                            }
                          }else{  // odd
                            for (let index = 0; index < colKey.length; index++) {
                              const Ckey = colKey[index];
                              if(typeof eleRow[Ckey] == 'object'){
                                var rwtxt =  eleRow[Ckey].join('\n'); 
                                rowTempArr.push({text: rwtxt, options:{ valign:'middle', align:'left', fontFace:setFontStyle, fill: oddRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                              } else {
                                rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: oddRowClr, color: '000000' }});
                              }
                            }
                          }
                          if(rowTempArr){
                            tableArrTEST.push(rowTempArr);
                          }
                        }
                      });  
                      if(tableArrTEST){
                        tableArrTemp.push(tableArrTEST);   
                        tableArrTEST = [];           
                      }
                    }
                  } else {
                    elementRowCol.forEach((eleRow,j) => {
                      var rowTempArr = [];
                      if (j % 2) { // even
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          if(typeof eleRow[Ckey] == 'object'){
                            var rwtxt =  eleRow[Ckey].join('\n'); 
                            rowTempArr.push({text: rwtxt, options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: evenRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                          } else {
                            rowTempArr.push({text: eleRow[Ckey], options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: evenRowClr, color: '000000' }});
                          }
                        }
                      }else{  // odd
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          if(typeof eleRow[Ckey] == 'object'){
                            var rwtxt =  eleRow[Ckey].join('\n'); 
                            rowTempArr.push({text: rwtxt, options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: oddRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                          } else {
                            rowTempArr.push({text: eleRow[Ckey], options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: oddRowClr, color: '000000' }});
                          }
                        }
                      }
                      tableArr.push(rowTempArr);
                    });
                  }
                }
              }
            }
            console.log('4 tableArrTemp------------->',tableArrTemp);
            console.log('4 tableArr------------->',tableArr);
            if(!this.isEmpty(tableArrTemp)){
              for (let k = 0; k < tableArrTemp.length; k++) {
                const eleTBL = tableArrTemp[k];
                if(k==0){
                  slide.addTable(eleTBL, {  x:0.5, y:2.80, w:12.4, colW:[5.4,2.5,2,2.5], margin:5, fontSize:10, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true, border:{ pt:2, color: oppClr } });
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:4.65, y:3.01, w:0.36, h:0.35 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:7.25, y:3.01, w:0.36, h:0.35 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:9.23, y:3.01, w:0.36, h:0.35 }); 
                }else{
                  var slide = pptx.addSlide('OPPORTUNITY_AREAS_SLIDE'); 
                  this.headerSection(pptx, slide, setFontStyle, 'OPPORTUNITY AREAS FOR TATA COMM.', titleBackBgColor, titleBgColor = '3D86C6');
                  var oppAreaName = element.category.toUpperCase();
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_bg1_icon.png'), x:0.45, y:1.54, w:0.98, h:1.02 }); 
                  slide.addText( oppAreaName, { shape:pptx.ShapeType.rect, x:1.54, y:1.8,w:11.33, h:0.47, valign:'middle', align:'center', fontSize:16, fontFace: setFontStyle, color:'FFFFFF', bold:true, autoFit:true, fill: oppClr });
                  slide.addTable(eleTBL, {  x:0.5, y:2.80, w:12.4, colW:[5.4,2.5,2,2.5], margin:5, fontSize:10, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true, border:{ pt:2, color: oppClr} });
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:4.65, y:3.01, w:0.36, h:0.35 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:7.25, y:3.01, w:0.36, h:0.35 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:9.23, y:3.01, w:0.36, h:0.35 }); 
                }
              }
            } else if (!this.isEmpty(tableArr)){
              slide.addTable(tableArr, {  x:0.5, y:2.80, w:12.4, colW:[4.3,2.6,5.4], margin:5, fontSize:10, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true, border:{ pt:2, color:oppClr} }); //colW:[5.4,2.5,2,2.5],
              slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:3.63, y:2.9, w:0.36, h:0.35 }); 
              slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:6.75, y:2.9, w:0.36, h:0.35 }); 
              //slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:10.23, y:3.01, w:0.36, h:0.35 }); 
            }
          }
          
        } else if(element.category_key == 'opp_area_3'){
          console.log('opp_area_3')
          var oppClr = 'EA7926';
          var evenRowClr = 'FFFFFF'; var oddRowClr = 'fdf1e8'; // 'fae2d1';
          var slide = pptx.addSlide('OPPORTUNITY_AREAS_SLIDE');    
          this.headerSection(pptx, slide, setFontStyle, 'OPPORTUNITY AREAS FOR TATA COMM.', titleBackBgColor, titleBgColor = '3D86C6');
          var oppAreaName = element.category.toUpperCase();
          slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_epe3_icon.png'), x:0.45, y:1.54, w:0.98, h:1.02 }); 
          slide.addText( oppAreaName, { shape:pptx.ShapeType.rect, x:1.54, y:1.8,w:11.33, h:0.47, valign:'middle', align:'center', fontSize:16, fontFace: setFontStyle, color:'FFFFFF', bold:true, autoFit:true, fill: oppClr });
          
          if(!this.isEmpty(element.data)){
            var tableData = element.data;
            var tableArr = [];
            var tableArrTEST = []; var tableArrTemp = [];
            var tableColArr = [];
            var colKey = [];
            for (const key in tableData) {
              if (tableData.hasOwnProperty(key)) {
                const elementRowCol = tableData[key];
                if(key == 'columns'){
                  for (const keyCol in elementRowCol) {
                    if (elementRowCol.hasOwnProperty(keyCol)) {
                      if(keyCol != 'focus_areas'){
                        colKey.push(keyCol);
                        var colTempArr = { text: elementRowCol[keyCol], options:{valign:'middle',align:'center',fontFace:setFontStyle,bold:true,fill:'FFFFFF',color:'000000', charSpacing:2, fontSize:14, margin:10 } };
                        tableColArr.push(colTempArr);                  
                      }
                    }
                  }
                  tableArr.push(tableColArr);
                } 
                if(key == 'rows'){
                  var pageSize = 600000000;
                  if(elementRowCol.length >= pageSize){
                    var pageCount =  Math.ceil(elementRowCol.length / pageSize);
                    console.log('pageCount===>',pageCount);
                    for (let pg = 1; pg <= pageCount; pg++) {
                      var page = pg;                  
                      //console.log('page===>',page);
                      tableArrTEST.push(tableColArr);
                      elementRowCol.forEach((eleRow,j) => {
                        var rowTempArr = [];
                        if (j >= pageSize * (page - 1) && j < pageSize * page){
                          var rowTempArr = [];
                          if (j % 2) { // even
                            for (let index = 0; index < colKey.length; index++) {
                              const Ckey = colKey[index];
                              if(typeof eleRow[Ckey] == 'object'){
                                var rwtxt =  eleRow[Ckey].join('\n'); 
                                rowTempArr.push({text: rwtxt, options:{ valign:'middle', align:'left', fontFace:setFontStyle, fill: evenRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                              } else {
                                rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: evenRowClr, color: '000000' }});
                              }
                              
                            }
                          }else{  // odd
                            for (let index = 0; index < colKey.length; index++) {
                              const Ckey = colKey[index];
                              if(typeof eleRow[Ckey] == 'object'){
                                var rwtxt =  eleRow[Ckey].join('\n'); 
                                rowTempArr.push({text: rwtxt, options:{ valign:'middle', align:'left', fontFace:setFontStyle, fill: oddRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                              } else {
                                rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: oddRowClr, color: '000000' }});
                              }
                            }
                          }
                          if(rowTempArr){
                            tableArrTEST.push(rowTempArr);
                          }
                        }
                      });  
                      if(tableArrTEST){
                        tableArrTemp.push(tableArrTEST);   
                        tableArrTEST = [];           
                      }
                    }
                  } else {
                    elementRowCol.forEach((eleRow,j) => {
                      var rowTempArr = [];
                      if (j % 2) { // even
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          if(typeof eleRow[Ckey] == 'object'){
                            var rwtxt =  eleRow[Ckey].join('\n'); 
                            rowTempArr.push({text: rwtxt, options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: evenRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                          } else {
                            rowTempArr.push({text: eleRow[Ckey], options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: evenRowClr, color: '000000' }});
                          }
                        }
                      }else{  // odd
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          if(typeof eleRow[Ckey] == 'object'){
                            var rwtxt =  eleRow[Ckey].join('\n'); 
                            rowTempArr.push({text: rwtxt, options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: oddRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                          } else {
                            rowTempArr.push({text: eleRow[Ckey], options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: oddRowClr, color: '000000' }});
                          }
                        }
                      }
                      tableArr.push(rowTempArr);
                    });
                  }
                }
              }
            }
            console.log('5tableArrTemp------------->',tableArrTemp);
            console.log('5 tableArr------------->',tableArr);
            if(!this.isEmpty(tableArrTemp)){
              for (let k = 0; k < tableArrTemp.length; k++) {
                const eleTBL = tableArrTemp[k];
                if(k==0){
                  slide.addTable(eleTBL, {  x:0.5, y:2.80, w:12.4, colW:[5.4,2.5,2,2.5], margin:5, fontSize:10, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true, border:{ pt:2, color: oppClr } });
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:4.73, y:3.01, w:0.36, h:0.35 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:7.25, y:3.01, w:0.36, h:0.35 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:9.23, y:3.01, w:0.36, h:0.35 }); 
                }else{
                  var slide = pptx.addSlide('OPPORTUNITY_AREAS_SLIDE'); 
                  this.headerSection(pptx, slide, setFontStyle, 'OPPORTUNITY AREAS FOR TATA COMM.', titleBackBgColor, titleBgColor = '3D86C6');
                  var oppAreaName = element.category.toUpperCase();
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_bg1_icon.png'), x:0.45, y:1.54, w:0.98, h:1.02 }); 
                  slide.addText( oppAreaName, { shape:pptx.ShapeType.rect, x:1.54, y:1.8,w:11.33, h:0.47, valign:'middle', align:'center', fontSize:16, fontFace: setFontStyle, color:'FFFFFF', bold:true, autoFit:true, fill: oppClr });
                  slide.addTable(eleTBL, {  x:0.5, y:2.80, w:12.4, colW:[5.4,2.5,2,2.5], margin:5, fontSize:10, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true, border:{ pt:2, color: oppClr} });
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:4.73, y:3.01, w:0.36, h:0.35 });
                   slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:7.25, y:3.01, w:0.36, h:0.35 });
                    slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:9.23, y:3.01, w:0.36, h:0.35 }); 
                }
              }
            } else if (!this.isEmpty(tableArr)){
              slide.addTable(tableArr, {  x:0.5, y:2.80, w:12.4, colW:[4.3,2.6,5.4], margin:5, fontSize:10, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true, border:{ pt:2, color:oppClr} }); //colW:[5.4,2.5,2,2.5],
              slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:3.63, y:2.9, w:0.36, h:0.35 }); 
              slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:6.75, y:2.9, w:0.36, h:0.35 }); 
              // slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:10.23, y:3.01, w:0.36, h:0.35 }); 
            }
          }
          
        } else if(element.category_key == 'opp_area_4'){
          console.log('opp_area_4')
          var oppClr = '09BDDD';
          var evenRowClr = 'FFFFFF'; var oddRowClr = 'E7FAFE'; // 'CEF6FD';
          var slide = pptx.addSlide('OPPORTUNITY_AREAS_SLIDE');    
          this.headerSection(pptx, slide, setFontStyle, 'OPPORTUNITY AREAS FOR TATA COMM.', titleBackBgColor, titleBgColor = '3D86C6');
          var oppAreaName = element.category.toUpperCase();
          slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_mr4_icon.png'), x:0.45, y:1.54, w:0.98, h:1.02 }); 
          slide.addText( oppAreaName, { shape:pptx.ShapeType.rect, x:1.54, y:1.8,w:11.33, h:0.47, valign:'middle', align:'center', fontSize:16, fontFace: setFontStyle, color:'FFFFFF', bold:true, autoFit:true, fill: oppClr });

          if(!this.isEmpty(element.data)){
            var tableData = element.data;
            var tableArr = [];
            var tableArrTEST = []; var tableArrTemp = [];
            var tableColArr = [];
            var colKey = [];
            for (const key in tableData) {
              if (tableData.hasOwnProperty(key)) {
                const elementRowCol = tableData[key];
                if(key == 'columns'){
                  for (const keyCol in elementRowCol) {
                    if (elementRowCol.hasOwnProperty(keyCol)) {
                      if(keyCol != 'focus_areas'){
                        colKey.push(keyCol);
                        var colTempArr = { text: elementRowCol[keyCol], options:{valign:'middle',align:'center',fontFace:setFontStyle,bold:true,fill:'FFFFFF',color:'000000', charSpacing:2, fontSize:14, margin:10 } };
                        tableColArr.push(colTempArr);
                      }
                    }
                  }
                  tableArr.push(tableColArr);
                } 
                if(key == 'rows'){
                  var pageSize = 600000000;
                  if(elementRowCol.length >= pageSize){
                    var pageCount =  Math.ceil(elementRowCol.length / pageSize);
                    console.log('pageCount===>',pageCount);
                    for (let pg = 1; pg <= pageCount; pg++) {
                      var page = pg;                  
                      //console.log('page===>',page);
                      tableArrTEST.push(tableColArr);
                      elementRowCol.forEach((eleRow,j) => {
                        var rowTempArr = [];
                        if (j >= pageSize * (page - 1) && j < pageSize * page){
                          var rowTempArr = [];
                          if (j % 2) { // even
                            for (let index = 0; index < colKey.length; index++) {
                              const Ckey = colKey[index];
                              if(typeof eleRow[Ckey] == 'object'){
                                var rwtxt =  eleRow[Ckey].join('\n'); 
                                rowTempArr.push({text: rwtxt, options:{ valign:'middle', align:'left', fontFace:setFontStyle, fill: evenRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                              } else {
                                rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: evenRowClr, color: '000000' }});
                              }
                              
                            }
                          }else{  // odd
                            for (let index = 0; index < colKey.length; index++) {
                              const Ckey = colKey[index];
                              if(typeof eleRow[Ckey] == 'object'){
                                var rwtxt =  eleRow[Ckey].join('\n'); 
                                rowTempArr.push({text: rwtxt, options:{ valign:'middle', align:'left', fontFace:setFontStyle, fill: oddRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                              } else {
                                rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: oddRowClr, color: '000000' }});
                              }
                            }
                          }
                          if(rowTempArr){
                            tableArrTEST.push(rowTempArr);
                          }
                        }
                      });  
                      if(tableArrTEST){
                        tableArrTemp.push(tableArrTEST);   
                        tableArrTEST = [];           
                      }
                    }
                  } else {
                    elementRowCol.forEach((eleRow,j) => {
                      var rowTempArr = [];
                      if (j % 2) { // even
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          if(typeof eleRow[Ckey] == 'object'){
                            var rwtxt =  eleRow[Ckey].join('\n'); 
                            rowTempArr.push({text: rwtxt, options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: evenRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                          } else {
                            rowTempArr.push({text: eleRow[Ckey], options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: evenRowClr, color: '000000' }});
                          }
                        }
                      }else{  // odd
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          if(typeof eleRow[Ckey] == 'object'){
                            var rwtxt =  eleRow[Ckey].join('\n'); 
                            rowTempArr.push({text: rwtxt, options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: oddRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                          } else {
                            rowTempArr.push({text: eleRow[Ckey], options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: oddRowClr, color: '000000' }});
                          }
                        }
                      }
                      tableArr.push(rowTempArr);
                    });
                  }
                }
              }
            }
            console.log('6 tableArrTemp------------->',tableArrTemp);
            console.log('6 tableArr------------->',tableArr);
            if(!this.isEmpty(tableArrTemp)){
              for (let k = 0; k < tableArrTemp.length; k++) {
                const eleTBL = tableArrTemp[k];
                if(k==0){
                  slide.addTable(eleTBL, {  x:0.5, y:2.80, w:12.4, colW:[5.4,2.5,2,2.5], margin:5, fontSize:10, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true, border:{ pt:2, color: oppClr } });
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:4.73, y:3.01, w:0.36, h:0.35 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:7.25, y:3.01, w:0.36, h:0.35 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:9.23, y:3.01, w:0.36, h:0.35 }); 
                }else{
                  var slide = pptx.addSlide('OPPORTUNITY_AREAS_SLIDE'); 
                  this.headerSection(pptx, slide, setFontStyle, 'OPPORTUNITY AREAS FOR TATA COMM.', titleBackBgColor, titleBgColor = '3D86C6');
                  var oppAreaName = element.category.toUpperCase();
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_bg1_icon.png'), x:0.45, y:1.54, w:0.98, h:1.02 }); 
                  slide.addText( oppAreaName, { shape:pptx.ShapeType.rect, x:1.54, y:1.8,w:11.33, h:0.47, valign:'middle', align:'center', fontSize:16, fontFace: setFontStyle, color:'FFFFFF', bold:true, autoFit:true, fill: oppClr });
                  slide.addTable(eleTBL, {  x:0.5, y:2.80, w:12.4, colW:[5.4,2.5,2,2.5], margin:5, fontSize:10, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true, border:{ pt:2, color: oppClr} });
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:4.73, y:3.01, w:0.36, h:0.35 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:7.25, y:3.01, w:0.36, h:0.35 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:9.23, y:3.01, w:0.36, h:0.35 }); 
                }
              }
            } else if (!this.isEmpty(tableArr)){
              slide.addTable(tableArr, {  x:0.5, y:2.80, w:12.4, colW:[4.3,2.6,5.4], margin:5, fontSize:10, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true, border:{ pt:2, color:oppClr} }); //colW:[5.4,2.5,2,2.5],
              slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:3.63, y:2.9, w:0.36, h:0.35 }); 
              slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:6.75, y:2.9, w:0.36, h:0.35 }); 
              // slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:10.23, y:3.01, w:0.36, h:0.35 }); 
            }
          }
          
        } else if(element.category_key == 'opp_area_5'){
          console.log('opp_area_5')
          var oppClr = 'B0BC25';
          var evenRowClr = 'FFFFFF'; var oddRowClr = 'f9fbea'; // 'f4f7d4';
          var slide = pptx.addSlide('OPPORTUNITY_AREAS_SLIDE');    
          this.headerSection(pptx, slide, setFontStyle, 'OPPORTUNITY AREAS FOR TATA COMM.', titleBackBgColor, titleBgColor = '3D86C6');
          var oppAreaName = element.category.toUpperCase();
          slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_ba5_icon.png'), x:0.45, y:1.54, w:0.98, h:1.02 }); 
          slide.addText( oppAreaName, { shape:pptx.ShapeType.rect, x:1.54, y:1.8,w:11.33, h:0.47, valign:'middle', align:'center', fontSize:16, fontFace: setFontStyle, color:'FFFFFF', bold:true, autoFit:true, fill: oppClr });

          if(!this.isEmpty(element.data)){
            var tableData = element.data;
            var tableArr = [];
            var tableArrTEST = []; var tableArrTemp = [];
            var tableColArr = [];
            var colKey = [];
            for (const key in tableData) {
              if (tableData.hasOwnProperty(key)) {
                const elementRowCol = tableData[key];
                if(key == 'columns'){
                  for (const keyCol in elementRowCol) {
                    if (elementRowCol.hasOwnProperty(keyCol)) {
                      if(keyCol != 'focus_areas'){
                        colKey.push(keyCol);
                        var colTempArr = { text: elementRowCol[keyCol], options:{valign:'middle',align:'center',fontFace:setFontStyle,bold:true,fill:'FFFFFF',color:'000000', charSpacing:2, fontSize:14, margin:10 } };
                        tableColArr.push(colTempArr);                  
                      }
                    }
                  }
                  tableArr.push(tableColArr);
                } 
                if(key == 'rows'){
                  var pageSize = 600000000;
                  if(elementRowCol.length >= pageSize){
                    var pageCount =  Math.ceil(elementRowCol.length / pageSize);
                    console.log('pageCount===>',pageCount);
                    for (let pg = 1; pg <= pageCount; pg++) {
                      var page = pg;                  
                      //console.log('page===>',page);
                      tableArrTEST.push(tableColArr);
                      elementRowCol.forEach((eleRow,j) => {
                        var rowTempArr = [];
                        if (j >= pageSize * (page - 1) && j < pageSize * page){
                          var rowTempArr = [];
                          if (j % 2) { // even
                            for (let index = 0; index < colKey.length; index++) {
                              const Ckey = colKey[index];
                              if(typeof eleRow[Ckey] == 'object'){
                                var rwtxt =  eleRow[Ckey].join('\n'); 
                                rowTempArr.push({text: rwtxt, options:{ valign:'middle', align:'left', fontFace:setFontStyle, fill: evenRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                              } else {
                                rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: evenRowClr, color: '000000' }});
                              }
                              
                            }
                          }else{  // odd
                            for (let index = 0; index < colKey.length; index++) {
                              const Ckey = colKey[index];
                              if(typeof eleRow[Ckey] == 'object'){
                                var rwtxt =  eleRow[Ckey].join('\n'); 
                                rowTempArr.push({text: rwtxt, options:{ valign:'middle', align:'left', fontFace:setFontStyle, fill: oddRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                              } else {
                                rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace:setFontStyle, fill: oddRowClr, color: '000000' }});
                              }
                            }
                          }
                          if(rowTempArr){
                            tableArrTEST.push(rowTempArr);
                          }
                        }
                      });  
                      if(tableArrTEST){
                        tableArrTemp.push(tableArrTEST);   
                        tableArrTEST = [];           
                      }
                    }
                  } else {
                    elementRowCol.forEach((eleRow,j) => {
                      var rowTempArr = [];
                      if (j % 2) { // even
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          if(typeof eleRow[Ckey] == 'object'){
                            var rwtxt =  eleRow[Ckey].join('\n'); 
                            rowTempArr.push({text: rwtxt, options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: evenRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                          } else {
                            rowTempArr.push({text: eleRow[Ckey], options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: evenRowClr, color: '000000' }});
                          }
                        }
                      }else{  // odd
                        for (let index = 0; index < colKey.length; index++) {
                          const Ckey = colKey[index];
                          if(typeof eleRow[Ckey] == 'object'){
                            var rwtxt =  eleRow[Ckey].join('\n'); 
                            rowTempArr.push({text: rwtxt, options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: oddRowClr, color: '000000',bullet:{ marginPt: 10 } }});
                          } else {
                            rowTempArr.push({text: eleRow[Ckey], options:{ valign:'top', align:'left', fontFace:setFontStyle, fill: oddRowClr, color: '000000' }});
                          }
                        }
                      }
                      tableArr.push(rowTempArr);
                    });
                  }
                }
              }
            }
            console.log('7 tableArrTemp------------->',tableArrTemp);
            console.log('7 tableArr------------->',tableArr);
            if(!this.isEmpty(tableArrTemp)){
              for (let k = 0; k < tableArrTemp.length; k++) {
                const eleTBL = tableArrTemp[k];
                if(k==0){
                  slide.addTable(eleTBL, {  x:0.5, y:2.80, w:12.4, colW:[5.4,2.5,2,2.5], margin:5, fontSize:10, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true, border:{ pt:2, color: oppClr } });
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:4.73, y:3.01, w:0.36, h:0.35 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:7.25, y:3.01, w:0.36, h:0.35 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:9.23, y:3.01, w:0.36, h:0.35 }); 
                }else{
                  var slide = pptx.addSlide('OPPORTUNITY_AREAS_SLIDE'); 
                  this.headerSection(pptx, slide, setFontStyle, 'OPPORTUNITY AREAS FOR TATA COMM.', titleBackBgColor, titleBgColor = '3D86C6');
                  var oppAreaName = element.category.toUpperCase();
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_bg1_icon.png'), x:0.45, y:1.54, w:0.98, h:1.02 }); 
                  slide.addText( oppAreaName, { shape:pptx.ShapeType.rect, x:1.54, y:1.8,w:11.33, h:0.47, valign:'middle', align:'center', fontSize:16, fontFace: setFontStyle, color:'FFFFFF', bold:true, autoFit:true, fill: oppClr });
                  slide.addTable(eleTBL, {  x:0.5, y:2.80, w:12.4, colW:[5.4,2.5,2,2.5], margin:5, fontSize:10, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true, border:{ pt:2, color: oppClr} });
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:4.73, y:3.01, w:0.36, h:0.35 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:7.25, y:3.01, w:0.36, h:0.35 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:9.23, y:3.01, w:0.36, h:0.35 }); 
                }
              }
            } else if (!this.isEmpty(tableArr)){
              slide.addTable(tableArr, {  x:0.5, y:2.80, w:12.4, colW:[4.3,2.6,5.4], margin:5, fontSize:10, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true, border:{ pt:2, color:oppClr} }); //colW:[5.4,2.5,2,2.5],
              slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:3.63, y:2.9, w:0.36, h:0.35 }); 
              slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:6.75, y:2.9, w:0.36, h:0.35 }); 
              // slide.addImage({ path: require('../../../../assets/insight_ppt_img/opportunity_area_arrow_icon.png'), x:10.23, y:3.01, w:0.36, h:0.35 }); 
            }
          }
          
        } 
      }
    }

  }

  ppt_digitalStrategy_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, resData){
    pptx.defineSlideMaster({ 
      title: 'DIGITAL_STRATEGY_SLIDE', bkgd:  'ffffff'  ,
      objects: [{ 'image': { path: require('../../../../assets/insight_ppt_img/tata_text_logo_blue.png'), x:0.1, y:0, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_logo_img_blue.png') , x:'92%', y:'0%' } }]    
    });
    if(!this.isEmpty(resData)){
      this.ppt_header_slide(pptx,'DIGITAL STRATEGY',setFontStyle);  
      var slide = pptx.addSlide('DIGITAL_STRATEGY_SLIDE');    
      this.headerSection(pptx, slide, setFontStyle, 'DIGITAL STRATEGY', titleBackBgColor, titleBgColor = '571845');
      var ascColorArr = ['FFFFFF','F7EAF3','EFD6E8','E7C1DC','DFADD0','D798C4','CF84B9','C770AD','BF5BA1','B74796','AF328A'];
      
      if(!this.isEmpty(resData.status)){
        var clrTbl = [];
        var initPos = 0.5;
        var initPosTxt = 0.37;
        var imgArr = {
          M_9_1:{ path: require('../../../../assets/insight_ppt_img/ds_networkTransformation_icon.png'), w:0.7, h:0.62 },
          M_9_2:{ path: require('../../../../assets/insight_ppt_img/ds_cyberRisk_icon.png'), w:0.4, h:0.53 }, 
          M_9_3:{ path: require('../../../../assets/insight_ppt_img/ds_collaboration_icon.png'), w:0.63, h:0.52 },
          M_9_4:{ path: require('../../../../assets/insight_ppt_img/ds_cloudFirstStrategy_icon.png'), w:0.6, h:0.34 },
          M_9_5:{ path: require('../../../../assets/insight_ppt_img/ds_automation_icon.png'), w:0.61, h:0.61 },
          M_9_6:{ path: require('../../../../assets/insight_ppt_img/ds_connectedEcosystem_icon.png'), w:0.67, h:0.65 },
          M_9_7:{ path: require('../../../../assets/insight_ppt_img/ds_dataLakeBD_icon.png'), w:0.69, h:0.54 },
          M_9_8:{ path: require('../../../../assets/insight_ppt_img/ds_security_cion.png'), w:0.45, h:0.54 },
          M_9_9:{ path: require('../../../../assets/insight_ppt_img/ds_blockchain_icon.png'), w:0.67, h:0.67 },
          M_9_10:{ path: require('../../../../assets/insight_ppt_img/ds_arvr_icon.png'), w:0.64, h:0.64 }
        };
        resData.status.forEach((eleDS,index) => {
          clrTbl.push({ text:'',options:{ fill : ascColorArr[eleDS.color_val] }});
          if(eleDS.active){
            slide.addImage({ path: require('../../../../assets/insight_ppt_img/ds_img_pink.png'), x: initPos, y:1.87, w:1.07, h:1.16 }); 
          }else{
            slide.addImage({ path: require('../../../../assets/insight_ppt_img/ds_img_gray.png'), x: initPos, y:1.87, w:1.07, h:1.16 }); 
          }
          initPos = initPos + 1.24;
          if(index == 0){
            //slide.addImage({ path: require('../../../../assets/insight_ppt_img/ds_networkTransformation_icon.png'), x: 0.66, y:2.03, w:0.7, h:0.62 }); 
            imgArr[eleDS.sub_mod_id].x = 0.66;
            imgArr[eleDS.sub_mod_id].y = 2.03;
          } else if(index == 1){
            //slide.addImage({ path: require('../../../../assets/insight_ppt_img/ds_cyberRisk_icon.png'), x: 2.08, y:2.11, w:0.4, h:0.53 }); 
            imgArr[eleDS.sub_mod_id].x = 2.08;
            imgArr[eleDS.sub_mod_id].y = 2.11;
          } else if(index == 2){
            //slide.addImage({ path: require('../../../../assets/insight_ppt_img/ds_collaboration_icon.png'), x: 3.2, y:2.12, w:0.63, h:0.52 }); 
            imgArr[eleDS.sub_mod_id].x = 3.2;
            imgArr[eleDS.sub_mod_id].y = 2.12;
          } else if(index == 3){
            //slide.addImage({ path: require('../../../../assets/insight_ppt_img/ds_cloudFirstStrategy_icon.png'), x: 4.45, y:2.22, w:0.6, h:0.34 }); 
            imgArr[eleDS.sub_mod_id].x = 4.45;
            imgArr[eleDS.sub_mod_id].y = 2.22;
          } else if(index == 4){
            //slide.addImage({ path: require('../../../../assets/insight_ppt_img/ds_automation_icon.png'), x: 5.65, y:2.08, w:0.61, h:0.61 }); 
            imgArr[eleDS.sub_mod_id].x = 5.65;
            imgArr[eleDS.sub_mod_id].y = 2.08;
          } else if(index == 5){
            //slide.addImage({ path: require('../../../../assets/insight_ppt_img/ds_connectedEcosystem_icon.png'), x: 6.91, y:2.1, w:0.67, h:0.65 }); 
            imgArr[eleDS.sub_mod_id].x = 7;
            imgArr[eleDS.sub_mod_id].y = 2.1;
          } else if(index == 6){
            //slide.addImage({ path: require('../../../../assets/insight_ppt_img/ds_dataLakeBD_icon.png'), x: 8.15, y:2.14, w:0.69, h:0.54 }); 
            imgArr[eleDS.sub_mod_id].x = 8.15;
            imgArr[eleDS.sub_mod_id].y = 2.14;
          } else if(index == 7){
            //slide.addImage({ path: require('../../../../assets/insight_ppt_img/ds_security_cion.png'), x: 9.5, y:2.14, w:0.45, h:0.54 }); 
            imgArr[eleDS.sub_mod_id].x = 9.5;
            imgArr[eleDS.sub_mod_id].y = 2.14;
          } else if(index == 8){
            //slide.addImage({ path: require('../../../../assets/insight_ppt_img/ds_blockchain_icon.png'), x: 10.6, y:2.05, w:0.67, h:0.67 }); 
            imgArr[eleDS.sub_mod_id].x = 10.6;
            imgArr[eleDS.sub_mod_id].y = 2.05;
          } else if(index == 9){
            //slide.addImage({ path: require('../../../../assets/insight_ppt_img/ds_arvr_icon.png'), x: 11.9, y:2.07, w:0.64, h:0.64 }); 
            imgArr[eleDS.sub_mod_id].x = 11.9;
            imgArr[eleDS.sub_mod_id].y = 2.07;
          }
          //console.log('eleDS.sub_mod_id@@@@@@@@@@@@->'+eleDS.sub_mod_id,imgArr[eleDS.sub_mod_id]);
          slide.addImage(imgArr[eleDS.sub_mod_id]); 
          slide.addText( eleDS.category, { shape:pptx.ShapeType.rect, x: initPosTxt, y:3.16, w:1.5, h:0.51, valign:'middle', align:'center', fontSize:12, fontFace: setFontStyle, color:'000000',bold:true, autoFit:true });
          initPosTxt = initPosTxt + 1.24;
        });
        
        slide.addTable([clrTbl], {  x:0.37, y:4, w:12.46, h:2.45, valign:'middle', align:'center', fontSize:10, border:{ pt:1, color:'000000'} });
      }
      if(!this.isEmpty(resData.insights)){
        var LinesPerSlide = 9;
        var charLendPerSlide = 150; 
        resData.insights.forEach(dsInsightsEle => {
          var clrTbl = [];
          var initPos = 0.5;
          var initPosTxt = 0.37;
          var imgArr = {
            M_9_1:{ path: require('../../../../assets/insight_ppt_img/ds_networkTransformation_icon.png'), w:0.7, h:0.62 },
            M_9_2:{ path: require('../../../../assets/insight_ppt_img/ds_cyberRisk_icon.png'), w:0.4, h:0.53 }, 
            M_9_3:{ path: require('../../../../assets/insight_ppt_img/ds_collaboration_icon.png'), w:0.63, h:0.52 },
            M_9_4:{ path: require('../../../../assets/insight_ppt_img/ds_cloudFirstStrategy_icon.png'), w:0.6, h:0.34 },
            M_9_5:{ path: require('../../../../assets/insight_ppt_img/ds_automation_icon.png'), w:0.61, h:0.61 },
            M_9_6:{ path: require('../../../../assets/insight_ppt_img/ds_connectedEcosystem_icon.png'), w:0.67, h:0.65 },
            M_9_7:{ path: require('../../../../assets/insight_ppt_img/ds_dataLakeBD_icon.png'), w:0.69, h:0.54 },
            M_9_8:{ path: require('../../../../assets/insight_ppt_img/ds_security_cion.png'), w:0.45, h:0.54 },
            M_9_9:{ path: require('../../../../assets/insight_ppt_img/ds_blockchain_icon.png'), w:0.67, h:0.67 },
            M_9_10:{ path: require('../../../../assets/insight_ppt_img/ds_arvr_icon.png'), w:0.64, h:0.64 }
          };
          var slide = pptx.addSlide('DIGITAL_STRATEGY_SLIDE');
          var headStr = 'DIGITAL STRATEGY :' + dsInsightsEle.category;    
          slide.addText(headStr.toUpperCase(), { x:0.44, y:0.95, w:12.25, h:0.5, valign:'middle', align:'left', fontSize:28, color:'1B60AB', fontFace: setFontStyle, bold:true });  
          resData.status.forEach((eleDS,index) => {
            if(eleDS.sub_mod_id == dsInsightsEle.sub_mod_id){
              clrTbl.push({ text:'',options:{ fill : ascColorArr[eleDS.color_val] }});
              slide.addImage({ path: require('../../../../assets/insight_ppt_img/ds_img_pink.png'), x: initPos, y:1.87, w:1.07, h:1.16 }); 
            }else{
              clrTbl.push({ text:'',options:{ fill : '7F7F7F' }});
              slide.addImage({ path: require('../../../../assets/insight_ppt_img/ds_img_gray.png'), x: initPos, y:1.87, w:1.07, h:1.16 }); 
            }
            initPos = initPos + 1.24;
            if(index == 0){
              imgArr[eleDS.sub_mod_id].x = 0.66; imgArr[eleDS.sub_mod_id].y = 2.03;
            } else if(index == 1){
              imgArr[eleDS.sub_mod_id].x = 2.08; imgArr[eleDS.sub_mod_id].y = 2.11;
            } else if(index == 2){
              imgArr[eleDS.sub_mod_id].x = 3.2; imgArr[eleDS.sub_mod_id].y = 2.12;
            } else if(index == 3){
              imgArr[eleDS.sub_mod_id].x = 4.45; imgArr[eleDS.sub_mod_id].y = 2.22;
            } else if(index == 4){
              imgArr[eleDS.sub_mod_id].x = 5.65; imgArr[eleDS.sub_mod_id].y = 2.08;
            } else if(index == 5){
              imgArr[eleDS.sub_mod_id].x = 7; imgArr[eleDS.sub_mod_id].y = 2.1;
            } else if(index == 6){
              imgArr[eleDS.sub_mod_id].x = 8.15; imgArr[eleDS.sub_mod_id].y = 2.14;
            } else if(index == 7){
              imgArr[eleDS.sub_mod_id].x = 9.5; imgArr[eleDS.sub_mod_id].y = 2.14;
            } else if(index == 8){
              imgArr[eleDS.sub_mod_id].x = 10.6; imgArr[eleDS.sub_mod_id].y = 2.05;
            } else if(index == 9){
              imgArr[eleDS.sub_mod_id].x = 11.9; imgArr[eleDS.sub_mod_id].y = 2.07;
            }
            
            slide.addImage(imgArr[eleDS.sub_mod_id]); 
            slide.addText( eleDS.category, { shape:pptx.ShapeType.rect, x: initPosTxt, y:3.16, w:1.5, h:0.51, valign:'middle', align:'center', fontSize:12, fontFace: setFontStyle, color:'000000',bold:true, autoFit:true });
            initPosTxt = initPosTxt + 1.24;
          });
          
          slide.addTable([clrTbl], {  x:0.4, y:3.7, w:12.46, h:0.4, valign:'middle', align:'center', fontSize:10, border:{ pt:1, color:'000000'} });
          
          var subDataCatPointsDs = []; var subDataCatPointsDsMain = [];
          dsInsightsEle.insight_data.forEach((mainsubDataEle,k) => {
            var resArr = this.splitIntoLines(mainsubDataEle.insight, charLendPerSlide);
            if(resArr){
              for (let index = 0; index < resArr.length; index++) {
                const newLTxt = resArr[index];
                if(index == 0 && (resArr.length == 1)){
                  subDataCatPointsDs.push({text: newLTxt, options: { bullet: false, breakLine: true}});  
                }else if(index == 0){
                  subDataCatPointsDs.push({text: newLTxt + " ", options: { bullet: false }});  
                }else{
                  subDataCatPointsDs.push({text: newLTxt + " ", options: { bullet:false, breakLine: true }});  
                }
              }
              if(k == (dsInsightsEle.insight_data.length - 1)){
                console.log('Digital Strategy INNNER===========================>'+LinesPerSlide, subDataCatPointsDs);
                if(subDataCatPointsDs){
                  if(subDataCatPointsDs.length <= 9){
                    LinesPerSlide = 9;
                    subDataCatPointsDsMain = this.chunkArr(subDataCatPointsDs,LinesPerSlide);
                    subDataCatPointsDs = [];
                  }else{
                    var fisrt9EleArr = subDataCatPointsDs.slice(0,8);
                    var otherEleArr = subDataCatPointsDs.slice(8,subDataCatPointsDs.length); 
                    LinesPerSlide = 20;
                    var subDataCatPointsDsMainTemp = this.chunkArr(otherEleArr,LinesPerSlide);
                    subDataCatPointsDsMain.push(fisrt9EleArr);
                    if(subDataCatPointsDsMainTemp.length > 0){
                      subDataCatPointsDsMainTemp.forEach(element => {
                        subDataCatPointsDsMain.push(element);
                      });
                    }
                    subDataCatPointsDs = [];
                  }
                }
              }
            }
          });
          console.log('Digital Strategy INNNER MAIN ===========================>', subDataCatPointsDsMain);
          if(subDataCatPointsDsMain){
            for (let indx = 0; indx < subDataCatPointsDsMain.length; indx++) {
              const elemP = subDataCatPointsDsMain[indx];
              if(indx == 0){
                slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.37, y:4.5,w:12.47, h:2.8, margin:5, valign:'top', align:'left', fontSize:12, fontFace: setFontStyle, color:'595959', autoFit:true, lineSize:2, line: { pt:'2', color:'AF328A' }, lineSpacing:20 });      
              }else{
                // add new slide
                var slide = pptx.addSlide('DIGITAL_STRATEGY_SLIDE');
                var headStr = 'DIGITAL STRATEGY :' + dsInsightsEle.category;    
                slide.addText(headStr.toUpperCase(), { x:0.44, y:0.95, w:12.25, h:0.5, valign:'middle', align:'left', fontSize:28, color:'1B60AB', fontFace: setFontStyle, bold:true });  
                
                slide.addText(elemP, { shape:pptx.ShapeType.rect, x:0.37, y:1.6,w:12.47, h:5.7, margin:5, valign:'top', align:'left', fontSize:12, fontFace: setFontStyle, color:'595959', autoFit:true, lineSize:2, line: { pt:'2', color:'AF328A' }, lineSpacing:20 });      
              }
            }
          }
          // OLD Logic
          // var insData = [];
          // if(!this.isEmpty(dsInsightsEle.insight_data)){
          //   dsInsightsEle.insight_data.forEach(eleInsData => {
          //     insData.push({text:eleInsData.insight, options:{ bullet:true }});
          //   });
          // }
          // slide.addText( insData, { shape:pptx.ShapeType.rect, x:0.37, y:4.5,w:12.47, h:2.8, margin:5, valign:'top', align:'left', fontSize:12, fontFace: setFontStyle, color:'595959', autoFit:true, lineSize:2, line: { pt:'2', color:'AF328A' }, lineSpacing:20 });
        });
      }
    }
  }

  ppt_ictVendors_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, resData){
    pptx.defineSlideMaster({ 
      title: 'ICT_VENDOR_SLIDE', bkgd:  'ffffff'  ,
      objects: [{ 'image': { path: require('../../../../assets/insight_ppt_img/tata_text_logo_blue.png'), x:0.1, y:0, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_logo_img_blue.png') , x:'92%', y:'0%' } }]    
    });
    var lobColor = '585E12'; var lobborderClr = 'B0BC25';
    var dmiFlag = false;
    if(!this.isEmpty(resData)){
      this.ppt_header_slide(pptx,'ICT AND VENDOR LANDSCAPE',setFontStyle);  
      if(!this.isEmpty(resData.ict_data_bar_graph) || !this.isEmpty(resData.ict_data) || !this.isEmpty(resData.decision_making_insights)){
        var slide = pptx.addSlide('ICT_VENDOR_SLIDE');    
        this.headerSection(pptx, slide, setFontStyle, 'ICT VENDOR/ PARTNER LANDSCAPE', titleBackBgColor, titleBgColor = lobColor);
      }
  
      // Stack bar graph 
      if(!this.isEmpty(resData.ict_data_bar_graph)){
        dmiFlag = true;
        var arrDataRegions = resData.ict_data_bar_graph;
        // var arrDataRegions = [
        //   {
        //     name  : 'Addressable Budget',
        //     labels: ['Network', 'Security', 'Cloud', 'UCC', 'Mobility and loT', 'Mes'],
        //     values: [17, 26, 53, 100, 75, 22]
        //   },
        //   {
        //     name  : 'Total Budget',
        //     labels: ['Network', 'Security', 'Cloud', 'UCC', 'Mobility and loT', 'Mes'],
        //     values: [55, 43, 70, 90, 80, 44]
        //   }
        // ];
        var optsChartBar2 = { x:0.4, y:1.8, w:7.90, h:5.45,
          barDir: 'col',
          barGrouping: 'stacked',
          barGapWidthPct: 140,
          dataLabelColor   : 'FFFFFF',
          dataLabelFontFace: setFontStyle,
          dataLabelFontSize: 12,
          dataLabelFontBold: true,
          showValue        : false,
    
          catAxisLabelColor   : '595959',
          catAxisLabelFontFace: setFontStyle,
          catAxisLabelFontSize: 11,
          catAxisOrientation  : 'minMax',
          
          catGridLine: { style: 'none' },
          valGridLine: { style: 'none' },
          valAxisLabelColor:'595959',
          valAxisLabelFontFace: setFontStyle,
          valAxisLabelFontSize: 12,
          valAxisLineShow:false,
    
          chartColors: ['DAE370','848D1C'],
          
          showLegend: true,
          legendPos :  'b',
          legendFontFace: setFontStyle,
          legendFontSize: 12,
          legendColor: '595959',
    
          showTitle : true,
          title: 'TOTAL AND ADDRESSABLE ICT BUDGET (USD)',
          titleFontSize: 14,
          titleColor: lobColor,
          titleFontFace:setFontStyle
        };
        slide.addChart( pptx.charts.BAR, arrDataRegions, optsChartBar2 );
      }

      // ICT VENDOR TABLE
      if(!this.isEmpty(resData.ict_data)){
        dmiFlag = true;
        var tableData = resData.ict_data;
          var tableArr = [];
          var tableColArr = [];
          var colKey = [];
          for (const key in tableData) {
            if (tableData.hasOwnProperty(key)) {
              const elementRowCol = tableData[key];
              if(key == 'columns'){
                for (const keyCol in elementRowCol) {
                  if (elementRowCol.hasOwnProperty(keyCol)) {
                    colKey.push(keyCol);
                    var colTempArr = { text: elementRowCol[keyCol], options:{ valign:'middle',align:'center', fontFace: setFontStyle, fontSize: 14,color:'595959',fill:'FFFFFF', bold:true } };
                    tableColArr.push(colTempArr);                  
                  }
                }
                tableArr.push(tableColArr);
              } 
              if(key == 'rows'){                
                elementRowCol.forEach((eleRow,j) => {
                  var rowTempArr = [];
                  if (j % 2) { // even
                    for (let index = 0; index < colKey.length; index++) {
                      const Ckey = colKey[index];
                      rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace: setFontStyle, fontSize: 12, color:'595959',fill:'EFF2D3' }});
                    }
                  }else{  // odd
                    for (let index = 0; index < colKey.length; index++) {
                      const Ckey = colKey[index];
                      rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace: setFontStyle, fontSize: 12, color:'595959',fill:'FFFFFF' }});
                    }
                  }
                  tableArr.push(rowTempArr);
                });
                
              }
            }
          }
          
          if (!this.isEmpty(tableArr)){
            slide.addTable(tableArr, { x:8.45, y:2.1, w:4.56, margin:[10,5,10,5], valign:'middle', align:'center', border:{ type:'dash', pt:1, color:'cccccc' } });
          }
      }

      if(!this.isEmpty(resData.decision_making_insights)){
        var dmData = resData.decision_making_insights.join(' \n');
        if(dmiFlag){
          if(dmData.length > 30){
            var slide = pptx.addSlide('ICT_VENDOR_SLIDE');    
            this.headerSection(pptx, slide, setFontStyle, 'ICT VENDOR/ PARTNER LANDSCAPE', titleBackBgColor, titleBgColor = lobColor);
            // slide.addText([
            //   { text:'Decision Making (Centralized/ De-centralized/ Hybrid): ',options:{fontSize: 12, color:'595959', bold:true}},
            //   { text:dmData,options:{ fontSize: 12, bullet:true, color:'595959', lineSpacing:20 }}],
            // { shape:pptx.ShapeType.roundRect, x:0.5, y:1.7, w:12.5, margin:5, autoFit:true,fill:'E5EBAD', valign:'top', align:'left', fontFace: setFontStyle, shadow: { type: "outer", color: 'CCCCCC', blur: 1, offset: 2, angle: 90 } });
            slide.addText([
              { text:'Decision Making (Centralized/ De-centralized/ Hybrid): ',options:{fontSize: 12, color:'595959', bold:true}},
              { text:dmData,options:{ fontSize: 12, bullet:true, color:'595959', lineSpacing:25 }}],
            { x:0.5, y:1.7, w:12.5, h:5.6, margin:5, autoFit:true, valign:'top', align:'left', fontFace: setFontStyle });
          }else{
            slide.addText([
              { text:'Decision Making (Centralized/ De-centralized/ Hybrid): ',options:{fontSize: 12, color:'595959', bold:true}},
              { text:dmData,options:{ fontSize: 12, bullet:true, color:'595959', lineSpacing:20 }}],
            { shape:pptx.ShapeType.roundRect, x:8.45, y:6.4, w:4.56, h:0.79,  autoFit:true,margin:5, fill:'E5EBAD', valign:'top', align:'left', fontFace: setFontStyle, fontSize: 12, shadow: { type: "outer", color: 'CCCCCC', blur: 1, offset: 2, angle: 90 } });
          }
        }else{
          // slide.addText([
          //   { text:'Decision Making (Centralized/ De-centralized/ Hybrid): ',options:{fontSize: 12, color:'595959', bold:true}},
          //   { text:dmData,options:{ fontSize: 12, bullet:true, color:'595959', lineSpacing:20 }}],
          // { shape:pptx.ShapeType.roundRect, x:0.5, y:1.7, w:12.5, margin:5, autoFit:true, fill:'E5EBAD', valign:'top', align:'left', fontFace: setFontStyle, shadow: { type: "outer", color: 'CCCCCC', blur: 1, offset: 2, angle: 90 } });
          slide.addText([
            { text:'Decision Making (Centralized/ De-centralized/ Hybrid): ',options:{fontSize: 12, color:'595959', bold:true}},
            { text:dmData,options:{ fontSize: 12, bullet:true, color:'595959', lineSpacing:25 }}],
          { x:0.5, y:1.7, w:12.5, h:5.6, margin:5, autoFit:true, valign:'top', align:'left', fontFace: setFontStyle });
        }
      }

      // ICT LOB VENDOR SUB-slide
      if(!this.isEmpty(resData.lob_vendors)){
        this.ppt_lobVendors_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, resData.lob_vendors);
      }
    }
  }

  ppt_lobVendors_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, resData){
    pptx.defineSlideMaster({ 
      title: 'ICT_VENDOR_LANDSCAPE_SLIDE', bkgd:  'ffffff'  ,
      objects: [{ 'image': { path: require('../../../../assets/insight_ppt_img/tata_text_logo_blue.png'), x:0.1, y:0, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_logo_img_blue.png') , x:'92%', y:'0%' } }]    
    });
    var lobColor = '585E12'; var lobborderClr = 'B0BC25';
    //this.ppt_header_slide(pptx,'ICT VENDOR LANDSCAPE',setFontStyle);  
    var slide = pptx.addSlide('ICT_VENDOR_LANDSCAPE_SLIDE');    
    this.subHeaderSection(pptx, slide, setFontStyle, 'ICT VENDOR/ PARTNER LANDSCAPE','LOB WISE VENDOR DETAILS', titleBackBgColor, titleBgColor = lobColor);
    
    slide.addText('LOB', { x:0.28, y:2.1, w:1.3, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
    slide.addText('VENDOR NAME', { x:1.66, y:2.1, w:1.48, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
    slide.addText('EXISTING PARTNER', { x:3.21, y:2.1, w:0.97, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
    slide.addText('CUSTOMER RELATIONSHIP WITH VENDOR', { x:4.26, y:2.1, w:5.63, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
    slide.addText('CONTRACT DETAILS', { x:9.97, y:2.1, w:3.08, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
    
    var tableData = resData;
    if(!this.isEmpty(tableData)){
      var colKey = [];
      var colArr = [];
      for (const key in tableData) {
        if (tableData.hasOwnProperty(key)) {
          const elementRowCol = tableData[key];
          if(key == 'columns'){
            for (const keyCol in elementRowCol) {
              if (elementRowCol.hasOwnProperty(keyCol)) {
                colKey.push(keyCol);
                colArr.push(elementRowCol[keyCol]);
              }
            }
          } 
          if(key == 'data'){
            var pgC = 1;
            // var allLobVArr = [];
            
            // LOB VENDOR TABLE START NEW
            elementRowCol.forEach((eleRowArr,k) => {
              var tableArr = [];
              var ln = Object.keys(eleRowArr.rows).length;
              var firstLobValue:any = {}; 
              eleRowArr.rows.forEach((eleRow,j) => {
                var rowTempArr = [];
                if(ln == 1 && j == 0){
                  rowTempArr.push({text: eleRowArr.lob, options:{ valign:'middle', align:'center', fontFace: setFontStyle, fontSize: 14, color:'7F7F7F' }});
                  firstLobValue = { text: eleRowArr.lob, options:{ valign:'middle', align:'center', fontFace: setFontStyle, fontSize: 14, color:'7F7F7F' }};
                }else if(ln > 1 && j == 0){
                  rowTempArr.push({text: eleRowArr.lob, options:{ rowspan: ln, valign:'middle', align:'center', fontFace: setFontStyle, fontSize: 14, color:'7F7F7F' }});
                  firstLobValue = { text: eleRowArr.lob, options:{ rowspan: ln, valign:'middle', align:'center', fontFace: setFontStyle, fontSize: 14, color:'7F7F7F' }};
                }
                for (let index = 0; index < colKey.length; index++) {
                  const Ckey = colKey[index];
                  if(typeof eleRow[Ckey] == 'object'){
                    var rwtxt =  eleRow[Ckey].join('\n'); 
                    rowTempArr.push({text: rwtxt, options:{ valign:'middle', align:'left', fontFace: setFontStyle, fontSize: 12, color:'7F7F7F' ,bullet: { marginPt: 10 } }});
                  }else{
                    rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace: setFontStyle, fontSize: 12, color:'7F7F7F' }});
                  }
                }
                tableArr.push(rowTempArr);
                // allLobVArr.push(rowTempArr);
              });
              console.log('LOB VENDOR KKKKKKKKKKKKKKKKKKKKK',tableArr);
              if(pgC == 1){
                if(k !== 0){
                  slide = pptx.addSlide('ICT_VENDOR_LANDSCAPE_SLIDE');    
                  this.subHeaderSection(pptx, slide, setFontStyle, 'ICT VENDOR/ PARTNER LANDSCAPE','LOB WISE VENDOR DETAILS', titleBackBgColor, titleBgColor = lobColor);
                  slide.addText('LOB', { x:0.28, y:2.1, w:1.3, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                  slide.addText('VENDOR NAME', { x:1.66, y:2.1, w:1.48, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                  slide.addText('EXISTING PARTNER', { x:3.21, y:2.1, w:0.97, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                  slide.addText('CUSTOMER RELATIONSHIP WITH VENDOR', { x:4.26, y:2.1, w:5.63, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                  slide.addText('CONTRACT DETAILS', { x:9.97, y:2.1, w:3.08, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                }
                if(ln >= 10){
                  var splitTblTmp = this.chunkArr(tableArr, 10);
                  var splitTbl = Object.assign([],splitTblTmp);
                  console.log('LOB SPLIT TABLE=================>',splitTbl);
                  splitTbl.forEach((elementV, index) => {
                    // const elementNwTbl = elementV;
                    var elementNwTbl = Object.assign([], elementV);
                    let lenTbl = elementNwTbl.length;
                    console.log('LOB SPLIT TABLE elementNwTbl=================>',lenTbl,elementV);
                    if(index == 0){
                      splitTblTmp[index][0][0]['options']['rowspan'] = lenTbl;
                      slide.addTable(elementNwTbl, { x:0.28, y:2.8, w:12.75, valign:'middle', margin:5, colW:[1.35,1.5,1,5.75,3.15], align:'center', border:{ pt:2, color:lobborderClr } });
                    }else{
                      if(splitTbl[index].length == 1){
                        splitTblTmp[index][0].unshift({text: eleRowArr.lob, options:{ valign:'middle', align:'center', fontFace: setFontStyle, fontSize: 14, color:'7F7F7F' }});  
                      }else{
                        splitTblTmp[index][0].unshift({text: eleRowArr.lob, options:{ rowspan: splitTbl[index].length, valign:'middle', align:'center', fontFace: setFontStyle, fontSize: 14, color:'7F7F7F' }});  
                      }
                      // splitTblTmp[index][0][0]['options']['rowspan'] = splitTbl[index].length;
                                           
                      slide = pptx.addSlide('ICT_VENDOR_LANDSCAPE_SLIDE');    
                      this.subHeaderSection(pptx, slide, setFontStyle, 'ICT VENDOR/ PARTNER LANDSCAPE','LOB WISE VENDOR DETAILS', titleBackBgColor, titleBgColor = lobColor);
                      slide.addText('LOB', { x:0.28, y:2.1, w:1.3, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                      slide.addText('VENDOR NAME', { x:1.66, y:2.1, w:1.48, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                      slide.addText('EXISTING PARTNER', { x:3.21, y:2.1, w:0.97, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                      slide.addText('CUSTOMER RELATIONSHIP WITH VENDOR', { x:4.26, y:2.1, w:5.63, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                      slide.addText('CONTRACT DETAILS', { x:9.97, y:2.1, w:3.08, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });
  
                      console.log('LOOOOOOOOOOOOB SPLIT TABLE ELSE=================>',splitTblTmp[index]);
                      slide.addTable(splitTblTmp[index], { x:0.28, y:2.8, w:12.75, valign:'middle', margin:5, colW:[1.35,1.5,1,5.75,3.15], align:'center', border:{ pt:2, color:lobborderClr } });
                    }
                    
                  });
                  
                  pgC = 1;
                }else if(ln >= 5 && ln < 10){
                  slide.addTable(tableArr, { x:0.28, y:2.8, w:12.75, valign:'middle', margin:5, colW:[1.35,1.5,1,5.75,3.15], align:'center', border:{ pt:2, color:lobborderClr } });
                  pgC = 1;
                }else{
                  slide.addTable(tableArr, { x:0.28, y:2.8, w:12.75, valign:'middle', margin:5, colW:[1.35,1.5,1,5.75,3.15], align:'center', border:{ pt:2, color:lobborderClr } });
                  pgC++;
                }
              }else if(pgC == 2){
                if(ln >= 10){
                  var splitTblTmp = this.chunkArr(tableArr, 10);
                  var splitTbl = Object.assign([],splitTblTmp);
                  console.log('LOB SPLIT TABLE=================>',splitTbl);
                  splitTbl.forEach((elementV, index) => {
                    // const elementNwTbl = elementV;
                    var elementNwTbl = Object.assign([], elementV);
                    let lenTbl = elementNwTbl.length;
                    console.log('LOB SPLIT TABLE elementNwTbl=================>',lenTbl,elementV);
                    if(index == 0){
                      splitTblTmp[index][0][0]['options']['rowspan'] = lenTbl;
                      slide.addTable(elementNwTbl, { x:0.28, y:2.8, w:12.75, valign:'middle', margin:5, colW:[1.35,1.5,1,5.75,3.15], align:'center', border:{ pt:2, color:lobborderClr } });
                    }else{
                      if(splitTbl[index].length == 1){
                        splitTblTmp[index][0].unshift({text: eleRowArr.lob, options:{ valign:'middle', align:'center', fontFace: setFontStyle, fontSize: 14, color:'7F7F7F' }});  
                      }else{
                        splitTblTmp[index][0].unshift({text: eleRowArr.lob, options:{ rowspan: splitTbl[index].length, valign:'middle', align:'center', fontFace: setFontStyle, fontSize: 14, color:'7F7F7F' }});  
                      }
                      // splitTblTmp[index][0][0]['options']['rowspan'] = splitTbl[index].length;
                                           
                      slide = pptx.addSlide('ICT_VENDOR_LANDSCAPE_SLIDE');    
                      this.subHeaderSection(pptx, slide, setFontStyle, 'ICT VENDOR/ PARTNER LANDSCAPE','LOB WISE VENDOR DETAILS', titleBackBgColor, titleBgColor = lobColor);
                      slide.addText('LOB', { x:0.28, y:2.1, w:1.3, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                      slide.addText('VENDOR NAME', { x:1.66, y:2.1, w:1.48, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                      slide.addText('EXISTING PARTNER', { x:3.21, y:2.1, w:0.97, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                      slide.addText('CUSTOMER RELATIONSHIP WITH VENDOR', { x:4.26, y:2.1, w:5.63, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                      slide.addText('CONTRACT DETAILS', { x:9.97, y:2.1, w:3.08, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });
  
                      console.log('LOOOOOOOOOOOOB SPLIT TABLE ELSE=================>',splitTblTmp[index]);
                      slide.addTable(splitTblTmp[index], { x:0.28, y:2.8, w:12.75, valign:'middle', margin:5, colW:[1.35,1.5,1,5.75,3.15], align:'center', border:{ pt:2, color:lobborderClr } });
                    }
                  });
                }else if(ln >= 5 && ln < 10){
                  slide.addTable(tableArr, { x:0.28, y:5.07, w:12.75, valign:'middle', align:'center',margin:5, colW:[1.35,1.5,1,5.75,3.15], border:{ pt:2, color:lobborderClr } });
                }else{
                  slide.addTable(tableArr, { x:0.28, y:5.07, w:12.75, valign:'middle', align:'center',margin:5, colW:[1.35,1.5,1,5.75,3.15], border:{ pt:2, color:lobborderClr } });
                }
                pgC = 1;
              }
            });
            // LOB VENDOR TABLE END NEW
            // LOB VENDOR TABLE START OLD
            /*elementRowCol.forEach((eleRowArr,k) => {
              var tableArr = [];
              var ln = Object.keys(eleRowArr.rows).length;
              eleRowArr.rows.forEach((eleRow,j) => {
                var rowTempArr = [];
                if(ln == 1 && j == 0){
                  rowTempArr.push({text: eleRowArr.lob, options:{ valign:'middle', align:'center', fontFace: setFontStyle, fontSize: 16, color:'7F7F7F' }});
                }else if(ln > 1 && j == 0){
                  rowTempArr.push({text: eleRowArr.lob, options:{ rowspan: ln, valign:'middle', align:'center', fontFace: setFontStyle, fontSize: 16, color:'7F7F7F' }});
                }
                for (let index = 0; index < colKey.length; index++) {
                  const Ckey = colKey[index];
                  if(typeof eleRow[Ckey] == 'object'){
                    var rwtxt =  eleRow[Ckey].join('\n'); 
                    rowTempArr.push({text: rwtxt, options:{ valign:'middle', align:'left', fontFace: setFontStyle, fontSize: 12, color:'7F7F7F' ,bullet: { marginPt: 10 } }});
                  }else{
                    rowTempArr.push({text: eleRow[Ckey], options:{ valign:'middle', align:'center', fontFace: setFontStyle, fontSize: 12, color:'7F7F7F' }});
                  }
                }
                tableArr.push(rowTempArr);
                // allLobVArr.push(rowTempArr);
              });
              console.log('LOB VENDOR KKKKKKKKKKKKKKKKKKKKK',tableArr);
              if(pgC == 1){
                if(k !== 0){
                  slide = pptx.addSlide('ICT_VENDOR_LANDSCAPE_SLIDE');    
                  this.subHeaderSection(pptx, slide, setFontStyle, 'ICT VENDOR/ PARTNER LANDSCAPE','LOB WISE VENDOR DETAILS', titleBackBgColor, titleBgColor = lobColor);
                  slide.addText('LOB', { x:0.28, y:2.1, w:1.3, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                  slide.addText('VENDOR NAME', { x:1.66, y:2.1, w:1.48, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                  slide.addText('EXISTING PARTNER', { x:3.21, y:2.1, w:0.97, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                  slide.addText('CUSTOMER RELATIONSHIP WITH VENDOR', { x:4.26, y:2.1, w:5.63, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                  slide.addText('CONTRACT DETAILS', { x:9.97, y:2.1, w:3.08, h:0.55, valign:'middle', align:'center', fontSize:12, color:lobColor , fontFace: setFontStyle, bold:true, lineSize:2, line:{pt:'2',color: lobborderClr}, fill:'FFFFFF' });  
                }

                slide.addTable(tableArr, { x:0.28, y:2.8, w:12.75, valign:'middle', margin:5, colW:[1.35,1.5,1,5.75,3.15], align:'center', border:{ pt:2, color:lobborderClr } });
                pgC++;
              }else if(pgC == 2){
                slide.addTable(tableArr, { x:0.28, y:5.07, w:12.75, valign:'middle', align:'center',margin:5, colW:[1.35,1.5,1,5.75,3.15], border:{ pt:2, color:lobborderClr } });
                pgC = 1;
              }
            });*/
            // LOB VENDOR TABLE END OLD

            // console.log('LOB VENDOR KKKKKKKKKKKKKKKKKKKKK LAST :',allLobVArr);
            // if(allLobVArr){
            //   slide = pptx.addSlide('ICT_VENDOR_LANDSCAPE_SLIDE');    
            //   this.subHeaderSection(pptx, slide, setFontStyle, 'ICT VENDOR/ PARTNER LANDSCAPE','LOB WISE VENDOR DETAILS TEST', titleBackBgColor, titleBgColor = lobColor);
            //   slide.addTable(allLobVArr, { x:0.28, y:2.2, w:12.75, valign:'middle', margin:5, colW:[1.35,1.5,1,5.75,3.15], align:'center', border:{ pt:2, color:lobborderClr }, autoPage:true, newSlideStartY:1.0 });
            // }
          }
        }
      }
    }
  }

  ppt_industryTrends_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, resData){
    pptx.defineSlideMaster({ 
      title: 'INDUSTRY_TRENDS_SLIDE', 
      background: { color: "FFFFFF" },
      objects: [
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_text_logo_blue.png'), x:0.1, y:0, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_logo_img_blue.png') , x:'92%', y:'0%' } }]    
    });
    
    if(!this.isEmpty(resData.data)){
      var tableData = resData.data;
      this.ppt_header_slide(pptx,'INDUSTRY TRENDS',setFontStyle);  
      var slide = pptx.addSlide('INDUSTRY_TRENDS_SLIDE');    
      var indName = (resData.industry_name) ? resData.industry_name : '';
      this.headerSection(pptx, slide, setFontStyle, indName+' INDUSTRY TRENDS', titleBackBgColor, titleBgColor = '000000');
      // slide.addImage({ path: require('../../../../assets/insight_ppt_img/industrytrends_1_icon.png'), x: 1.89, y:1.63, w:0.44, h:0.43 }); 
      // slide.addImage({ path: require('../../../../assets/insight_ppt_img/industrytrends_2_icon.png'), x: 4.88, y:1.62, w:0.5, h:0.5 }); 
      // slide.addImage({ path: require('../../../../assets/insight_ppt_img/industrytrends_3_icon.png'), x: 7.99, y:1.69, w:0.43, h:0.43 }); 
      // slide.addImage({ path: require('../../../../assets/insight_ppt_img/industrytrends_4_icon.png'), x: 11.06, y:1.67, w:0.44, h:0.44 }); 
      // slide.addImage({ path: require('../../../../assets/insight_ppt_img/industrytrends_col_header_img1.png'), x: 0.4, y:2.15, w:12.5, h:0.73 }); 
      
      var tableArr = [];
      var tableArrTEST = []; var tableArrTemp = [];
      var tableColArr = [];
      var colKey = [];
      var colArr = [];
      for (const key in tableData) {
        if (tableData.hasOwnProperty(key)) {
          const elementRowCol = tableData[key];
          if(key == 'columns'){
            for (const keyCol in elementRowCol) {
              if (elementRowCol.hasOwnProperty(keyCol)) {
                colKey.push(keyCol);
                colArr.push(elementRowCol[keyCol]);
                var colTempArr = { text: elementRowCol[keyCol], options:{valign:'middle',align:'center',fontFace:setFontStyle, bold:true,fill:'FFFFFF', color:'000000', charSpacing:1.6, fontSize:14, margin:10 } };
                tableColArr.push(colTempArr);                  
              }
            }
            tableArr.push(tableColArr);
          } 
          if(key == 'rows'){
            var pageSize = 300000000;
            if(elementRowCol.length >= pageSize){
              var pageCount =  Math.ceil(elementRowCol.length / pageSize);
              for (let pg = 1; pg <= pageCount; pg++) {
                var page = pg;                  
                //tableArrTEST.push(tableColArr);
                elementRowCol.forEach((eleRow,j) => {
                  var rowTempArr = [];
                  if (j >= pageSize * (page - 1) && j < pageSize * page){
                    var rowTempArr = [];
                    for (let index = 0; index < colKey.length; index++) {
                      const Ckey = colKey[index];
                      if(typeof eleRow[Ckey] == 'object') {
                        var rwtxt =  eleRow[Ckey].join('\n'); 
                        rowTempArr.push({text: rwtxt, options:{ valign:'top', align:'left', fontFace: setFontStyle, fontSize: 11, color:'000000',fill:'FFFFFF', bullet: { marginPt: 10 } }});
                      } else {
                        rowTempArr.push({text: eleRow[Ckey], options:{ valign:'top', align:'center', fontFace: setFontStyle, fontSize: 11, color:'000000',fill:'FFFFFF' }});
                      }
                    }
                    if(rowTempArr){
                      tableArrTEST.push(rowTempArr);
                    }
                  }
                });  
                if(tableArrTEST){
                  tableArrTemp.push(tableArrTEST);   
                  tableArrTEST = [];           
                }
              }
            } else {
              elementRowCol.forEach((eleRow,j) => {
                var rowTempArr = [];
                for (let index = 0; index < colKey.length; index++) {
                  const Ckey = colKey[index];
                  if(typeof eleRow[Ckey] == 'object'){
                    var rwtxt =  eleRow[Ckey].join('\n'); 
                    rowTempArr.push({text: rwtxt, options:{ valign:'top', align:'left', fontFace: setFontStyle, fontSize: 11, color:'000000',fill:'FFFFFF', bullet: { marginPt: 10 } }});
                  }else{
                    rowTempArr.push({text: eleRow[Ckey], options:{ valign:'top', align:'center', fontFace: setFontStyle, fontSize: 11, color:'000000',fill:'FFFFFF' }});
                  }
                }
                tableArr.push(rowTempArr);
              });
            }
          }
        }
      }
      console.log('INDUSTRY trend tableArr======>',tableArr);
      console.log('INDUSTRY trend tableArrTemp===>',tableArrTemp);
      if(!this.isEmpty(tableArrTemp)){
        for (let k = 0; k < tableArrTemp.length; k++) {
          const eleTBL = tableArrTemp[k];
          if(k==0){
            // for (let index = 0; index < colArr.length; index++) {
            //   const colVal = colArr[index];
            //   if(index == 0){
            //     slide.addText( colVal, { shape:pptx.ShapeType.roundRect, x: 0.88, y:2.32, w:2.33, h:0.39, valign:'middle', align:'center', fontSize:12, fontFace: setFontStyle, color:'000000',bold:true, autoFit:true, fill:'FFFFFF', charSpacing: 1.5,rectRadius:10 });
            //   } else if(index == 1){
            //     slide.addText( colVal, { shape:pptx.ShapeType.roundRect, x: 3.9, y:2.32, w:2.33, h:0.39, valign:'middle', align:'center', fontSize:12, fontFace: setFontStyle, color:'000000',bold:true, autoFit:true, fill:'FFFFFF', charSpacing: 1.5,rectRadius:10 });
            //   } else if(index == 2){
            //     slide.addText( colVal, { shape:pptx.ShapeType.roundRect, x: 6.97, y:2.32, w:2.33, h:0.39, valign:'middle', align:'center', fontSize:12, fontFace: setFontStyle, color:'000000',bold:true, autoFit:true, fill:'FFFFFF', charSpacing: 1.5,rectRadius:10 });
            //   } else if(index == 3){
            //     slide.addText( colVal, { shape:pptx.ShapeType.roundRect, x: 9.95, y:2.32, w:2.33, h:0.39, valign:'middle', align:'center', fontSize:12, fontFace: setFontStyle, color:'000000',bold:true, autoFit:true, fill:'FFFFFF', charSpacing: 1,rectRadius:10  });
            //   }
            // }
            slide.addTable(eleTBL, { x:0.4, y:1.6, w:12.5, valign:'middle', align:'center', border:{ pt:1, color:'404040' }, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true });
          }else{
            var slide = pptx.addSlide('INDUSTRY_TRENDS_SLIDE');    
            // this.headerSection(pptx, slide, setFontStyle, 'INDUSTRY TRENDS', titleBackBgColor, titleBgColor = '000000');
            // slide.addImage({ path: require('../../../../assets/insight_ppt_img/industrytrends_1_icon.png'), x: 1.89, y:1.63, w:0.44, h:0.43 }); 
            // slide.addImage({ path: require('../../../../assets/insight_ppt_img/industrytrends_2_icon.png'), x: 4.88, y:1.62, w:0.5, h:0.5 }); 
            // slide.addImage({ path: require('../../../../assets/insight_ppt_img/industrytrends_3_icon.png'), x: 7.99, y:1.69, w:0.43, h:0.43 }); 
            // slide.addImage({ path: require('../../../../assets/insight_ppt_img/industrytrends_4_icon.png'), x: 11.06, y:1.67, w:0.44, h:0.44 }); 
            // slide.addImage({ path: require('../../../../assets/insight_ppt_img/industrytrends_col_header_img1.png'), x: 0.4, y:2.15, w:12.5, h:0.73 });
            // for (let index = 0; index < colArr.length; index++) {
            //   const colVal = colArr[index];
            //   if(index == 0){
            //     slide.addText( colVal, { shape:pptx.ShapeType.roundRect, x: 0.88, y:2.32, w:2.33, h:0.39, valign:'middle', align:'center', fontSize:12, fontFace: setFontStyle, color:'000000',bold:true, autoFit:true, fill:'FFFFFF', charSpacing: 1.5,rectRadius:10 });
            //   } else if(index == 1){
            //     slide.addText( colVal, { shape:pptx.ShapeType.roundRect, x: 3.9, y:2.32, w:2.33, h:0.39, valign:'middle', align:'center', fontSize:12, fontFace: setFontStyle, color:'000000',bold:true, autoFit:true, fill:'FFFFFF', charSpacing: 1.5,rectRadius:10 });
            //   } else if(index == 2){
            //     slide.addText( colVal, { shape:pptx.ShapeType.roundRect, x: 6.97, y:2.32, w:2.33, h:0.39, valign:'middle', align:'center', fontSize:12, fontFace: setFontStyle, color:'000000',bold:true, autoFit:true, fill:'FFFFFF', charSpacing: 1.5,rectRadius:10 });
            //   } else if(index == 3){
            //     slide.addText( colVal, { shape:pptx.ShapeType.roundRect, x: 9.95, y:2.32, w:2.33, h:0.39, valign:'middle', align:'center', fontSize:12, fontFace: setFontStyle, color:'000000',bold:true, autoFit:true, fill:'FFFFFF', charSpacing: 1.5,rectRadius:10  });
            //   }
            // } 
            slide.addTable(eleTBL, { x:0.4, y:1.6, w:12.5, valign:'middle', align:'center', border:{ pt:1, color:'404040' }, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true });
          }
        }
      } else if (!this.isEmpty(tableArr)){
        // for (let index = 0; index < colArr.length; index++) {
        //   const colVal = colArr[index];
        //   if(index == 0){
        //     slide.addText( colVal, { shape:pptx.ShapeType.roundRect, x: 0.88, y:2.32, w:2.33, h:0.39, valign:'middle', align:'center', fontSize:12, fontFace: setFontStyle, color:'000000',bold:true, autoFit:true, fill:'FFFFFF', charSpacing: 1.5,rectRadius:10 });
        //   } else if(index == 1){
        //     slide.addText( colVal, { shape:pptx.ShapeType.roundRect, x: 3.9, y:2.32, w:2.33, h:0.39, valign:'middle', align:'center', fontSize:12, fontFace: setFontStyle, color:'000000',bold:true, autoFit:true, fill:'FFFFFF', charSpacing: 1.5,rectRadius:10 });
        //   } else if(index == 2){
        //     slide.addText( colVal, { shape:pptx.ShapeType.roundRect, x: 6.97, y:2.32, w:2.33, h:0.39, valign:'middle', align:'center', fontSize:12, fontFace: setFontStyle, color:'000000',bold:true, autoFit:true, fill:'FFFFFF', charSpacing: 1.5,rectRadius:10 });
        //   } else if(index == 3){
        //     slide.addText( colVal, { shape:pptx.ShapeType.roundRect, x: 9.95, y:2.32, w:2.33, h:0.39, valign:'middle', align:'center', fontSize:12, fontFace: setFontStyle, color:'000000',bold:true, autoFit:true, fill:'FFFFFF', charSpacing: 1.5,rectRadius:10 });
        //   }
        // }
        slide.addTable(tableArr, { x:0.4, y:1.6, w:12.5, valign:'middle', align:'center', border:{ pt:1, color:'404040' }, autoPage:true, newSlideStartY:1.0, autoPageRepeatHeader:true });
      }
    }
  }

  ppt_relationshipData_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, resData){
    pptx.defineSlideMaster({ 
      title: 'RELATIONSHIP_DATA_SLIDE', bkgd:  'ffffff'  ,
      objects: [{ 'image': { path: require('../../../../assets/insight_ppt_img/tata_text_logo_blue.png'), x:0.1, y:0, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_logo_img_blue.png') , x:'92%', y:'0%' } }]    
    });
    if(!this.isEmpty(resData)){
      this.ppt_header_slide(pptx,'RELATIONSHIP WITH TATA COMM',setFontStyle);  
      var slide = pptx.addSlide('RELATIONSHIP_DATA_SLIDE');    
      this.headerSection(pptx, slide, setFontStyle, 'RELATIONSHIP WITH TATA COMM', titleBackBgColor, titleBgColor = '7C3B0B');
      if(resData.hasOwnProperty('fy_range')){
        slide.addText( resData.fy_range, { x: 5.43, y:1.48, w:2.5, h:0.2, valign:'middle', align:'center', fontSize:12, fontFace: setFontStyle, bold:true, autoFit:true, color:'000000' });
      }
      slide.addShape( pptx.ShapeType.rect , { x:0.51, y:1.73, w:8.8, h:2.4, fill: 'ffffff', shadow: { type: "outer", color: '595959', size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:'595959' });
      slide.addImage({ path: require('../../../../assets/insight_ppt_img/rel_prod_bg.png'), x: 0.59, y:1.88, w:8.53, h:0.49 }); 
      slide.addText( "PRODUCT", { shape:pptx.ShapeType.rect, x: 0.01, y:3.03, w:1.47, h:0.28, valign:'middle', align:'center', fontSize:10, fontFace: setFontStyle, fill:'595959',bold:true, autoFit:true, color:'FFFFFF', rotate:270 });
      if(!this.isEmpty(resData.pipeline_products)){
        var piplineProductArr = resData.pipeline_products;
        piplineProductArr.forEach(elePip => {
          if(elePip.stage == 'IDENTIFIED OPPORTUNITY'){
            slide.addText( "IDENTIFIED OPPORTUNITY", { x:1.2, y:1.95, w:1.2, h:0.35, valign:'middle', align:'center', fontSize:10, fontFace: setFontStyle, bold:true, color:'FFFFFF' });
            if(!this.isEmpty(elePip.products)){
              var pipTxt = elePip.products.join('\n');
              slide.addText( pipTxt, { x:1, y:2.45, w:1.5, h:1.62, valign:'top', align:'left', fontSize:9, fontFace: setFontStyle, color:'717171', bullet:{ marginPt:10 }, autoFit:true, bold:true });
            }
            slide.addShape( pptx.ShapeType.line , { x:2.58, y:2.48, w:0, h:1.47, line: '717171', lineSize:2, lineDash:'sysDash' });
          } else if(elePip.stage == 'QUALIFIED OPPORTUNITY'){
            slide.addText( "QUALIFIED OPPORTUNITY", { x:2.78, y:1.95, w:1.2, h:0.35, valign:'middle', align:'center', fontSize:10, fontFace: setFontStyle, bold:true, color:'FFFFFF' });
            if(!this.isEmpty(elePip.products)){
              var pipTxt = elePip.products.join('\n');
              slide.addText( pipTxt, { x:2.8, y:2.45, w:1.5, h:1.62, valign:'top', align:'left', fontSize:9, fontFace: setFontStyle, color:'717171', bullet:{ marginPt:10 }, autoFit:true, bold:true });
            }
            slide.addShape( pptx.ShapeType.line , { x:4.3, y:2.48, w:0, h:1.47, line: '717171', lineSize:2, lineDash:'sysDash' });
          } else if(elePip.stage == 'PROPOSAL SENT'){
            slide.addText( "PROPOSAL SENT", { x:4.4, y:1.95, w:0.98, h:0.35, valign:'middle', align:'center', fontSize:10, fontFace: setFontStyle, bold:true, color:'FFFFFF' });
            if(!this.isEmpty(elePip.products)){
              var pipTxt = elePip.products.join('\n');
              slide.addText( pipTxt, { x:4.4, y:2.45, w:1.4, h:1.62, valign:'top', align:'left', fontSize:9, fontFace: setFontStyle, color:'717171', bullet:{ marginPt:10 }, autoFit:true, bold:true });
            }
            slide.addShape( pptx.ShapeType.line , { x:5.8, y:2.48, w:0, h:1.47, line: '717171', lineSize:2, lineDash:'sysDash' });
          } else if(elePip.stage == 'SHORTLISTED'){
            slide.addText( "SHORTLISTED", { x:5.9, y:1.95, w:1.1, h:0.35, valign:'middle', align:'center', fontSize:10, fontFace: setFontStyle, bold:true, color:'FFFFFF' });
            if(!this.isEmpty(elePip.products)){
              var pipTxt = elePip.products.join('\n');
              slide.addText( pipTxt, { x:5.9, y:2.45, w:1.5, h:1.62, valign:'top', align:'left', fontSize:9, fontFace: setFontStyle, color:'717171', bullet:{ marginPt:10 }, autoFit:true, bold:true });
            }
            slide.addShape( pptx.ShapeType.line , { x:7.4, y:2.48, w:0, h:1.47, line: '717171', lineSize:2, lineDash:'sysDash' });
          } else if(elePip.stage == 'VERBAL AGREEMENT'){
            slide.addText( "VERBAL AGREEMENT", { x:7.55, y:1.95, w:1, h:0.35, valign:'middle', align:'center', fontSize:10, fontFace: setFontStyle, bold:true, color:'FFFFFF' });
            if(!this.isEmpty(elePip.products)){
              var pipTxt = elePip.products.join('\n');
              slide.addText( pipTxt, { x:7.5, y:2.45, w:1.6, h:1.62, valign:'top', align:'left', fontSize:9, fontFace: setFontStyle, color:'717171', bullet:{ marginPt:10 }, autoFit:true, bold:true });
            }
          }
        });
      }
      if(!this.isEmpty(resData.closed_products)){
        var closedProd = resData.closed_products;
        var chkCloseWonExistsFlag = false;
        closedProd.forEach(eleCloseProd => {
          if(eleCloseProd.stage == 'CLOSED WON'){
            if(!this.isEmpty(eleCloseProd.products)){
              slide.addImage({ path: require('../../../../assets/insight_ppt_img/rel_closedWon.png'), x: 9.45, y:2, h:0.64, w:0.09 }); 
              slide.addShape( pptx.ShapeType.roundRect , { x:9.5, y:1.7, w:3.2, h:2.45, fill: 'ffffff', lineSize:1, line:'595959', r:0.05 });
              slide.addText( "CLOSED WON", { x:9.47, y:2.1, w:1.27, h:0.48, valign:'middle', align:'center', fontSize:10, fontFace: setFontStyle, bold:true, fill:'848D1B', color:'FFFFFF' });
              var pipTxt = eleCloseProd.products.join('\n');
              slide.addText( pipTxt, { x:10.8, y:1.8, w:1.85, h:2.3, valign:'top', align:'left', fontSize:9, fontFace: setFontStyle, color:'717171', bullet:{ marginPt:10 }, autoFit:true, bold:true });
              chkCloseWonExistsFlag = true;
            }
          } else if(eleCloseProd.stage == 'CLOSED LOST AND DROPPED'){
            if(!this.isEmpty(eleCloseProd.products)){
              if(chkCloseWonExistsFlag){
                slide.addImage({ path: require('../../../../assets/insight_ppt_img/rel_closedWonWithDrop.png'), x: 9.45, y:4.61, h:0.64, w:0.09 }); 
                slide.addShape( pptx.ShapeType.roundRect , { x:9.5, y:4.3, w:3.2, h:3, fill: 'ffffff', lineSize:1, line:'595959', r:0.05 });
                slide.addText( "CLOSED LOST AND DROPPED", { x:9.47, y:4.7, w:1.27, h:0.48, valign:'middle', align:'center', fontSize:10, fontFace: setFontStyle, bold:true, fill:'BA5911', color:'FFFFFF' });
                var pipTxt = eleCloseProd.products.join('\n');
                slide.addText( pipTxt, { x:10.74, y:4.4, w:1.91, h:2.8, valign:'top', align:'left', fontSize:9, fontFace: setFontStyle, color:'717171', bullet:{ marginPt:10 }, autoFit:true, bold:true });
              }else{
                slide.addImage({ path: require('../../../../assets/insight_ppt_img/rel_closedWonWithDrop.png'), x: 9.45, y:2, h:0.64, w:0.09 }); 
                slide.addShape( pptx.ShapeType.roundRect , { x:9.5, y:1.7, w:3.2, h:2.45, fill: 'ffffff', lineSize:1, line:'595959', r:0.05 });
                slide.addText( "CLOSED LOST AND DROPPED", { x:9.47, y:2.1, w:1.27, h:0.48, valign:'middle', align:'center', fontSize:10, fontFace: setFontStyle, bold:true, fill:'BA5911', color:'FFFFFF' });
                var pipTxt = eleCloseProd.products.join('\n');
                slide.addText( pipTxt, { x:10.8, y:1.8, w:1.85, h:2.3, valign:'top', align:'left', fontSize:9, fontFace: setFontStyle, color:'717171', bullet:{ marginPt:10 }, autoFit:true, bold:true });
              }
            }
          }
        });
      }

      // Pie CHART 
      if(!this.isEmpty(resData.regional_penetration)){
        var pieData = resData.regional_penetration;
        pieData.forEach((elePi,i) => {
          var dataChartPieStat = []; 
          if(i == 0){
             slide.addShape( pptx.ShapeType.rect , { x:0.5, y:4.3, w:4.2, h:3, fill: 'ffffff', shadow: { type: "outer", color: '595959', size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:'595959' });
             slide.addText( "REGIONAL PENETRATION (COUNT)", { shape:pptx.ShapeType.rect, x: 0.9, y:4.2, w:3.4, h:0.29, valign:'middle', align:'center', fontSize:11, fontFace: setFontStyle, fill:'FFFFFF',bold:true, autoFit:true, color:'000000' });
             dataChartPieStat.push(elePi);
             //console.log('before &&&&&&&&&&&&&&&&&&&',elePi);
             var dtpc = dataChartPieStat.map(function(el){
              var newlblArr = [];
              var valuesArray = el.values.map(Number);
              var total = valuesArray.reduce(function(a,b){  return a+b },0);
              for(let i = 0; i< el.labels.length; i++){
                var perc = Math.round(((el.values[i] / total) * 100));
                var percV = (perc == 0) ? '' : ' ('+ perc + '%) ' ; 
              	var e  = el.labels[i] + percV;
              	newlblArr.push(e);
              }
              el.labels = newlblArr;
              return el;
             });
             //console.log('after &&&&&&&&&&&&&&&&&&&',dtpc);
             // var dataChartPieStat = [
             //   {
             //     name  : 'REGIONAL PENETRATION',
             //     labels: ['APAC', 'Americas', 'Europe', 'India', 'MECAA'],
             //     values: [25, 4, 5, 6, 7]
             //   }
             // ];
             var optsChartPie1 = { x:0.6, y:4.56, w:3.95, h:2.5,
               chartColors: ['3D86C6','B0BC25','EA7926','AF328A','1D4364'],
               dataLabelColor   : 'FFFFFF',
               dataLabelFontSize: 10,
               legendPos : 'b',
               showLabel  : false, showValue  : false, showPercent: false, showLegend : true, showTitle  : false, 
               holeSize: 75,
               title        : 'REGIONAL PENETRATION',
               titleColor   : '717171',
               titleFontFace: setFontStyle,
               titleFontSize: 10
             };
             slide.addText( '.', {x:0.6, y:4.56, w:3.95, h:2.5, fill:'FFFFFF', color:'F1F1F1'} );
             slide.addChart(pptx.charts.DOUGHNUT, dataChartPieStat, optsChartPie1 );
             slide.addImage({ path: require('../../../../assets/insight_ppt_img/rel_pie_img.png'), x: 2.2, y:5.14, w:0.81, h:0.81 }); 
           } else if(i == 1) {            
              slide.addShape( pptx.ShapeType.rect , { x:5.1, y:4.3, w:4.2, h:3, fill: 'ffffff', shadow: { type: "outer", color: '595959', size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:'595959' });
              slide.addText( "REGIONAL PENETRATION (ACV)", { shape:pptx.ShapeType.rect, x: 5.6, y:4.2, w:3.2, h:0.29, valign:'middle', align:'center', fontSize:11, fontFace: setFontStyle, fill:'FFFFFF',bold:true, autoFit:true, color:'000000' });
              dataChartPieStat.push(elePi);
              //console.log('before &&&&&&&&&&&&&&&&&&&',elePi);
                var dtpc = dataChartPieStat.map(function(el){
                var newlblArr = [];
                var valuesArray = el.values.map(Number);
                var total = valuesArray.reduce(function(a,b){  return a+b },0);
                for(let i = 0; i< el.labels.length; i++){
                  var perc = Math.round(((el.values[i] / total) * 100));
                  var percV = (perc == 0) ? '' : ' ('+ perc + '%) ' ; 
                  var e  = el.labels[i] + percV;
                  newlblArr.push(e);
                }
                el.labels = newlblArr;
                return el;
              });              
              //console.log('before &&&&&&&&&&&&&&&&&&&',dataChartPieStat);
              var optsChartPie1 = { x:5.2, y:4.56, w:3.95, h:2.5,
                chartColors: ['3D86C6','B0BC25','EA7926','AF328A','1D4364'],
                dataLabelColor   : 'FFFFFF',
                dataLabelFontSize: 10,
                legendPos : 'b',
                showLabel  : false, showValue  : false, showPercent: false, showLegend : true, showTitle  : false,
                holeSize: 75,
                title        : 'REGIONAL PENETRATION',
                titleColor   : '717171',
                titleFontFace: setFontStyle,
                titleFontSize: 10
              };
              slide.addText( '.', {x:5.2, y:4.56, w:3.95, h:2.5, fill:'FFFFFF', color:'F1F1F1'} );
              slide.addChart(pptx.charts.DOUGHNUT, dataChartPieStat, optsChartPie1 );
              slide.addImage({ path: require('../../../../assets/insight_ppt_img/rel_pie_img.png'), x: 6.8, y:5.14, w:0.81, h:0.81 });             
           }
        });
      }

      // product affinity matrix
      if(this.productAffinityMatrixGraphImg){
        var slide = pptx.addSlide('RELATIONSHIP_DATA_SLIDE');    
        this.headerSection(pptx, slide, setFontStyle, 'RELATIONSHIP WITH TATA COMM', titleBackBgColor, titleBgColor = '7C3B0B');
        console.log('Product affinity matrix added to slide');
        slide.addShape( pptx.ShapeType.rect , { x:0.53, y:1.95, w:12.3, h:4, fill: 'ffffff', shadow: { type: "outer", color: '595959', size:10, blur: 1, offset: 5, angle: 50 }, lineSize:1, line:'595959' });
        slide.addText( "PRODUCT AFFINITY MATRIX", { shape:pptx.ShapeType.rect, x: 5.2, y:1.8, w:3, h:0.29, valign:'middle', align:'center', fontSize:11, fontFace: setFontStyle, fill:'FFFFFF',bold:true, autoFit:true, color:'000000' });
        slide.addImage({ data: this.productAffinityMatrixGraphImg, x: 0.6, y:2.1, w:12.2, h:3.7 }); 
      }
    }
  }

  ppt_itChallenges_slide(pptx,setFontStyle, titleBackBgColor, titleBgColor, resData){
    pptx.defineSlideMaster({ 
      title: 'IT_CHALLENGES_SLIDE', bkgd:  'ffffff'  ,
      objects: [{ 'image': { path: require('../../../../assets/insight_ppt_img/tata_text_logo_blue.png'), x:0.1, y:0, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { 'image': { path: require('../../../../assets/insight_ppt_img/tata_logo_img_blue.png') , x:'92%', y:'0%' } }]    
    });
    if(!this.isEmpty(resData)){      
      this.ppt_header_slide(pptx,'IT CHALLENGES',setFontStyle);  
      var slide = pptx.addSlide('IT_CHALLENGES_SLIDE');    
      this.headerSection(pptx, slide, setFontStyle, 'IT CHALLENGES', titleBackBgColor, titleBgColor = '832567');
      slide.addImage({ path: require('../../../../assets/insight_ppt_img/it_arrow_bg_img.png'), x: 0.2, y:2.5, w:12.39, h:0.76 }); 
      var mainTxtClr = '832567';
      var itShapeImgIcon = {
        M_6_1: { path: require('../../../../assets/insight_ppt_img/it_legacySystem_icon.png'), w: 0.67, h:0.67 } ,
        M_6_2: { path: require('../../../../assets/insight_ppt_img/it_bandwidthIssues_icon.png'), w: 0.69, h:0.69 } ,
        M_6_3: { path: require('../../../../assets/insight_ppt_img/it_slasTat_icon.png'), w: 0.72, h:0.72 } ,
        M_6_4: { path: require('../../../../assets/insight_ppt_img/it_systemWorksInSilos_icon.png'), w: 0.62, h:0.62 } ,
        M_6_5: { path: require('../../../../assets/insight_ppt_img/it_poorServiceDelivery_icon.png'), w: 0.85, h:0.85 } ,
        M_6_6: { path: require('../../../../assets/insight_ppt_img/it_multiVendor_icon.png'), w: 0.71, h:0.71 } ,
        M_6_7: { path: require('../../../../assets/insight_ppt_img/it_newTechAdoption_icon.png'), w: 0.67, h:0.67 } ,
        M_6_8: { path: require('../../../../assets/insight_ppt_img/it_budgetConstraint_icon.png'), w: 0.71, h:0.71 } ,
        M_6_9: { path: require('../../../../assets/insight_ppt_img/it_regulatoryIssues_icon.png'), w: 0.62, h:0.61 } ,
        M_6_10: { path: require('../../../../assets/insight_ppt_img/it_vendorCapabilityIssues_icon.png'), w: 0.65, h:0.47 } ,
        M_6_11: { path: require('../../../../assets/insight_ppt_img/it_dataMgmt_icon.png'), w: 0.81, h:0.81 } ,
        M_6_12: { path: require('../../../../assets/insight_ppt_img/it_others_icon.png'), w: 0.65, h:0.65 } ,
        M_6_13: { path: require('../../../../assets/insight_ppt_img/it_security_icon.png'), w: 0.61, h:0.62 } ,
      }
      // NEW LOGIC START
      resData.forEach((eleItc,i) => {
          if(i != 0){
            slide = pptx.addSlide('IT_CHALLENGES_SLIDE');    
            this.headerSection(pptx, slide, setFontStyle, 'IT CHALLENGES', titleBackBgColor, titleBgColor = '832567');
            slide.addImage({ path: require('../../../../assets/insight_ppt_img/it_arrow_bg_img.png'), x: 0.2, y:2.5, w:12.39, h:0.76 }); 
          }
          slide.addImage({ path: require('../../../../assets/insight_ppt_img/it_bgShape_img.png'), x: 2.7, y:1.9, w:1.66, h:1.87 }); 
          itShapeImgIcon[eleItc.sub_mod_id].x = 3.2;
          itShapeImgIcon[eleItc.sub_mod_id].y = 2.5;
          slide.addImage(itShapeImgIcon[eleItc.sub_mod_id]); 
          slide.addText( eleItc.category, { shape:pptx.ShapeType.rect, x: 0.6, y:3.9, w:6, h:0.4, valign:'middle', align:'center', fontSize:16, fontFace: setFontStyle, bold:true, autoFit:true, color:mainTxtClr });
          
          // var subDataCatPoints = [];
          if(!this.isEmpty(eleItc.insight_data)){
            var subCatOpt = {};
            if(resData.length == 1){
              subCatOpt = { shape:pptx.ShapeType.rect, x:0, y:4.3, w:13.1, h:3.2, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:20};
            }else{
              //subCatOpt = { shape:pptx.ShapeType.rect, x:0, y:4.3, w:6.6, h:3.2, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:20}
              subCatOpt = { shape:pptx.ShapeType.rect, x:0, y:4.3, w:13.1, h:3.2, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:20}
            }

            var ovrflwInsightData = this.overFlowTextLogic(eleItc.insight_data, 130, 10);
            console.log('IT ********************* > ', ovrflwInsightData);
            if(ovrflwInsightData){
              for (let indx = 0; indx < ovrflwInsightData.length; indx++) {
                const elemP = ovrflwInsightData[indx];
                if(indx == 0){
                  slide.addText(elemP, subCatOpt);   
                }else{
                  slide = pptx.addSlide('IT_CHALLENGES_SLIDE');    
                  this.headerSection(pptx, slide, setFontStyle, 'IT CHALLENGES', titleBackBgColor, titleBgColor = '832567');
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/it_arrow_bg_img.png'), x: 0.2, y:2.5, w:12.39, h:0.76 }); 
                  slide.addImage({ path: require('../../../../assets/insight_ppt_img/it_bgShape_img.png'), x: 2.7, y:1.9, w:1.66, h:1.87 }); 
                  itShapeImgIcon[eleItc.sub_mod_id].x = 3.2;
                  itShapeImgIcon[eleItc.sub_mod_id].y = 2.5;
                  slide.addImage(itShapeImgIcon[eleItc.sub_mod_id]); 
                  slide.addText( eleItc.category, { shape:pptx.ShapeType.rect, x: 0.6, y:3.9, w:6, h:0.4, valign:'middle', align:'center', fontSize:16, fontFace: setFontStyle, bold:true, autoFit:true, color:mainTxtClr });
                  slide.addText(elemP, subCatOpt); 
                }
              }
            }
            // eleItc.insight_data.forEach((mainsubDataEle,k) => {
            //   subDataCatPoints.push({text: mainsubDataEle.insight, options: { fontSize:14, bullet:{ code:"25BA" }, breakLine:true}});
            // });
            // slide.addText(subDataCatPoints, subCatOpt);
          }
      });
      // NEW LOGIC END
      // OLD LOGIC
      // resData.forEach((eleItc,i) => {
      //   if(i%2 == 0){ // even
      //     if(i != 0){
      //       slide = pptx.addSlide('IT_CHALLENGES_SLIDE');    
      //       this.headerSection(pptx, slide, setFontStyle, 'IT CHALLENGES', titleBackBgColor, titleBgColor = '832567');
      //       slide.addImage({ path: require('../../../../assets/insight_ppt_img/it_arrow_bg_img.png'), x: 0.2, y:2.5, w:12.39, h:0.76 }); 
      //     }
      //     slide.addImage({ path: require('../../../../assets/insight_ppt_img/it_bgShape_img.png'), x: 2.7, y:1.9, w:1.66, h:1.87 }); 
      //     itShapeImgIcon[eleItc.sub_mod_id].x = 3.2;
      //     itShapeImgIcon[eleItc.sub_mod_id].y = 2.5;
      //     slide.addImage(itShapeImgIcon[eleItc.sub_mod_id]); 
      //     slide.addText( eleItc.category, { shape:pptx.ShapeType.rect, x: 0.6, y:3.9, w:6, h:0.4, valign:'middle', align:'center', fontSize:16, fontFace: setFontStyle, bold:true, autoFit:true, color:mainTxtClr });
          
      //     var subDataCatPoints = [];
      //     if(!this.isEmpty(eleItc.insight_data)){
      //       var subCatOpt = {};
      //       if(resData.length == 1){
      //         subCatOpt = { shape:pptx.ShapeType.rect, x:0, y:4.3, w:13.1, h:3.2, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:20};
      //       }else{
      //         subCatOpt = { shape:pptx.ShapeType.rect, x:0, y:4.3, w:6.6, h:3.2, fontFace: setFontStyle, color: '595959', valign:'top', align:'left',lineSpacing:20}
      //       }
      //       eleItc.insight_data.forEach((mainsubDataEle,k) => {
      //         subDataCatPoints.push({text: mainsubDataEle.insight, options: { fontSize:14, bullet:{ code:"25BA" }, breakLine:true}});
      //       });
      //       slide.addText(subDataCatPoints, subCatOpt);
      //     }
      //   } else { //odd
      //     slide.addImage({ path: require('../../../../assets/insight_ppt_img/it_bgShape_img.png'), x: 8.5, y:1.9, w:1.66, h:1.87 }); 
      //     itShapeImgIcon[eleItc.sub_mod_id].x = 8.95;
      //     itShapeImgIcon[eleItc.sub_mod_id].y = 2.5;
      //     slide.addImage(itShapeImgIcon[eleItc.sub_mod_id]); 
      //     slide.addText( eleItc.category, { shape:pptx.ShapeType.rect, x: 6.5, y:3.9, w:6, h:0.4, valign:'middle', align:'center', fontSize:16, fontFace: setFontStyle, bold:true, autoFit:true, color:mainTxtClr });
      //     var subDataCatPoints = [];
      //     if(!this.isEmpty(eleItc.insight_data)){
      //       eleItc.insight_data.forEach((mainsubDataEle,k) => {
      //         subDataCatPoints.push({text: mainsubDataEle.insight, options: { fontSize:14, bullet:{ code:"25BA" }, breakLine:true }});
      //       });
      //       slide.addText(subDataCatPoints, { shape:pptx.ShapeType.rect, x:6.5, y:4.3, w:6.6, h:3.2, fontFace: setFontStyle, color: '595959', valign:'top', align:'center',lineSpacing:20});
      //     }
      //   }
      // });
    }
  }

  ppt_thanksYou_slide(pptx,slideHeaderTitleClr,setFontStyle){
    pptx.defineSlideMaster({
      title: 'THANK_YOU_SLIDE',
      bkgd:  'ffffff'  ,
      objects: [
        { image: { path: require('../../../../assets/insight_ppt_img/tata_text_logo_blue.png'), x:0.1, y:0, w: 9, h:1.1, sizing: { type:'contain', w:3, h:1.1 } } },
        { image: { path: require('../../../../assets/insight_ppt_img/tata_logo_img_blue.png') , x:'92%', y:'0%' } },
        { text: { text :'THANK YOU', options: { x:1.8, y:0.9,w:10, h:2.5, valign:'bottom', align:'center', fontSize:60, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true }}},
        { text: { text: 'tatacommunications.com', options: { x:1.8, y:4.0,w:10, h:0.51, valign:'middle', align:'center', fontSize:32, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true }}},
        { image: { path: require('../../../../assets/insight_ppt_img/thank_u_weblink.png'), x:3.1, y:5.2, w:7.31, h:1.04 } },
      ]    
    });
    var slide = pptx.addSlide('THANK_YOU_SLIDE');    
    //slide.addText('THANK YOU', { x:1.8, y:1.2,w:10, h:2.5, valign:'bottom', align:'center', fontSize:60, fontFace: setFontStyle, color:slideHeaderTitleClr, bold:true });
    // slide.addImage({ path: require('../../../../assets/insight_ppt_img/thank_u_weblink.png'), x:3.1, y:5.3, w:7.31, h:1.04 });
  }
  
  headerSection(pptx, slide,setFontStyle, headingName, titleBackBgColor, titleBgColor){
    slide.addShape( pptx.ShapeType.line, { x:0.58, y:1.24, w:12.26, h:0, lineSize:2, line: titleBackBgColor,lineHead:'oval', lineTail:'oval' });
    slide.addShape( pptx.ShapeType.roundRect, { x:3.68, y:1.15, w:5.97, h:0.19, fill: titleBackBgColor, rectRadius:10 });
    slide.addText(headingName, { shape:pptx.ShapeType.roundRect, x:3.79, y:1.04, w:5.75, h:0.40, valign:'middle', align:'center', fontSize:20, fill: titleBgColor, color:'ffffff', fontFace: setFontStyle, bold:true, rectRadius:10, lineSize:4, line:'ffffff' });    
  }

  subHeaderSection(pptx, slide,setFontStyle, mainHeadingName, headingName, titleBackBgColor, titleBgColor){
    slide.addText(mainHeadingName, { x:0.44, y:0.95, w:12.25, h:0.5, valign:'middle', align:'left', fontSize:28, color:'1B60AB', fontFace: setFontStyle, bold:true });  
    slide.addShape( pptx.ShapeType.line, { x:2.9, y:1.75, w:7.61, h:0, lineSize:2, line: titleBackBgColor,lineHead:'oval', lineTail:'oval' });
    slide.addShape( pptx.ShapeType.roundRect, { x:3.68, y:1.65, w:5.97, h:0.19, fill: titleBackBgColor, rectRadius:10 });
    slide.addText(headingName, { shape:pptx.ShapeType.roundRect, x:3.79, y:1.55, w:5.75, h:0.40, valign:'middle', align:'center', fontSize:14, fill: titleBgColor, color:'ffffff', fontFace: setFontStyle, bold:true, rectRadius:10, lineSize:4, line:'ffffff' });    
  }

  splitIntoLines(input, len) {
    var i;
    var output = [];
    var lineSoFar = "";
    var temp;
    var words = input.split(' ');
    for (i = 0; i < words.length;) {
        // check if adding this word would exceed the len
        temp = this.addWordOntoLine(lineSoFar, words[i]);
        if (temp.length > len) {
            if (lineSoFar.length == 0) {
                lineSoFar = temp;     // force to put at least one word in each line
                i++;                  // skip past this word now
            }
            output.push(lineSoFar);   // put line into output
            lineSoFar = "";           // init back to empty
        } else {
            lineSoFar = temp;         // take the new word
            i++;                      // skip past this word now
        }
    }
    if (lineSoFar.length > 0) {
        output.push(lineSoFar);
    }
    return(output);
  }
    
  addWordOntoLine(line, word) {
      if (line.length != 0) {
          line += " ";
      }
      return(line += word);
  }

  chunkArr(inputArray,perChunk){
    var result = inputArray.reduce((resultArray, item, index) => { 
      const chunkIndex = Math.floor(index/perChunk)
    
      if(!resultArray[chunkIndex]) {
        resultArray[chunkIndex] = [] // start a new chunk
      }
    
      resultArray[chunkIndex].push(item)
    
      return resultArray
    }, []);
    return result;
  }
  overFlowTextLogic(overflowData, charLendPerSlide, LinesPerSlide){
    var subDataCatPointsMain = [];
    if(!this.isEmpty(overflowData)){
      // var heading = "";
      // var finalInsightArr = [];
      // var subDataCatPointsFinal = []; var subDataCatPoints = [];
      // var countH = 1;
      // overflowData.forEach((mainsubDataEle,k) => {
      //   var firstChar = mainsubDataEle.insight.charAt(0);
      //   if ((mainsubDataEle.insight) && (firstChar == '•')) {
      //     if(heading){
      //       finalInsightArr.push(heading);
      //       heading = "";
      //       countH = 1;
      //     }
      //     heading = mainsubDataEle.insight;
      //   } else if((mainsubDataEle.insight) && (firstChar == 'o')) {
      //     heading = heading + ' ' + countH +') '+ mainsubDataEle.insight;
      //     countH++;
      //   } else if(heading){
      //     finalInsightArr.push(heading);
      //     heading = "";
      //     countH = 1;
      //     finalInsightArr.push(mainsubDataEle.insight);  
      //   } else {
      //     finalInsightArr.push(mainsubDataEle.insight);
      //   }
      // });
      //console.log('finalInsightArr===========================>', finalInsightArr);

      var subDataCatPoints = []; 
      overflowData.forEach((mainsubDataEle,k) => {
        var resArr = this.splitIntoLines(mainsubDataEle.insight, charLendPerSlide);
        if(resArr){
          for (let index = 0; index < resArr.length; index++) {
            const newLTxt = resArr[index];
            if(index == 0 && (resArr.length == 1)){
              subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:"25BA" }, breakLine: true}});  
            }else if(index == 0){
              subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:"25BA" }}});  
            }else{
              if ( (index + 1) == resArr.length ) {
                subDataCatPoints.push({text: newLTxt, options: { fontSize:14, bullet:{ code:" "}, breakLine: true }});
              }else{
                subDataCatPoints.push({text: newLTxt + " ", options: { fontSize:14, bullet:{ code:" "} }});
              }  
            }
          }
          if(k == (overflowData.length - 1)){
            console.log('subDataCatPoints =============$$$==============>'+LinesPerSlide, subDataCatPoints);
            if(subDataCatPoints){
              subDataCatPointsMain = this.chunkArr(subDataCatPoints,LinesPerSlide);
              subDataCatPoints = [];
            }
          }
        }
      });
      console.log('subDataCatPointsMain =============$$$==============>', subDataCatPointsMain);
    }
    return subDataCatPointsMain;
  }
  // PPT Report Code END
}
