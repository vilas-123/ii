import { Component, OnInit,Input,ElementRef ,ViewChild} from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { Subscription } from 'rxjs';
import { V3PropensityService } from '../../services/v3-propensity.service';
import { LocalStorageService } from '../../services/local-storage.service';
import { Chart } from 'chart.js';

@Component({
  selector: 'app-customer-intent',
  templateUrl: './customer-intent.component.html',
  styleUrls: ['./customer-intent.component.css']
})


export class CustomerIntentComponent implements OnInit {

  
subSectionsName:any;
marketingData: any ;
sectionName:any = "Customer Intent"
subSectionList = [];
barChartData: any = [];
//subSectionList = ["Intent Report","Marketing Campaign"];
intentChart:any = {};
subSectionData: any;  
opSubscription: Subscription;
@ViewChild('barCanvas') barCanvas: ElementRef;
public chart: any;
customerIntentView: any;
filterData:any;
datatosend:any;
categoricalData = [];
product = [];
selectedTab:any = '';
tempsubSelectionName:string;
subSectionName:any = '';
widgetName: any; //Prerana 30-10-2020
interval: any; //Prerana 30-10-2020
localData: any; //Prerana 30-10-2020
marketingCampaignData:any;
accountId:any;
showLoader: boolean = false;
tabLoader: boolean = false;
dataNotfound: boolean = false;
callType: any = "section_fresh_job";
mobileView: boolean = false;
currentUrlStr:string = '';
widgetData = [];
uniqueDates: string[] = [];
constructor( private common: CommonServiceService, private route: ActivatedRoute,  private router: Router,
  private v3propensityService : V3PropensityService , private localStorageService:LocalStorageService) { }
  
  selectedSubTab(subtab){
    this.selectedTab = subtab.tab.textLabel;    
    this.subSectionName = this.selectedTab;
    this.callType = "sub_section_fresh_job";  
    this.widgetName = ""; //prerana 2-11-2020
    this.sendTrackData() //prerana 30-10-2020
  }
  onAnimationDone(){
    if(this.subSectionName !== ''){
      switch(this.subSectionName){
        case 'Intent Report':
          if (this.common.isEmpty(this.customerIntentView)){
            this.tabLoader = true;
            this.getCustomerIntentData();
          }
        break;
        case 'Marketing Engagement':
          if (this.common.isEmpty(this.marketingCampaignData)){
            this.tabLoader = true;
            this.getCustomerIntentData();
          }
        break;
      }
    }
  }

