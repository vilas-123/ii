import { Component, OnInit,  ViewChild ,ElementRef ,SimpleChanges} from '@angular/core';
import { Chart, ChartDataSets } from 'chart.js';
import { Router } from '@angular/router';
import {Subject, Subscription, } from"rxjs";
import { Input } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { OpportunitiesService } from 'src/app/shared/services/opportunities-service/opportunities.service';
import { RecommendationService } from 'src/app/shared/services/recommendation/recommendation.service';
import { HeaderService } from 'src/app/shared/services/header-service/header.service';
import * as introJs from 'intro.js/intro.js'; 
import { ToastrService } from 'ngx-toastr';
import { MatDialog } from '@angular/material';
import { IPopup, SuiPopupConfig } from 'ng2-semantic-ui';
import { V3PropensityService } from 'src/app/v3-propensity/services/v3-propensity.service';
import { NewRequestFormComponent } from 'src/app/shared/components/new-request-form/new-request-form.component';
import { NewRequestFormDatabaseComponent } from 'src/app/shared/components/new-request-database-form/new-request-database-form.component';
import { LocalStorageService } from 'src/app/v3-propensity/services/local-storage.service';
import { DownloadUsageReportFormComponent } from 'src/app/shared/components/download-usage-report-form/download-usage-report-form.component';
import { UploadAsmiDataComponent } from 'src/app/shared/components/upload-asmi-data/upload-asmi-data.component';
import { UploadglobaldataComponent } from 'src/app/shared/components/uploadglobaldata/uploadglobaldata.component';
import { WebTrackingComponent } from 'src/app/competition-market-positioning/components/web-tracking/web-tracking.component';
@Component({
  selector: 'app-matrix',
  templateUrl: './matrix.component.html',
  styleUrls: ['./matrix.component.css']
})
export class MatrixComponent implements OnInit {
  chart: Chart ;
  filterList: any = [];
  filtersData = {};
  fitersObj: any = {};
  selectedFilters = {};
  filterValueList: any = [];
  showClearFilter = false;
  filtericon:string;
  container:string;
  showUpdateAsmiBtn:boolean = false;
  //checkV3ShareAccountLink:string;
  xAxisMin = 0;
  xAxisMax = 0;
  yAxisMin = 0;
  yAxisMax = 0;
  tooltipData = {};
  date1=[{
    "Past Performance": 2.6,
    "Future Potential": 2.4,
    accountName: "SOCIETE GENERALE",
    logoImages:"https://asmiuat.com/logo_images/societeG.png",
    // logoImages: "https://asmiuat.com/logo_images/societegenerale.com.png",
    asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSoulAAD"
   },
   {
    "Past Performance": 2.9,
    "Future Potential": 2.2,
    accountName: "UBS",
    logoImages:"https://asmiuat.com/logo_images/UBS.png",
    // logoImages: "https://asmiuat.com/logo_images/ubs.com.png",
    asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSoqiAAD"
   },
   {
    "Past Performance": 2.9,
    "Future Potential": 2.2,
    accountName: "Hitachi Group",
    logoImages:"https://asmiuat.com/logo_images/hitachiE.png",
    asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000aBRi9AAG"
   }]
  daar4=[
    {
      "Past Performance": 2.6,
      "Future Potential": 2.7,
      accountName: "Schneider Electric",
    // logoImages:"https://asmiuat.com/logo_images/societeG.png", 
      logoImages: "https://asmiuat.com/logo_images/se.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSoujAAD"
     },
     {
      "Past Performance": 1.9,
      "Future Potential": 1.7,
      accountName: "Smith&Nephew",
    logoImages:"https://asmiuat.com/logo_images/smith.png", 
      // logoImages: "https://asmiuat.com/logo_images/smith-nephew.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000GSMdpAAH"
     },
     {
      "Past Performance": 2.8,
      "Future Potential": 2.3,
      accountName: "Goldman Sachs",
    // logoImages:"https://asmiuat.com/logo_images/societeG.png",

      logoImages: "https://asmiuat.com/logo_images/goldmansachs.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSop4AAD"
     },
     {
      "Past Performance": 2.9,
      "Future Potential": 3.3,
      accountName: "CARGILL INDIA PVT LTD",
      // logoImages:"https://asmiuat.com/logo_images/societeG.png",

      logoImages: "https://asmiuat.com/logo_images/cargill.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000JkmBRAAZ"
     },
     {
      "Past Performance": 3.4,
      "Future Potential": 3.1,
      accountName: "KPMG",
      // logoImages:"https://asmiuat.com/logo_images/societeG.png",

      logoImages: "https://asmiuat.com/logo_images/home.kpmg.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000G2CSzAAN"
     },
     {
      "Past Performance": 2,
      "Future Potential": 1.8,
      accountName: "Maersk",
      logoImages:"https://asmiuat.com/logo_images/maersk.png",

      // logoImages: "https://asmiuat.com/logo_images/maersk.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000EtZPvAAN"
     }, 
     {
      "Past Performance": 2.3,
      "Future Potential": 2.6,
      accountName: "Intel Corporation", 
      logoImages: "https://asmiuat.com/logo_images/intel.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000GSDyqAAH"
     },     
     {
      "Past Performance": 3,
      "Future Potential": 2.3,
      accountName: "Morgan Stanley",
      logoImages: "https://asmiuat.com/logo_images/morganstanley.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSophAAD"
     }, 
     {
      "Past Performance": 3.1,
      "Future Potential": 3.4,
      accountName: "STANDARD CHARTERED",
      logoImages: "https://asmiuat.com/logo_images/sc.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000EUqpZAAT"
     },
       {
      "Past Performance": 2.6,
      "Future Potential": 3,
      accountName: "Hitachi ABB Power Grids, Energy  Ltd",
      logoImages: "https://asmiuat.com/logo_images/hitachi.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/company-info/0016700005MupYnAAJ"
     },
    
     {
      "Past Performance": 3.4,
      "Future Potential": 2.3,
      accountName: "Cap Gemini",
      logoImages:"https://asmiuat.com/logo_images/capgemini.png",

      // logoImages: "https://asmiuat.com/logo_images/capgemini.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000001OhoXOAAZ"
     }, 

    {
      "Past Performance": 3.1,
      "Future Potential": 3.4,
      accountName: "General Electric Company",
      logoImages: "https://asmiuat.com/logo_images/ge.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSooyAAD"
     },
     {
      "Past Performance": 2.7,
      "Future Potential": 2,
      accountName: "Honeywell",
      logoImages: "https://asmiuat.com/logo_images/honeywell.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000E1z39AAB"
     },
     {
      "Past Performance": 2.8,
      "Future Potential": 2.5,
      accountName: "DELL - EMC",
      logoImages: "https://asmiuat.com/logo_images/dell.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/company-info/0012000000E1WMyAAN"
     },
     {
      "Past Performance": 2.8,
      "Future Potential": 2.3,
      accountName: "Johnson Controls Inc",
      logoImages: "https://asmiuat.com/logo_images/johnsoncontrols.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSojeAAD"
     },
     {
      "Past Performance": 2.8,
      "Future Potential": 2.6,
      accountName: "Unilever",
      logoImages: "https://asmiuat.com/logo_images/hul.co.in.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSonaAAD"
     },
     {
      "Past Performance": 2.7,
      "Future Potential": 2.7,
      accountName: "Deloitte Consulting",
      logoImages: "https://asmiuat.com/logo_images/www2.deloitte.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/company-info/0012000001HC6BpAAL"
     },
     {
      "Past Performance": 3.2,
      "Future Potential": 1.7,
      accountName: "Siemens",
      logoImages: "https://asmiuat.com/logo_images/siemens.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000PqOYSAA3"
     },
     {
      "Past Performance": 2.9,
      "Future Potential": 3.1,
      accountName: "VISA INTERNATIONAL SERVICE ASSOCIATION",
      logoImages: "https://asmiuat.com/logo_images/visa.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/00120000006rKrnAAE"
     }, 
     {
      "Past Performance": 2,
      "Future Potential": 3,
      accountName: "Ernst & Young Pvt.Ltd.",
      logoImages: "https://asmiuat.com/logo_images/ey.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000GrRepAAF"
     }, 
    
     {
      "Past Performance": 2.9,
      "Future Potential": 1.7,
      accountName: "Johnson & Johnson Limited",
      logoImages:"https://asmiuat.com/logo_images/gg.png", 

      // logoImages: "https://asmiuat.com/logo_images/jnj.in.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000FtOTtAAN"
     }
    
  ]
  daer2=[
    {
      "Past Performance": 1.6,
      "Future Potential": 1.7,
      accountName: "BLOOMBERG",
        logoImages:"https://asmiuat.com/logo_images/bloomberg.png",

      // logoImages: "https://asmiuat.com/logo_images/bloomberg.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSoo9AAD"
     },
     {
      "Past Performance": 2.8,
      "Future Potential": 2,
      accountName: "TJX Europe Limited",
      logoImages:"https://asmiuat.com/logo_images/tjx.png",

      // logoImages: "https://asmiuat.com/logo_images/tkmaxx.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0010O000021PlHMQA0"
     },
     {
      "Past Performance": 2.8,
      "Future Potential": 2.3,
      accountName: "Stellantis",
      logoImages:"https://asmiuat.com/logo_images/stellantis.png",

      // logoImages:"https://asmiuat.com/logo_images/stellantis.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0010O00002ITXvaQAH"
     },
    
     {
      "Past Performance": 3.1,
      "Future Potential": 3.1,
      accountName: "BARCLAYS",
      logoImages:"https://asmiuat.com/logo_images/barclays.png", 
      // logoImages: "https://asmiuat.com/logo_images/home.barclays.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/company-info/0012000001BcVfAAAV"
     },
     {
      "Past Performance": 2.8,
      "Future Potential": 2.6,
      accountName: "Avis Budget Group",
      logoImages: "https://asmiuat.com/logo_images/avisbudgetgroup.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0010X00004g92XcQAI"
     },
    
     {
      "Past Performance": 3,
      "Future Potential": 2.1,
      accountName: "ASM International",
      logoImages:"https://asmiuat.com/logo_images/asm.png", 

      // logoImages: "https://asmiuat.com/logo_images/asm.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000001OhxwWAAR"
     },
     {
      "Past Performance": 2.6,
      "Future Potential": 2.3,
      accountName: "Hitachi Group",
      logoImages:"https://asmiuat.com/logo_images/hitachiE.png", 

      // logoImages: "https://asmiuat.com/logo_images/hitachi.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000aBRi9AAG"
     },
     {
      "Past Performance": 1.6,
      "Future Potential": 1.5,
      accountName: "Citadel Investment Group",
      logoImages:"https://asmiuat.com/logo_images/citadel.png", 

      // logoImages: "https://asmiuat.com/logo_images/citadel.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000h9N9UAAU"
     }, {
      "Past Performance": 3.3,
      "Future Potential": 2.3,
      accountName: "SYNNEX Corporation",  
      logoImages: "https://asmiuat.com/logo_images/synnexcorp.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/company-info/0012000000WTzx9AAD"
     }
    
  ]
  Daret=[
    {
      "Past Performance": 2.9,
      "Future Potential": 3.1,
      accountName: "JP Morgan", 
      logoImages:"https://asmiuat.com/logo_images/jpMorg.png", 
      // logoImages: "https://asmiuat.com/logo_images/jpmorganchase.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSoiIAAT"
     },{
      "Past Performance": 2.7,
      "Future Potential": 2.2,
      accountName: "AXA",
      logoImages: "https://asmiuat.com/logo_images/axa.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/00120000007iJo1AAE"
     },
     {
      "Past Performance": 2.3,
      "Future Potential": 1.8,
      accountName: "MasterCard India Services Pvt Ltd",
      logoImages:"https://asmiuat.com/logo_images/masterC.png", 

      // logoImages: "https://asmiuat.com/logo_images/mastercard.co.in.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000LJshXAAT"
     },
     {
      "Past Performance": 2.9,
      "Future Potential": 2.6,
      accountName: "HSBC",
      logoImages:"https://asmiuat.com/logo_images/hsbc.png",  
      // logoImages: "https://asmiuat.com/logo_images/hsbc.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/00120000004vwSNAAY"
     },
     {
      "Past Performance": 2.2,
      "Future Potential": 2.3,
      accountName: "American Express",
      logoImages: "https://asmiuat.com/logo_images/americanexpress.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSonwAAD"
     },
      
     {
        "Past Performance": 3.1,
        "Future Potential": 3.1,
        accountName: "Wells Fargo & Company",
        logoImages: "https://asmiuat.com/logo_images/wellsfargo.com.png",
        asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000H6WOiAAN"
       },
     {
        "Past Performance": 3.1,
        "Future Potential": 3.4,
        accountName: "APPLE",
        logoImages: "https://asmiuat.com/logo_images/apple.com.png",
        asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000E1UqrAAF"
       }, 
       {
        "Past Performance": 3.3,
        "Future Potential": 2.9,
        accountName: "PepsiCo Incorporated",
        logoImages:"https://asmiuat.com/logo_images/pepsico.png", 

        // logoImages: "https://asmiuat.com/logo_images/pepsico.com.png",
        asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000CzdAUAAZ"
       },
       {
        "Past Performance": 2.9,
        "Future Potential": 2.5,
        accountName: "BNP PARIBAS",
        logoImages:"https://asmiuat.com/logo_images/bnP.png", 

        // logoImages: "https://asmiuat.com/logo_images/group.bnpparibas.png",
        asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSojCAAT"
       },
       {
        "Past Performance": 2.5,
        "Future Potential": 2.8,
        accountName: "DEUTSCHE BANK",
        logoImages:"https://asmiuat.com/logo_images/DeutscheB.png", 

        // logoImages: "https://asmiuat.com/logo_images/db.com.png",
        asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSoscAAD"
       }, 
     {
      "Past Performance": 3,
      "Future Potential": 2.3,
      accountName: "Accenture",
      logoImages:"https://asmiuat.com/logo_images/accenture.png",   

      // logoImages: "https://asmiuat.com/logo_images/accenture.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSo2MAAT"
     },
     {
      "Past Performance": 2.9,
      "Future Potential": 2.4,
      accountName: "CITI BANK", 
      logoImages:"https://asmiuat.com/logo_images/city.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSooNAAT"
     },
     {
      "Past Performance": 2.5,
      "Future Potential": 2.6,
      accountName: "BANK OF AMERICA",
      logoImages: "https://asmiuat.com/logo_images/bankofamerica.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000E2MNyAAN"
     },
     {
      "Past Performance": 3.1,
      "Future Potential": 2.9,
      accountName: "Samsung",
      logoImages:"https://asmiuat.com/logo_images/samsung.png",   
      // logoImages: "https://asmiuat.com/logo_images/samsung.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSomqAAD"
     },
     {
      "Past Performance": 2.5,
      "Future Potential": 2.6,
      accountName: "Boeing Company",
      logoImages:"https://asmiuat.com/logo_images/BoeinG.png",   

      // logoImages: "https://asmiuat.com/logo_images/boeing.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/company-info/0012000000Kdj0bAAB"
     }, 
     
     {
      "Past Performance": 3.4,
      "Future Potential": 2,
      accountName: "Bosch Group",
      logoImages:"https://asmiuat.com/logo_images/bosch.png",   
      // logoImages: "https://asmiuat.com/logo_images/bosch.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000E1z6GAAR"
     },
     
     
     {
      "Past Performance": 2.9,
      "Future Potential": 2.5,
      accountName: "VOLKSWAGEN Aktiengesellschaft",
      logoImages:"https://asmiuat.com/logo_images/volkswagen.png",   
      // logoImages: "https://asmiuat.com/logo_images/volkswagenag.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000G5ChHAAV"
     },
     {
      "Past Performance": 3.5,
      "Future Potential": 2.2,
      accountName: "Teleperformance",
      logoImages:"https://asmiuat.com/logo_images/teleperformance.com.png",   
      // logoImages: "https://asmiuat.com/logo_images/volkswagenag.com.png",
      asmiLink: "https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000o0ISgAAM"
     },
  ];
  public options: any = {
    chart: {
      type: 'bubble',
      plotBorderWidth: 1,
      zoomType: 'xy',
    },
    legend: {
      enabled:false
        },
    title: {
      text: 'Sugar and fat intake per country',
    },
    accessibility: {
      point: {
        valueDescriptionFormat:
          '{index}. {point.name}, fat: {point.x}g, sugar: {point.y}g, obesity: {point.z}%.',
      },
    },
    xAxis: {
      gridLineWidth: 1,
      title: {
        text: 'Future Potential',
      },
      labels: {
        format: '{value}',
      },
      
      accessibility: {
        rangeDescription: 'Range: 60 to 100 grams.',
      },
    },

    yAxis: {
      startOnTick: false,
      endOnTick: false,
      title: {
        text: 'Past Performance',
      },
      labels: {
        format: '{value}',
      },
      maxPadding: 0.5,
       
      accessibility: {
        rangeDescription: 'Range: 0 to 160 grams.',
      },
    },

    tooltip: {
      useHTML: true,
      headerFormat: '<table>',
      pointFormat:
     ' <img src="https://asmiuat.com/logo_images/jpmorganchase.com.png" alt="{point.country}">'+
        // '<tr><th colspan="2"><h3>{point.country}</h3></th></tr>' +
        '<tr><th>Past Performance:</th><td>{point.x}</td></tr>' +
        '<tr><th>Future Potential:</th><td>{point.y}g</td></tr>' +
        '<tr><th><a href="https://asmiuat.com/ui/propensity/#/v3-propensity/0012000000BSoiIAAT">Link</a></th></tr>',
      footerFormat: '</table>',
      followPointer: true,
    },

    plotOptions: {
      series: {
        dataLabels: {
          enabled: true,
          format: '{point.name}',
        },
      },
    },

    series: [
      {
        data: [
          { x: 2.9, y: 3.1, name: 'JP Morgan',   country: 'JP Morgan'},
          { x: 3.1, y: 3.1, name: 'Wells Fargo & Company', country: 'Wells Fargo & Company' },
          { x: 3.1, y: 3.4,   name: 'APPLE', country: 'APPLE' },
          { x: 3, y: 2.3,   name: 'Morgan Stanley',   country: 'Morgan Stanley',   },
          { x: 2.5, y: 2.6,   name: 'Boeing Company', country: 'Boeing Company' },
          { x: 2.9, y: 3.1,   name: 'VISA INTERNATIONAL SERVICE ASSOCIATION', country: 'VISA INTERNATIONAL SERVICE ASSOCIATION' },
          { x: 3.1, y: 3.1,   name: 'BARCLAYS',   country: 'BARCLAYS',   },
          { x: 3.1, y: 3.4,   name: 'STANDARD CHARTERED', country: 'STANDARD CHARTERED' },
          { x: 3, y: 2.3,   name: 'Accenture', country: 'Accenture' },
          { x: 2.5, y: 2.6,   name: 'BANK OF AMERICA',   country: 'BANK OF AMERICA',   },
          { x: 3.1, y: 3.1,   name: 'Wells Fargo & Company', country: 'Wells Fargo & Company' },
          { x: 3.1, y: 3.4,   name: 'FI', country: 'Finland' },
        ],
      },
    ],
  };
  @Input() companies:any;
  @Input() propensity_page:boolean;
  @Input() collectionnum:any;
  @Input() headingText:any;
  @Input() newRequestBtn:boolean;
  @Input() checkV3ShareAccountLink:any;
  @ViewChild('hamburgerIcon') hamburgerIcon: ElementRef;
  title:string;
  accountName="";
  aa:boolean=false;
  showcompetitionAnalysisTemplate1 = false;
  searchText;
  DownloadReportAndUpdateAsmiEmailIds:any = [];
  showCompetitionAnalysisDataPopup1:IPopup;
  showDownloadReportAndUpdateAsmiBtn:boolean = false;
  showwebtrakBtn:boolean = false;
  pageIsOpen = false;
  windowWidth;
  windowHeight;
  currentCard;
  nCards;
  cards;
  cover:any;
  companyIcon:string;
  sharedDataadd:any;
  maxpage:number = 4;
  selectedPage:any;
  sectionName: any;
  localData: any; 
  subSectionName:any;
  widgetName: any;
  currentPage:any = 1;
  limit:any = 16;
  companieDataLoading = true;
  newCompaniersData = [];
  newCompaniersData1:any = [];
  public chartObject: ChartDataSets[];
  constructor(
    private oppservice:OpportunitiesService,
    private router: Router,
    private common : CommonServiceService,    
    private recommendationService: RecommendationService,
    private toastr: ToastrService,
    public dialog: MatDialog,
    private localStorageService:LocalStorageService,
    private headerService : HeaderService,
    private v3propensityService : V3PropensityService
  ) { }
  opSubscription : Subscription;
  ngOnInit() { 
    this.chartObject = [  
    ];

    this.v3propensityService.getg50details().subscribe(
      (data:any) => { 
        var data = data['data'];
        this.newCompaniersData1 = data.data;
      }
    ); 

    // this.v3propensityService.getgUsers().subscribe(
    //   (data:any) => { 
    //     var data = data['data'];
    //     this.users = data.data;
    //   }
    // );
    
    this.companieDataLoading = false;
    // this.readMore = false;
    // this.visible1 = true;
    this.newCompaniersData.push(1);
    //this.container  = 'container';     

    // this.followLabel=[];

    // if(this.newCompaniersData.length){
    //   this.newCompaniersData.forEach(obj => {
    //     this.followLabel.push("Following");
    //   })
    // }
  //}
  //this.visible1 = true;
  // chart('container', this.options);
  this.windowWidth = window.innerWidth;
  this.windowHeight = window.innerHeight;
  this.cover = document.getElementById('cover');
  this.companyIcon = 'assets/images/company-icon.png';
  this.selectedPage = 1;
  this.localStorageService.remove('tab_home');
  this.localStorageService.remove('tab_existing_relationship');
  this.localStorageService.remove('tab_account_overview');
  this.localStorageService.remove('tab_business_perspective');
  this.localStorageService.remove('tab_it_perspective');
  this.localStorageService.remove('tab_customer_intent');
  this.localStorageService.remove('tab_potential_opportunities');
  
  let userData: any = this.common.getLocalData(0);
  if(!this.common.isEmpty(userData)){
    this.DownloadReportAndUpdateAsmiEmailIds = this.common.getDownloadReportAndUploadDataEmailIds();
    if(this.DownloadReportAndUpdateAsmiEmailIds.hasOwnProperty('download_access')){
      if(this.DownloadReportAndUpdateAsmiEmailIds.download_access){
        this.showDownloadReportAndUpdateAsmiBtn = (this.DownloadReportAndUpdateAsmiEmailIds.download_access.indexOf(userData.email.toLowerCase()) != -1) ? true : false;
      }
    }
    if(this.DownloadReportAndUpdateAsmiEmailIds.hasOwnProperty('upload_access')){
      if(this.DownloadReportAndUpdateAsmiEmailIds.upload_access){
        this.showwebtrakBtn = (this.DownloadReportAndUpdateAsmiEmailIds.upload_access.indexOf(userData.email.toLowerCase()) != -1) ? true : false;
        this.showUpdateAsmiBtn = (this.DownloadReportAndUpdateAsmiEmailIds.upload_access.indexOf(userData.email.toLowerCase()) != -1) ? true : false;
      }
    }
    //console.log('---------------->'+this.showDownloadReportAndUpdateAsmiBtn,this.DownloadReportAndUpdateAsmiEmailIds);     
  }

    if(this.headerService.getSendInit() !== 'searchCall'){
      let data = {"query": "","page": 'propensity_page'};
      this.headerService.sendInit(data);
    }
    
    this.opSubscription = this.oppservice.getInit().subscribe(
      (msg: any)  => {
        
         //msg.asmi_intro=[];
         if(msg.hasOwnProperty('asmi_intro')){
          this.common.setQuestionsArr(msg.asmi_intro);
        }

         if(!this.common.isEmpty(msg) && msg.home_page && this.common.isEmpty(msg.companies)){

          this.common.changeMsgType(false);
            this.common.changeType(false);
         }else if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.companies)){
            
            if(msg.hasOwnProperty('asmi_v3_accounts_sharepont_link') && msg.asmi_v3_accounts_sharepont_link != ''){
              this.checkV3ShareAccountLink = msg.asmi_v3_accounts_sharepont_link;
            }

          } else {
            this.common.changeMsgType(true);
            setTimeout(() => {
              this.common.changeMsgType(false);
            },3000);
            this.common.changeType(false)
          }

          //questions are empty then run help tour
          //console.log("pppppppppppppppppppppp", this.common.questions)
          setTimeout(()=>{
            if(!this.common.isEmpty(this.common.questions) && this.common.getHiddenValue() == true && msg.heading == "Search Results" && this.common.getNextIntroValue() == true  && localStorage.getItem('enableTour') == 'true'){
              this.common.intro.start().goToStepNumber(2);
            }
          }, 500)

       }
    );

    this.container  = 'container'; 
  }
  name = 'Angular   6';
  canvas: any;
  ctx: any;
  @ViewChild('mychart') mychart;

  ngAfterViewInit() {
    this.canvas = this.mychart.nativeElement; 
    this.ctx = this.canvas.getContext('2d');

    let myChart = new Chart(this.ctx, {
      type: 'bubble',
      
      // data: {
      //   datasets: [{
      //     label: 'Höhenlinie',
      //     backgroundColor: "rgba(255, 99, 132,0.4)",
      //     borderColor: "rgb(255, 99, 132)",
      //     fill: true,
      //     data: [  ],
      //   }]
      // },
      options: {
        responsive: true,
        title: {
          display: true,
          text: 'Top 50 View Matrix'
        },
        scales: {
          xAxes: [{
            type: 'linear',
            position: 'bottom',
            // ticks: {
            //   userCallback: function (tick) {
            //     if (tick >= 1000) {
            //       return (tick / 1000).toString() + 'km';
            //     }
            //     return tick.toString() + 'm';
            //   }
            // },
            scaleLabel: {
              labelString: 'Past Performance',
              display: true,
            }
          }],
          yAxes: [{
            type: 'linear',
            // ticks: {
            //   userCallback: function (tick) {
            //     return tick.toString() + 'm';
            //   }
            // },
            scaleLabel: {
              labelString: 'Future Potential',
              display: true
            }
          }]
        }
      }
    });
  }

  downUsageReportForm($event){
    console.log('downUsageReportForm($event)',$event);
    var userEmailId:any = '';
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      userEmailId = userData.email;
    }
    const dialogRef = this.dialog.open(DownloadUsageReportFormComponent, {
      width: '50%',
      height: 'auto',
      disableClose: true,
      data: {
        accountId: '',
        accountName: '',
        reuesterEmailId: userEmailId,
        section:"Home",
        subsection:"Home",
        widget:"Home",
        zone:"landing page",
        DownloadReportAndUpdateAsmiEmailIds: this.DownloadReportAndUpdateAsmiEmailIds,
        showDownloadReportAndUpdateAsmiBtn: this.showDownloadReportAndUpdateAsmiBtn
      }
    });
  }
  updateAsmiData($event){
    // console.log('updateAsmiData===>',$event);
    var userEmailId:any = '';
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      userEmailId = userData.email;
    }
    const dialogRef = this.dialog.open(UploadAsmiDataComponent, {
      width: '65%',
      height: 'auto',
      disableClose: true,
      data: {
        accountId: '',
        accountName: '',
        reuesterEmailId: userEmailId,
        section:"Home",
        subsection:"Home",
        widget:"Home",
        zone:"landing page",
        DownloadReportAndUpdateAsmiEmailIds: this.DownloadReportAndUpdateAsmiEmailIds,
        showUpdateAsmiBtn: this.showUpdateAsmiBtn
      }
    });
  }
  upwebtrackData($event){
    // console.log('updateAsmiData===>',$event);
    var userEmailId:any = '';
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      userEmailId = userData.email;
    }
    const dialogRef = this.dialog.open(WebTrackingComponent, {
      width: '75%',
      height: 'auto',
      disableClose: true,
      data: {
        accountId: '',
        accountName: '',
        reuesterEmailId: userEmailId,
        section:"Home",
        subsection:"Home",
        widget:"Home",
        zone:"landing page",
        DownloadReportAndUpdateAsmiEmailIds: this.DownloadReportAndUpdateAsmiEmailIds,
        showwebtrakBtn: this.showwebtrakBtn
      }
    });
  }
  updateNewAsmiData($event){
    var userEmailId:any = '';
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      userEmailId = userData.email;
    }
    const dialogRef = this.dialog.open(UploadglobaldataComponent, {
      width: '65%',
      height: 'auto',
      disableClose: true,
      data: {
        accountId: '',
        accountName: '',
        reuesterEmailId: userEmailId,
        section:"Home",
        subsection:"Home",
        widget:"Home",
        zone:"landing page",
        DownloadReportAndUpdateAsmiEmailIds: this.DownloadReportAndUpdateAsmiEmailIds,
        showUpdateAsmiBtn: this.showUpdateAsmiBtn
      }
    });
  }

  openNewRequestForm($event){    

    this.sendTrackData("New Request");

    var userEmailId:any = '';
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      userEmailId = userData.email;
    }
    const dialogRef = this.dialog.open(NewRequestFormComponent, {
      width: '50%',
      disableClose: true,
      data: {
        accountId: '',
        accountName: '',
        reuesterEmailId: userEmailId,
        section:"Home",
        subsection:"Home",
        widget:"Home",
        showAccountFlag: true,
        zone:"landing page"
      }
    });
  }
  openNewRequestFormDatabase($event){    

    this.sendTrackData("New Request");

    var userEmailId:any = '';
    let userData: any = this.common.getLocalData(0);
    if(!this.common.isEmpty(userData)){
      userEmailId = userData.email;
    }
    const dialogRef = this.dialog.open(NewRequestFormDatabaseComponent, {
      width: '50%',
      disableClose: true,
      data: {
        accountId: '',
        accountName: '',
        reuesterEmailId: userEmailId,
        section:"Home",
        subsection:"Home",
        widget:"Home",
        showAccountFlag: true,
        zone:"landing page"
      }
    });
  }
  
  sendTrackData(widget =""){
    let localData = this.common.getLocalData(0);
    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, localData['email'], localData['username'],"Home","", widget, [],"","","","landing page");
  }
}; 
 

