import { Component, OnInit, SimpleChanges } from '@angular/core';
import { ActivatedRoute, Params } from '@angular/router';
import { CompanyDetailsService } from '../../../company-details/services/company-details.service';
import { Subscription } from 'rxjs';
import {FormControl} from '@angular/forms';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';

@Component({
  selector: 'app-opportunitiespage',
  templateUrl: './opportunitiespage.component.html',
  styleUrls: ['./opportunitiespage.component.css']
})



export class OpportunitiespageComponent implements OnInit {
  weeklyHasData: boolean = false;
  accId = 0;
  winHT: number;
  winWT: number;
  headerHt: number;
  resultHT: number;
  headSpace: number;

  opSubscription : Subscription;

  allNewsData:any;
  newslist: any = [];
  bid_category:any;
  product_lob:any;
  region:any;
  owner_name:any;
  total_mrc:any;
  stage_name:any;
  insights_total_count:any;
  insights_total_mrc:any;
  insights_user_opportunities_count:any;
  insights_user_opportunities_mrc:any;
  company_id:any;
  opportunity_id:any;
  contractStatement:any;
  contactStatement:any;
  logo_path:any;
  total_revenue:any;
  excel_link:any;
  commonLength:number = 4;

  newHasData:boolean = false;
  commonHasData:boolean = false;
  logoHasData:boolean = false;
  selectOppHasData:boolean = false;
  productHasData:boolean = false;
  totaloppHasData:boolean = false;
  chaseoppHasData:boolean = false;
  contactsHasData:boolean = false;
  contractHasData:boolean = false;
  ICPHasData:boolean = false;
  analystHasData:boolean = false;
  convPointHasData:boolean = false;
  competitorsHasData:boolean = false;
  RevenueHasData:boolean = false;
  revenueHasData:boolean = false;
  stepHasData:boolean = false;
  productsHasData:boolean = false;
  casestudiesHasData:boolean = false;
  ICTHasData:boolean = false ;
  contractsinfoHasData:boolean= false;
  relationshipTagHasData:boolean = false;

  ict_data:any
  products:any[];
  opportunitiesArr:any = [];
  stepArr:any = [];
  showstep  = false;
  stepClassArr:any = [];
  stepClassObj:any = {};
  chaseArr:any = []
  contacts_list:any = [];
  revenue_analysis:any = [];
  RevenueKeyArr:any = [];
  RevenueVallArr:any = [];
  intentChart: any = {};
  toolTipstyleOBJ:object;
  totalContacts:any;
  btnLoader:boolean = false;
  LOBArr:any = [ "MSS", "TDM", "OOJ"];