  //Prerana 30-10-2020
  sendTrackData(){
    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.widgetName);
  }

  ngOnInit() { 
    
    var currentUrl = this.router.url.split('/');
    this.currentUrlStr = (currentUrl[2])  ? currentUrl[2] : '';
    this.localData = this.common.getLocalData(0); // get localstorage data Prerana 30-10-2020
    
    //To send track info Prerana 30-10-2020
    this.interval = setInterval(()=>{
      if(this.subSectionName){
        this.sendTrackData();
        clearInterval(this.interval);
      }
    }, 500);

    if ( window.innerWidth <= 768 ) {
      this.mobileView = true;
    } else {
      this.mobileView = false;
    }

    //Get account id from url
    if (!this.common.accountId){
      let accountId = this.route.snapshot.params['accountId'];
      this.common.accountId = accountId;
      this.v3propensityService.updateAccId.next(accountId);
    }
    this.showLoader = true;

    if(this.localStorageService.get('tab_customer_intent') && this.localStorageService.get('account_id') == this.common.accountId){
      var msg = this.localStorageService.get('tab_customer_intent');
      if(!this.common.isEmpty(msg)) {   
        if(this.currentUrlStr != 'customer-intent'){
          this.showLoader = false;
          this.dataNotfound = true;
          if(this.tabLoader){
            this.tabLoader = false;
          }
          this.opSubscription.unsubscribe();
        }else if(!this.common.isEmpty(msg.section_name) && msg.section_name == this.sectionName){
          this.showLoader = false;
          if(this.localStorageService.get('tab_customer_intent') == null){
            this.localStorageService.set('tab_customer_intent',msg);
          }
          if(!this.common.isEmpty(msg.section_data.sub_section_data)){
            this.subSectionList = msg.section_data.sub_sections_present;
          }
          if(!this.common.isEmpty(msg.section_data.sub_section_name)){
            this.subSectionName = msg.section_data.sub_section_name;
            switch(this.subSectionName){
              case 'Intent Report':
                this.customerIntentView = msg;
                this.intentChart = msg.section_data.sub_section_data.widgets_data[0].widget_data; 
                //prerana 30-10-2020
                if(!this.common.isEmpty(msg.section_data.sub_section_data.widgets_name)){
                  this.widgetName = msg.section_data.sub_section_data.widgets_name[0];
                }
                //Prerana 30-10-2020
                this.intentChart['section'] = this.sectionName;
                this.intentChart['subsection'] = this.subSectionName;
                this.intentChart['widget'] = this.widgetName;
                break;
              case 'Blended Intent':
                this.product =  msg.section_data.sub_section_data.widgets_data[0].widget_data[0].product;                
                this.categoricalData =  msg.section_data.sub_section_data.widgets_data[0].widget_data[0].temperature; 

                this.widgetData = msg.section_data.sub_section_data.widgets_data[0].widget_data;
                this.getUniqueDates();               
                this.createChart();
                  break;
              case 'Marketing Engagement':
                this.marketingCampaignData = msg;
                //prerana 30-10-2020
                if(!this.common.isEmpty(msg.section_data.sub_section_data.widgets_name)){
                  this.widgetName = msg.section_data.sub_section_data.widgets_name[0];
                }
                break;
              default:
                //console.log("No such subTab exists!",this.subSectionName);
                this.dataNotfound = true;
                break;
            }
          }
          if(this.tabLoader){
            this.tabLoader = false;
          }
          if(msg.hasOwnProperty('account_name') && msg.hasOwnProperty('account_logo')){
            var v3companyLogo = msg.account_logo+'#@@@#'+msg.account_name;
            this.v3propensityService.v3SendData(v3companyLogo);
          }
        } else {
          this.subSectionName = '';
          this.callType = "section_fresh_job";
          this.getCustomerIntentData();
        }       
      }else{
        this.showLoader = false;
        this.dataNotfound = true;
        if(this.tabLoader){
          this.tabLoader = false;
        }
      }
    }else{
      this.getCustomerIntentData();
    }

    //Response of customer intent
    this.opSubscription = this.v3propensityService.responseForCustomerIntent().subscribe(
      (msg: any)  => {
        if(!this.common.isEmpty(msg)) { 
          if(this.currentUrlStr != 'customer-intent'){
            this.showLoader = false;
            this.dataNotfound = true;
            if(this.tabLoader){
              this.tabLoader = false;
            }
            this.opSubscription.unsubscribe();
          }else if(!this.common.isEmpty(msg.section_name) && msg.section_name == this.sectionName){
            this.showLoader = false;
            if(this.localStorageService.get('tab_customer_intent') == null){
              this.localStorageService.set('tab_customer_intent',msg);
            }
            if(!this.common.isEmpty(msg.section_data.sub_section_data)){
              this.subSectionList = msg.section_data.sub_sections_present;
            }
            if(!this.common.isEmpty(msg.section_data.sub_section_name)){
              this.subSectionName = msg.section_data.sub_section_name;
              switch(this.subSectionName){
                case 'Intent Report':
                  this.customerIntentView = msg;
                  this.intentChart = msg.section_data.sub_section_data.widgets_data[0].widget_data; 
                  //prerana 30-10-2020
                  if(!this.common.isEmpty(msg.section_data.sub_section_data.widgets_name)){
                    this.widgetName = msg.section_data.sub_section_data.widgets_name[0];
                  }
                  //Prerana 30-10-2020
                  this.intentChart['section'] = this.sectionName;
                  this.intentChart['subsection'] = this.subSectionName;
                  this.intentChart['widget'] = this.widgetName;
                  break;
                case 'Blended Intent':
                   this.product =  msg.section_data.sub_section_data.widgets_data[0].widget_data[0].product;
                   this.categoricalData =  msg.section_data.sub_section_data.widgets_data[0].widget_data[0].temperature;
                   this.widgetData = msg.section_data.sub_section_data.widgets_data[0].widget_data;
                   this.getUniqueDates();      
                   this.createChart();
                    break;
                case 'Marketing Engagement':
                  this.marketingCampaignData = msg;
                  //prerana 30-10-2020
                  if(!this.common.isEmpty(msg.section_data.sub_section_data.widgets_name)){
                    this.widgetName = msg.section_data.sub_section_data.widgets_name[0];
                  }
                  break;
                default:
                  console.log("No such subTab exists!",this.subSectionName);
                  this.dataNotfound = true;
                  break;
              }
            }
            if(this.tabLoader){
              this.tabLoader = false;
            }
            if(msg.hasOwnProperty('account_name') && msg.hasOwnProperty('account_logo')){
              var v3companyLogo = msg.account_logo+'#@@@#'+msg.account_name;
              this.v3propensityService.v3SendData(v3companyLogo);
            }
          } else {
            this.subSectionName = '';
            this.callType = "section_fresh_job";
            this.getCustomerIntentData();
          }       
        }else{
          this.showLoader = false;
          this.dataNotfound = true;
          if(this.tabLoader){
            this.tabLoader = false;
          }
        }
    });
    
  }

  getUniqueDates() {

    const dates: string[] = [];   
    this.widgetData.forEach(widget => {    
      if (widget.date) {
        dates.push(widget.date);
      }
    }); 
    this.uniqueDates = dates;
    console.log('dates ==',dates);   
  }

  filterDataByDate(selectedDate: string) {
    this.product = [];
    this.categoricalData =  [];
    this.widgetData.forEach(widget => { 
      if (widget.date == selectedDate) {
        this.product =  widget.product;
        this.categoricalData =  widget.temperature;
        this.createChart();
      }
    }); 
  }


  private convertToDate(dateString: string): Date {
    const [month, year] = dateString.split('-');
    return new Date(parseInt(year, 10), parseInt(month, 10) - 1);
  }

  clearCanvas() {
    const canvas = this.barCanvas.nativeElement;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
  }


  createChart() {
    // this.product = ['Ucaas', 'Ucaas', 'Ucaas', 'Ucaas', 'Ucaas', 'Ucaas', 'Ucaas'];
    // this.categoricalData = ['Hot', 'Cold', 'Hot', 'Cold', 'Warm', 'Cold', 'Hot'];
    this.clearCanvas();
    
    
    // Mapping categorical data to numerical values
    const numericalData = this.categoricalData.map(value => {
      switch (value) {
        case 'Cold': return 1;
        case 'Warm': return 2;
        case 'Hot': return 3;
        default: return 0;
      }
    });

    // Assigning colors based on the categorical data
    const backgroundColors = this.categoricalData.map(value => {
      switch (value) {
        case 'Cold': return 'rgba(12,83,163, 0.6)'; // Blue
        case 'Warm': return 'rgba(254,242,0, 0.6)'; // Yellow
        case 'Hot': return 'rgba(231,3,8, 0.8)'; // Red
        default: return 'rgba(201, 203, 207, 0.6)'; // Grey
      }
    });

    // const borderColors = this.categoricalData.map(value => {
    //   switch (value) {
    //     case 'Cold': return 'rgba(12,83,163, 1)'; // Blue
    //     case 'Warm': return 'rgba(254,242,0, 1)'; // Yellow
    //     case 'Hot': return 'rgba(231,3,8, 1)'; // Red
    //     default: return 'rgba(201, 203, 207, 1)'; // Grey
    //   }
    // });

    // const ctx = this.barCanvas.nativeElement.getContext('2d');

    // // Creating gradient backgrounds
    // const coldGradient = ctx.createLinearGradient(0, 0, 0, 400);
    // coldGradient.addColorStop(0, 'rgba(12,83,163, 0.7)');
    // coldGradient.addColorStop(1, 'rgba(12,83,163, 0.1)');

    // const warmGradient = ctx.createLinearGradient(0, 0, 0, 400);
    // warmGradient.addColorStop(0, 'rgba(254,242,0, 0.7)');
    // warmGradient.addColorStop(1, 'rgba(254,242,0, 0.1)');

    // const hotGradient = ctx.createLinearGradient(0, 0, 0, 400);
    // hotGradient.addColorStop(0, 'rgba(231,3,8, 0.8)');
    // hotGradient.addColorStop(1, 'rgba(231,3,8, 0.4)');

    // const gradients = this.categoricalData.map(value => {
    //   switch (value) {
    //     case 'Cold': return coldGradient;
    //     case 'Warm': return warmGradient;
    //     case 'Hot': return hotGradient;
    //     default: return 'rgba(201, 203, 207, 0.6)'; // Grey
    //   }
    // });

    if (this.chart) {
      this.chart.destroy();
    }

    this.chart = new Chart(this.barCanvas.nativeElement, {
      type: 'bar',
      data: {
        labels: this.product, 
        datasets: [
          {
            label: 'Product',
            data: numericalData,
            //backgroundColor: gradients,
            backgroundColor: backgroundColors,
            fill: false, // Remove the opaque background between lines
            //borderColor: borderColors,
            hoverBackgroundColor: backgroundColors, // Set to match the background color to prevent change on hover
            borderWidth: 1
          }
        ]
      },
      options: {
        responsive: true,
        scales: {
          yAxes: [{
            beginAtZero: true,
            ticks: {
              fontSize: 16,
              stepSize: 1,
              min: 0,
              max: 3,
              callback: function(value) {
                const labels = ['Cold', 'Warm', 'Hot'];
                return labels[value - 1] || '';
              }
            },
            scaleLabel: {
              display: true,
              labelString: 'Temperature Levels',
              fontSize: 16,
            }
          }],
          xAxes: [{
            ticks: {
              fontSize: 16,
            },
            scaleLabel: {
              display: true,
              labelString: 'Products',
              fontSize: 16,
            }
          }]
        },
        plugins: {
          tooltip: [{
            callbacks: {
              label: function(context) {
                const value = context.raw;
                const labels = ['', 'Cold', 'Warm', 'Hot'];
                return labels[value];
              }
            }
          }],
          legend: [{
            display: true,
            labels: {
              font: {
                size: 14
              }
            }
          }],
          labels: [{
            render: () => {}
          }]
        }
      }
    });
  }

  getCustomerIntentData(){
    this.datatosend = {
      "account_id": this.common.accountId,
      "section_name" : this.sectionName,
      "sub_section_name" : this.subSectionName,
      "asmi_v3_call_type" : this.callType,
      "widget_name": "",
      "filters" : []        
    };
    this.v3propensityService.requestForCustomerIntent(this.datatosend);     
  }
  
  ngOnDestroy(){
    this.opSubscription.unsubscribe();

    // Destroy the chart when the component is destroyed
    if (this.chart) {
      this.chart.destroy();
    }
  }
}
