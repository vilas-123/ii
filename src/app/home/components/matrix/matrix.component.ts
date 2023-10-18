import { Component, OnInit,  ViewChild } from '@angular/core';
import { Chart, ChartDataSets } from 'chart.js';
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
  public chartObject: ChartDataSets[];
  constructor() { }

  ngOnInit() { 
    this.chartObject = [  
    ];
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
    }; 
 