  case_studies:any = [];
  icp_data:any;
  contracts_info_data:any;
  contractHeadings: any = {};
  contractRows: any = {};
  contractsKeySelected: any;
  contracts_info_dataTag: any;
  contractsKey:any = [];
  hotTipArr:any = [];
//   relationshipData:any = {
//     "pop_info": [
//         {
//             "city": "",
//             "longitude": 103.8520359,
//             "country_code": "SG",
//             "latitude": 1.2904753,
//             "IZO_info": [
//                 "MSFT Azure(Microsoft Azure)",
//                 "AWS(Amazon Web Service)",
//                 "Equinix Cloud Exchange"
//             ],
//             "GVPN_info": [
//                 "Priority Ethernet",
//                 "TP Ready",
//                 "GVPN"
//             ]
//         },
//         {
//             "city": "",
//             "longitude": 13.8520359,
//             "country_code": "IN",
//             "latitude": 11.2904753,
//             "IZO_info": [],
//             "GVPN_info": [
//                 "Priority Ethernet",
//                 "GVPN"
//             ]
//         },
//         {
//             "city": "",
//             "longitude": 63.8520359,
//             "country_code": "US",
//             "latitude": 81.2904753,
//             "IZO_info": [
//                 "AWS(Amazon Web Service)",
//                 "Equinix Cloud Exchange"
//             ],
//             "GVPN_info": []
//         },
//         {
//             "city": "",
//             "longitude": 3.8520359,
//             "country_code": "SL",
//             "latitude": 91.2904753,
//             "IZO_info": [
//                 "MSFT Azure(Microsoft Azure)",
//                 "Equinix Cloud Exchange"
//             ],
//             "GVPN_info": [
//                 "Priority Ethernet"
//             ]
//         }
//     ],
//     "feasible_product_locations": {
//         "filters": {
//             "product": [
//                 "Internet Access Service"
//             ]
//         },
//         "add_checkbox":["pop_info"],
// 	"heading": "see the feasible product locations",
//         "statement": "We can deploy IZO WAN in Pune, Mumbai etc.",
//         "locations": [
//             {
//                 "latitude": 22.5677459,
//                 "city": "Kolkata",
//                 "product": "Internet Access Service",
//                 "longitude": 88.3476023,
//                 "country_code": "IN"
//             }
//         ]
//     },
//     "company_locations": [
//         {
//             "latitude": 1.2904753,
//             "city": "Singapore",
//             "country_code": "SG",
//             "longitude": 103.8520359
//         },
//         {
//             "latitude": 13.0801721,
//             "city": "Kolkata",
//             "country_code": "IN",
//             "longitude": 80.2838331
//         },
//         {
//             "latitude": 12.9791198,
//             "city": "Bangalore",
//             "country_code": "IN",
//             "longitude": 77.5912997
//         },
//         {
//             "latitude": 17.3616079,
//             "city": "Hyderabad",
//             "country_code": "IN",
//             "longitude": 78.4746286
//         },
//         {
//             "latitude": 39.0437192,
//             "city": "",
//             "country_code": "US",
//             "longitude": -77.4874899
//         },
//         {
//             "latitude": -33.8548157,
//             "city": "Sydney",
//             "country_code": "AU",
//             "longitude": 151.2164539
//         },
//         {
//             "latitude": 55.7029296,
//             "city": "",
//             "country_code": "SE",
//             "longitude": 13.1929449
//         },
//         {
//             "latitude": 22.2793278,
//             "city": "Hong Kong",
//             "country_code": "CN",
//             "longitude": 114.1628131
//         }
//     ],
//     "similar_companies": {
//         "filters": {
//             "region": [
//                 "Europe",
//                 "India",
//                 "Americas"
//             ],
//             "industry": [
//                 "Financial",
//                 "Information Technology"
//             ],
//             "product": [
//                 "Internet Access Service"
//             ]
//         },

//         "add_checkbox": ["company_locations"],
//         "heading": "see the deployment of IZO WAN in similar companies",
//         "statement": "we can deploy IZO SDWAN in APAC",
//         "locations": [
//             {
//                 "city": "Cochin",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSoiIAAT",
//                 "region": "India",
//                 "longitude": 76.2536614,
//                 "account_name": "JP Morgan Chase & Co",
//                 "country_code": "IN",
//                 "latitude": 9.9633864,
//                 "industry": "Financial"
//             },
//             {
//                 "city": "Mumbai",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSoiIAAT",
//                 "region": "India",
//                 "longitude": 72.8353355,
//                 "account_name": "JP Morgan Chase & Co",
//                 "country_code": "IN",
//                 "latitude": 18.9387711,
//                 "industry": "Financial"
//             },
//             {
//                 "city": "Mumbai",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "India",
//                 "longitude": 72.8353355,
//                 "account_name": "Microsoft Corporation",
//                 "country_code": "IN",
//                 "latitude": 18.9387711,
//                 "industry": "Information Technology"
//             },
//             {
//                 "city": "Bengaluru",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "India",
//                 "longitude": 77.5912997,
//                 "account_name": "Microsoft Corporation",
//                 "country_code": "IN",
//                 "latitude": 12.9791198,
//                 "industry": "Information Technology"
//             },
//             {
//                 "city": "Chennai",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "India",
//                 "longitude": 80.2838331,
//                 "account_name": "Microsoft Corporation",
//                 "country_code": "IN",
//                 "latitude": 13.0801721,
//                 "industry": "Information Technology"
//             },
//             {
//                 "city": "Gurgaon",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "India",
//                 "longitude": 77.0299194,
//                 "account_name": "Microsoft Corporation",
//                 "country_code": "IN",
//                 "latitude": 28.4646148,
//                 "industry": "Information Technology"
//             },
//             {
//                 "city": "New Delhi",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "India",
//                 "longitude": 77.2022662,
//                 "account_name": "Microsoft Corporation",
//                 "country_code": "IN",
//                 "latitude": 28.6141793,
//                 "industry": "Information Technology"
//             },
//             {
//                 "city": "Hyderabad",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "India",
//                 "longitude": 78.4746286,
//                 "account_name": "Microsoft Corporation",
//                 "country_code": "IN",
//                 "latitude": 17.3616079,
//                 "industry": "Information Technology"
//             },
//             {
//                 "city": "Chennai",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "Americas",
//                 "longitude": 80.2838331,
//                 "account_name": "Microsoft Corporation",
//                 "country_code": "IN",
//                 "latitude": 13.0801721,
//                 "industry": "Information Technology"
//             },
//             {
//                 "city": "Mumbai",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "Americas",
//                 "longitude": 72.8353355,
//                 "account_name": "Microsoft Corporation",
//                 "country_code": "IN",
//                 "latitude": 18.9387711,
//                 "industry": "Information Technology"
//             },
//             {
//                 "city": "Pune",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "Americas",
//                 "longitude": 73.8543185,
//                 "account_name": "Microsoft Corporation",
//                 "country_code": "IN",
//                 "latitude": 18.5203062,
//                 "industry": "Information Technology"
//             },
//             {
//                 "city": "New Delhi",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "Americas",
//                 "longitude": 77.2022662,
//                 "account_name": "Microsoft Corporation",
//                 "country_code": "IN",
//                 "latitude": 28.6141793,
//                 "industry": "Information Technology"
//             },
//             {
//                 "city": "New York",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "Europe",
//                 "longitude": -73.9871558,
//                 "account_name": "Microsoft Corporation",
//                 "country_code": "US",
//                 "latitude": 40.7308619,
//                 "industry": "Information Technology"
//             },
//             {
//                 "city": "Singapore",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "Europe",
//                 "longitude": 103.8520359,
//                 "account_name": "Microsoft Corporation",
//                 "country_code": "SG",
//                 "latitude": 1.2904753,
//                 "industry": "Information Technology"
//             },
//             {
//                 "city": "Delhi",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "Americas",
//                 "longitude": 77.1716954,
//                 "account_name": "Microsoft Corporation",
//                 "country_code": "IN",
//                 "latitude": 28.6273928,
//                 "industry": "Information Technology"
//             },
//             {
//                 "city": "Bangalore",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "India",
//                 "longitude": 77.5912997,
//                 "account_name": "Microsoft Corporation",
//                 "country_code": "IN",
//                 "latitude": 12.9791198,
//                 "industry": "Information Technology"
//             },
//             {
//                 "city": "Bengaluru",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSooMAAT",
//                 "region": "India",
//                 "longitude": 77.5912997,
//                 "account_name": "Cisco Systems",
//                 "country_code": "IN",
//                 "latitude": 12.9791198,
//                 "industry": "Information Technology"
//             },
//             {
//                 "city": "Bangalore Rural",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSooMAAT",
//                 "region": "Europe",
//                 "longitude": 77.3361225,
//                 "account_name": "Cisco Systems",
//                 "country_code": "IN",
//                 "latitude": 13.0010872,
//                 "industry": "Information Technology"
//             },
//             {
//                 "city": "Bengaluru",
//                 "product": "Internet Access Service",
//                 "account_id": "0012000000BSooMAAT",
//                 "region": "Europe",
//                 "longitude": 77.5912997,
//                 "account_name": "Cisco Systems",
//                 "country_code": "IN",
//                 "latitude": 12.9791198,
//                 "industry": "Information Technology"
//             }
//         ]
//     },
//     "contract_expiry_data": {
//         "filters": {
//             "region": [
//                 "Americas"
//             ],
//             "product": [
//                 "Global IPVC"
//             ]
//         },
//         "heading": "These are the location where contract expiry_date is near",
//         "statement": "We provide unmanaged service in Pune, Mumbai and Kolhapur. However, we have capability to provide managed service at these location",
//         "locations": [
//             {
//                 "city": "Singapore",
//                 "product": "Global IPVC",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "Americas",
//                 "longitude": 88.3476023,
//                 "expiry_date": "2018-10-29",
//                 "country_code": "SG",
//                 "address": "Microsoft c/o Equinix 15 Pioneer Walk #03-03",
//                 "latitude": 22.5677459,
//                 "account_name": "Microsoft Corporation"
//             },
//             {
//                 "city": "Amsterdam",
//                 "product": "Global IPVC",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "Americas",
//                 "longitude": 88.3476023,
//                 "expiry_date": "2018-10-29",
//                 "country_code": "NL",
//                 "address": "Telecity Schepenbergweg 42  1105 AT Zuidoost",
//                 "latitude": 85.5677459,
//                 "account_name": "Microsoft Corporation"
//             },
//             {
//                 "city": "London",
//                 "product": "Global IPVC",
//                 "account_id": "0012000000BSom3AAD",
//                 "region": "Americas",
//                 "longitude": 58.3476023,
//                 "expiry_date": "2018-10-29",
//                 "country_code": "GB",
//                 "address": "227 Marsh Wall  London  Building: Suite A  5th Floor",
//                 "latitude": 12.5677459,
//                 "account_name": "Microsoft Corporation"
//             }
//         ]
//     },
//     "inventory_data": {
//         "filters": {
//             "product": [
//                 "Internet Access Service",
//                 "Global VPN"
//             ],
//             "region": [
//                 "Americas",
//                 "Europe",
//                 "APAC"
//             ]
//         },
//         "add_checkbox":["company_locations"],
//         "heading": "see the existing inventory with oracle.",
//         "statement": "We have sold Global VPN in Americas and Asia",
//         "locations": [
//             {
//                 "city": "Beijing",
//                 "product": "Global VPN",
//                 "country_code": "CN",
//                 "region": "Americas",
//                 "longitude": 116.391248,
//                 "total_mrc": -53953.86,
//                 "latitude": 39.9059631
//             },
//             {
//                 "city": "Helsinki",
//                 "product": "Global VPN",
//                 "country_code": "FI",
//                 "region": "Americas",
//                 "longitude": 24.9425683,
//                 "total_mrc": 6992.37,
//                 "latitude": 60.1674086
//             },
//             {
//                 "city": "Helsinki",
//                 "product": "Global VPN",
//                 "country_code": "FI",
//                 "region": "Europe",
//                 "longitude": 24.9425683,
//                 "total_mrc": 0.0,
//                 "latitude": 60.1674086
//             },
//             {
//                 "city": "Miami",
//                 "product": "Global VPN",
//                 "country_code": "US",
//                 "region": "Americas",
//                 "longitude": -80.1936589,
//                 "total_mrc": 1500.0,
//                 "latitude": 25.7742658
//             },
//             {
//                 "city": "Dubai",
//                 "product": "Global VPN",
//                 "country_code": "AE",
//                 "region": "Europe",
//                 "longitude": 55.1887608818332,
//                 "total_mrc": 115799.2,
//                 "latitude": 25.0750095
//             },
//             {
//                 "city": "Chennai",
//                 "product": "Internet Access Service",
//                 "country_code": "IN",
//                 "region": "Americas",
//                 "longitude": 80.2838331,
//                 "total_mrc": 0.0,
//                 "latitude": 13.0801721
//             },
//             {
//                 "city": "Delhi",
//                 "product": "Internet Access Service",
//                 "country_code": "IN",
//                 "region": "Americas",
//                 "longitude": 77.1716954,
//                 "total_mrc": 0.0,
//                 "latitude": 28.6273928
//             },
//             {
//                 "city": "Mumbai",
//                 "product": "Internet Access Service",
//                 "country_code": "IN",
//                 "region": "Americas",
//                 "longitude": 72.8353355,
//                 "total_mrc": 0.0,
//                 "latitude": 18.9387711
//             },
//             {
//                 "city": "Jaipur",
//                 "product": "Global VPN",
//                 "country_code": "IN",
//                 "region": "APAC",
//                 "longitude": 75.820349,
//                 "total_mrc": 191388.75,
//                 "latitude": 26.916194
//             },
//             {
//                 "city": "Muntinlupa",
//                 "product": "Global VPN",
//                 "country_code": "PH",
//                 "region": "APAC",
//                 "longitude": 121.0410436,
//                 "total_mrc": 2630.0,
//                 "latitude": 14.3940614
//             },
//             {
//                 "city": "Singapore",
//                 "product": "Global VPN",
//                 "country_code": "SG",
//                 "region": "APAC",
//                 "longitude": 103.8520359,
//                 "total_mrc": 6177.0,
//                 "latitude": 1.2904753
//             },
//             {
//                 "city": "Sydney",
//                 "product": "Global VPN",
//                 "country_code": "AU",
//                 "region": "APAC",
//                 "longitude": 151.2164539,
//                 "total_mrc": 6177.0,
//                 "latitude": -33.8548157
//             },
//             {
//                 "city": "Karachi",
//                 "product": "Global VPN",
//                 "country_code": "PK",
//                 "region": "Americas",
//                 "longitude": 67.1821931713384,
//                 "total_mrc": 4690.6,
//                 "latitude": 25.147872
//             },
//             {
//                 "city": "Singapore",
//                 "product": "Global VPN",
//                 "country_code": "SG",
//                 "region": "APAC",
//                 "longitude": 103.8520359,
//                 "total_mrc": 1333.0,
//                 "latitude": 1.2904753
//             },
//             {
//                 "city": "Sydney",
//                 "product": "Global VPN",
//                 "country_code": "AU",
//                 "region": "APAC",
//                 "longitude": 151.2164539,
//                 "total_mrc": 1333.0,
//                 "latitude": -33.8548157
//             },
//             {
//                 "city": "Karachi",
//                 "product": "Global VPN",
//                 "country_code": "PK",
//                 "region": "Europe",
//                 "longitude": 67.1821931713384,
//                 "total_mrc": 62982.3,
//                 "latitude": 25.147872
//             }
//         ]
//     },
//     "products_sold_data": [
//         {
//             "product": "Global VPN",
//             "region": "India",
//             "mrc": 45
//         },
//         {
//             "product": "Ethernet",
//             "region": "APAC",
//             "mrc": 13
//         },
//         {
//             "product": "IZO SDWAN",
//             "region": "India",
//             "mrc": 0.5
//         },
//         {
//             "product": "Cloud Storage",
//             "region": "Asia",
//             "mrc": 87
//         }
//     ]
// };
  relationshipData :any;
  relationshipHasData: boolean;
  relationshipDataTable: any;
  relationshipHeadArr: any[];
  pannelClass:any = [];
  relationshipInsightsArr: any[];
  mapData : any = {};
  shoeRelationpop:boolean = false;
  activeIndex = 0;

  constructor(private route: ActivatedRoute, private companyDetailsService : CompanyDetailsService,private common : CommonServiceService) {

  }

  ngOnInit() {

    this.commonHasData = true;
    this.setDefaultClasses();
    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }
   

    this.classAddRemovefun('segment', 'add');
    //get routing parameters
    this.route.params.subscribe((params: Params) => {
      if(params['id']){
        this.accId = params['id'];
        //send init
        this.companyDetailsService.sendInit({"query": "", "account_id": params['id'], "opportunity_flag": true, "opportunity_id": ""});

        this.opSubscription = this.companyDetailsService.getOpportunities().subscribe((msg: any)  => {
            this.commonHasData = false;
            this.resetAllValue();

            // to get opportunity data
            if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.opportunity_data)){

              // to get logo and company id
              if(!this.common.isEmpty(msg.opportunity_data.logo_path)){
                this.logo_path = msg.opportunity_data.logo_path;
                this.company_id = msg.opportunity_data.account_id
              } else {
                this.logoHasData = true;
              }

              // to get opportunities data list
              if(!this.common.isEmpty(msg.opportunity_data.opportunities_list)){
                this.opportunitiesArr = msg.opportunity_data.opportunities_list;
              } else {
                this.selectOppHasData = true;
              }

              // to get bid_category data
              if(!this.common.isEmpty(msg.opportunity_data.bid_category)){
                this.bid_category= msg.opportunity_data.bid_category;
              }
              // to get LOB Data
              if(!this.common.isEmpty(msg.opportunity_data.updated_lob)){
                this.product_lob = msg.opportunity_data.updated_lob;
              }
              // to get Region data
              if(!this.common.isEmpty(msg.opportunity_data.region)){
                this.region = msg.opportunity_data.region;
              }
              // to get Owner Name data
              if(!this.common.isEmpty(msg.opportunity_data.owner_name)){
                this.owner_name = msg.opportunity_data.owner_name;
              }
              // to get Total MRC data
              if(!this.common.isEmpty(msg.opportunity_data.total_mrc)){
                this.total_mrc= msg.opportunity_data.total_mrc;
              } else {
                this.total_mrc = 0;
              }
              // to get Stage Name data
              if(!this.common.isEmpty(msg.opportunity_data.stage_name)){
                this.stage_name = msg.opportunity_data.stage_name;
                setTimeout(() => {
                  this.setStepFinder(this.stage_name);
                }, 1000);
              } else {
                this.stepHasData = true;
              }
              // to get opportunity Id data
              if(!this.common.isEmpty(msg.opportunity_data.opportunity_id)){
                this.opportunity_id = msg.opportunity_data.opportunity_id;
              }
              // to get Insights data
              if(!this.common.isEmpty(msg.opportunity_data.insights)){
                this.insights_total_count = msg.opportunity_data.insights.total_count;
                this.insights_total_mrc = msg.opportunity_data.insights.total_mrc;
                this.insights_user_opportunities_count = msg.opportunity_data.insights.user_opportunities_count;
                this.insights_user_opportunities_mrc = msg.opportunity_data.insights.user_opportunities_mrc;
              } else {
                this.totaloppHasData = true;
              }
              // to get Recent News data
              if(!this.common.isEmpty(msg.opportunity_data.recent_news)
                && !this.common.isEmpty(msg.opportunity_data.recent_news.recent_development_data)
                && !this.common.isEmpty(msg.opportunity_data.recent_news.recent_development_data.company_data)){
                  this.allNewsData = msg.opportunity_data.recent_news.recent_development_data.company_data.data;
                  this.newslist =  msg.opportunity_data.recent_news.recent_development_data.company_data.widget_data;
              } else {
                this.newHasData = true;
              }
              // to get Chase data
              if(!this.common.isEmpty(msg.opportunity_data.chase_content)){
                this.chaseArr = msg.opportunity_data.chase_content
              } else {
                this.chaseoppHasData = true;
              }
              // to get Contracts data
              if(!this.common.isEmpty(msg.opportunity_data.contracts_renewal)){
                this.contractStatement = msg.opportunity_data.contracts_renewal.statement
                this.hotTipArr.push(this.contractStatement);
              } else {
                this.contractHasData = true;
              }
              // to get contacts data
              if(!this.common.isEmpty(msg.opportunity_data.contacts)){
                console.log(msg)
                // let excel_path = "samplepath.pdf"
                this.contactStatement = msg.opportunity_data.contacts.statement
                this.contacts_list = msg.opportunity_data.contacts.contacts_list;
                this.totalContacts = msg.opportunity_data.contacts.count;
                this.excel_link = msg.opportunity_data.contacts.excel_path;
                // console.log('dcswdcscfsdfsd',this.totalContacts)
              } else {
                this.contactsHasData = true;
              }
              // to get Revenue Analysis data
              if(!this.common.isEmpty(msg.opportunity_data.revenue_analysis)){
                this.total_revenue = msg.opportunity_data.revenue_analysis['Total Revenue'];
                this.createRevenueList(msg.opportunity_data.revenue_analysis);
              } else {
                this.revenueHasData = true;
              }
              // to get Intent chart data
              if (!this.common.isEmpty(msg.opportunity_data.blended_intent)) {
                this.intentChart = msg.opportunity_data.blended_intent;
                this.weeklyHasData = false;
              } else {
                this.weeklyHasData = true;
              }
              // to get products list data
              if (!this.common.isEmpty(msg.opportunity_data.product_names)) {
                this.products = msg.opportunity_data.product_names;
                this.productsHasData = false;
              } else {
                this.productsHasData = true;
              }
              // to get case_studies data
              if (!this.common.isEmpty(msg.opportunity_data.case_studies)) {
                console.log("case sudies", msg.opportunity_data.case_studies);

                this.case_studies = msg.opportunity_data.case_studies;
                this.casestudiesHasData = false;
              } else {
                this.casestudiesHasData = true;
              }
              // to get ICP data
              if (!this.common.isEmpty(msg.opportunity_data.predictive_data)) {
                this.icp_data = msg.opportunity_data.predictive_data;
                this.ICPHasData = false;
              } else {
                this.ICPHasData = true;
              }
              // to get ict_data data
              if (!this.common.isEmpty(msg.opportunity_data.ict_data) && !this.common.isEmpty(msg.opportunity_data.ict_data.statement)) {
                this.ict_data = msg.opportunity_data.ict_data;
                if(!this.common.isEmpty(msg.opportunity_data.ict_data.statement)){
                  this.hotTipArr.push(msg.opportunity_data.ict_data.statement);
                }
                if(!this.common.isEmpty(msg.opportunity_data.ict_data.statement_predictive)){
                  this.hotTipArr.push(msg.opportunity_data.ict_data.statement_predictive);
                }
                this.ICTHasData = false;
              } else {
                this.ICTHasData = true;
              }

              // to get contracts data
              if (!this.common.isEmpty(msg.opportunity_data.contracts_info)
              && (!this.common.isEmpty(msg.opportunity_data.contracts_info.iot_deployment) || !this.common.isEmpty(msg.opportunity_data.contracts_info.it_contracts) || !this.common.isEmpty(msg.opportunity_data.contracts_info.telecom_contracts) )) {
                this.contracts_info_data = msg.opportunity_data.contracts_info;
                this.createContractTable(this.contracts_info_data);
                this.contractsinfoHasData = false;
              } else {
                this.contractsinfoHasData = true;
              }

              // to get geo map data
              if (!this.common.isEmpty(msg.opportunity_data.relationship_analysis)
              && (!this.common.isEmpty(msg.opportunity_data.relationship_analysis.company_locations) 
                || !this.common.isEmpty(msg.opportunity_data.relationship_analysis.feasible_product_locations) 
                || !this.common.isEmpty(msg.opportunity_data.relationship_analysis.inventory_data)
                || !this.common.isEmpty(msg.opportunity_data.relationship_analysis.pop_info)
                || !this.common.isEmpty(msg.opportunity_data.relationship_analysis.similar_companies) )) {
                console.log('relationshipData',msg.opportunity_data.relationship_analysis);
                this.relationshipData = msg.opportunity_data.relationship_analysis
                this.relationshipDataTable = this.relationshipData.products_sold_data;
                this.initRelationshipData(this.relationshipData);
                this.relationshipHasData = false;
              } else {
                this.relationshipHasData = true;
              }

          }
        });
      }
    });
  }

  public showpop() {
    this.shoeRelationpop = !this.shoeRelationpop;
  }

  public initRelationshipData(object) {
    this.relationshipHeadArr = [];
    this.relationshipInsightsArr = [];
    for (const key in object) {
      if (object.hasOwnProperty(key)) {
        const element = object[key];
        let heading = element.heading
        if(heading != undefined){
          // console.log('type',key)
          let type = key;
          let head = heading;
          let insights = element.statement;
          this.relationshipInsightsArr.push(insights);
          this.relationshipHeadArr.push({'type':type,'heading': head,'insights': insights})
          this.pannelClass.push('ui styled fluid accordion custom-panel in');
        }
      }
    }
    this.pannelClass[this.activeIndex] = 'ui styled fluid accordion custom-panel activePanel in';
    this.initMapData(this.relationshipHeadArr[0].type,0);
  }

  public initMapData(type,i) {
    this.pannelClass[this.activeIndex] = 'ui styled fluid accordion custom-panel in';
    this.pannelClass[i] = 'ui styled fluid accordion custom-panel activePanel in';

    this.activeIndex = i;
    
    if(!this.common.isEmpty(type) &&  !this.common.isEmpty(this.relationshipData) && !this.common.isEmpty(this.relationshipData[type])) {
        this.mapData = {};
        this.mapData['data'] = this.relationshipData;
        this.mapData['key'] = type;
    }
  //  console.log('mapData',this.mapData);

  }



  public createContractTable(object){
    // console.log('contracts_info_data',object);
    for (const key in object) {
      if (object.hasOwnProperty(key)) {
        const keyValue = key;
        this.contractsKey.push(keyValue);
        this.contractHeadings[keyValue] = [];
        this.contractHeadings[keyValue] = this.createHeadings(object[key]);
        this.contractRows[keyValue] = [];
        this.contractRows[keyValue] = object[key];
      }
    }
    this.contractsKeySelected = this.contractsKey;
    // console.log('contractsLable',this.contractsKey, this.contractHeadings, this.contractRows );
  }
  // set selected contract
  selectContractNme(index: any) {

      if(!this.common.isEmpty(this.contracts_info_data) && !this.common.isEmpty(this.contracts_info_data[index])) {
          // for (const row in this.contracts_info_data[index]) {
              this.contractsKeySelected = [this.contractsKey[index]];
              this.expandanim(this.contracts_info_dataTag,'open');
          // }

      }
  }

  createContactData() {

  }

  createHeadings(data) {
    let headings = [];
    if(!this.common.isEmpty(data) && !this.common.isEmpty(data[0])){
      headings = Object.keys(data[0]);
    }
    return headings;
  }

  public sendDataReq(tag){
    tag.innerText = "Requesting...";
    tag.classList.add('loading')
    setTimeout(() => {
      tag.classList.remove('loading')
      tag.innerText = "Request Sent";
    }, 600);
  }



  public createRevenueList(object) {
    for (const key in object) {
      if (object.hasOwnProperty(key)) {
        if((key === "Total Revenue")){
          continue;
        }else{
          this.RevenueKeyArr.push(key);
          this.RevenueVallArr.push(object[key])
        }
      }
    }
  }

  public resetAllValue() {
    this.newHasData = false;
    this.commonHasData = false;
    this.logoHasData = false;
    this.selectOppHasData = false;
    this.productHasData = false;
    this.totaloppHasData = false;
    this.chaseoppHasData = false;
    this.contactsHasData = false;
    this.contractHasData = false;
    this.ICPHasData = false;
    this.analystHasData = false;
    this.convPointHasData = false;
    this.competitorsHasData = false;
    this.RevenueHasData = false;
    this.revenueHasData = false;
    this.stepHasData = false;
    this.showstep  = false;
    this.contractsinfoHasData = false;

    this.opportunitiesArr = [];
    this.stepArr = [];
    this.stepClassArr = [];
    this.stepClassObj = {};
    this.chaseArr = []
    this.contacts_list = [];
    this.revenue_analysis = [];
    this.RevenueKeyArr = [];
    this.RevenueVallArr = [];
    this.case_studies = [];

    this.stepArr = ['identified','qualified','shortlisted','proposal sent','verbal agreement'];
    this.stepClassArr = ['steps', 'steps-1', 'relative', 'Unidentied-step'];
    this.stepClassObj = {};
    this.setDefaultClasses();
    this.contractsKey = [];
    this.contractsKey = [];
    this.hotTipArr = [];
  }


  setDefaultClasses(){
    let cnt = 0;
    for (const step of this.stepArr) {
        this.stepClassObj[cnt] = ['steps', 'relative', 'Unidentied-step'];
        cnt ++;
    }
  }
  setStepFinder(stepname:string) {
    let index = this.stepArr.indexOf(stepname);
    if( index !== -1){
      // this.setStepStatus(stepname);
    } else { // dynamic step found
      this.stepArr.push(stepname);
    }
    // set all classes
    this.setStepStatus(stepname);

  }
  // check all classes of steps
  setStepStatus(stepname){
    let index = this.stepArr.indexOf(stepname);
    if( index !== -1){
      // match found so add active class
      this.stepClassObj[index] = ['steps', 'relative', 'Unidentied-step'];
      this.stepClassObj[index].push("active-step");
      // done class in all older steps
      for(let ind = index - 1; ind >= 0; ind--){
        this.stepClassObj[ind] = ['steps', 'relative', 'Unidentied-step'];
        this.stepClassObj[ind].push("identied-step");
      }
    }
  }



  selectOpp(value){
    this.companyDetailsService.sendInit({"query": "", "account_id": this.accId, "opportunity_flag": true, "opportunity_id": value});
  }

  public expandanim(expandtag, type) {


    this.setTypeExpand(expandtag, type);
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

  setTypeExpand(key , type) {

    switch (key) {
      case "contracts_info_dataTag":
          // this.selectContractNme
          if(type == "open") {
            // this.contractsKeySelected = this.contractsKey;
          } else {
            this.contractsKeySelected = this.contractsKey;
          }
        break;

      default:
        break;
    }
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
