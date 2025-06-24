import { Component, OnInit,SimpleChanges } from '@angular/core';
import { Router } from '@angular/router';
import {Subject, Subscription, } from"rxjs";
import { Input } from '@angular/core';
import { ViewChild, ElementRef } from '@angular/core';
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


declare var require: any;


@Component({
  selector: 'app-deep-dive',
  templateUrl: './deep-dive.component.html',
  styleUrls: ['./deep-dive.component.css'],
})
export class DeepDiveComponent implements OnInit {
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
  // title = 'Top 50 Accounts';
  accountName="";
  aa:boolean=false;

  showcompetitionAnalysisTemplate1 = false;
  searchText;
  
  showCompetitionAnalysisDataPopup1:IPopup;
  users = [];
  // users1 = [
  //   {
  //   "accountName":"JP Morgan",
  //   "hQ":"Americas",
  //   "industry":"BFSI",
  //   "industryGD":"Financial Markets",
  //   "latestRevenue": 128600,
  //   "americasRevenue": 0.78,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.14,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.08,
  //   "aPACRevenueScore": 1,
  //   "sumofRevenuesplit": 3,
  //   "revenueGeoSplitScore": 1,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2,
  //   "employeesSize": 278494,
  //   "employeesScore": 4,
  //   "noCountriesPresence": 52,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.73,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.11,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.09,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.03,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.01,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 5,
  //   "geoSplitScore": 1,
  //   "totalGeoSpreadScore": 2,
  //   "relevantICTSpend2022": 2112,
  //   "relevantICTSpend2023": 2280.96,
  //   "relevantICTSpend2024": 2474.84,
  //   "relevantICTSpend2025": 2697.57,
  //   "relevantICTSpend2026": 2959.24,
  //   "averageRelevantICTSpend": 2603.15,
  //   "americasPortionICTSpend": 0.78,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.14,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.08,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 3,
  //   "iCTSplitRegionWiseScore": 1,
  //   "cumulativeRelevantICTSpending": 6867.80,
  //   "relevantICTPercentileFY24": 0.97,
  //   "relevantICTPercentileRankingFY25": 0.97,
  //   "relevantICTPercentileRankingFY26": 0.97,
  //   "averageRelevantICTPercentileRanking": 0.97,
  //   "strengthICTSpendScore": 4,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.04,
  //   "referentialWalletShareScore": 4,
  //   "industryCAGR": 0.088,
  //   "industryCAGRScore": 3,
  //   "revenue": 28.74,
  //   "historicRevenueScore": 4,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Security, Network, UCC",
  //   "noProductssold": 8,
  //   "productsSoldDetails":"Global SIP Connect,MSS,NPL Lease,ILL,Ethernet,International IP,IPL Lease,VPN",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 2,
  //   "borderlessGrowth":"JPMC is doubling its original branch network commitment made in 2018 to 140 branches by 2025 throughout Washington D.C., Maryland and Virginia. As a part of this strategy, the company opened innovative branch in west baltimore to grow and scale local small businesses  (Sep22)\n\n-\tJPMorgan Chase has been doing business in Greater Baltimore since 2012 and currently has 16 branches in the region with 36 expected by 2025\n\nAdhering to the above strategy, the company launched a new regional headquarters in Washington D.C. (May22)\n\nIt also hired 300+ community-focused managers, home lending advisors and business consultants and opened\/revitalized 300+ community-style branches, including 10 new Community Center branches, to expand access to banking (Apr22) \n\nMoreover, to further expand global footprint, JPMC stretched commercial banking in South Korea (Oct21)\n\nThe Firm also launched a retail bank in the UK operating through JP Morgan Europe Limited and acquired Nutmeg Saving and Investment Limited, a UK-based online digital investment manager to expand the conduct of financial services in the country (Sep21)\n\nIn 2020-21, JPMC spent ~USD 5 Bn on acquisitions, which increased incremental investment expenses by ~USD 700 Mn in 2022. Most recently, the firm planned to acquire Global Shares, a cloud-based provider of share plan management software to better deliver JPMCs wealth management products (Mar22)",
  //   "enhanceProductivityEfficiency":"With a plan to retain existing workforce and hire new talented employees, the company also focusses on integrating acquired entities workforce into its own\n\nMoreover, some employees (approximately 40%) work under a hybrid model. Increased flexibility and hybrid working arrangements will vary by job type. The company provides these types of arrangements where they are appropriate and for those who want them",
  //   "deliverCustomerExperienceProductInnovation":"The companys one of the primary goals is to deepen customer relationships by improving experiences. The company is delivering new products and features to customers more quickly (in many cases, half the time it took a year ago) with the flexibility to continuously release new features. The company plans to add new digital features to its products and these productivity gains are meaningful to the companys customers and business\n\nThe company also lacks LiveChat\/Chatbot feature on its website and has places an on-call wait-time of ~7 minutes for which the company might need customer support assistance",
  //   "managingRisks":"JP Morgan Chase being a worldwide big bank is on the target of hackers. The company warned its customers in Montana that a technical glitch may have presented their personal data to other customers (Aug21)\n\n-\tThe malfunction allowed users of the website chase.com or the Chase Mobile app to view the banking information of other customers whose personal details were similar for nearly two months \n\n-\tData that may have been compromised included customers' names, account numbers, account balances, and details of their transactions",
  //   "buildAgility":"IT Budget: JPMC had allocated USD 14 Bn for IT budget in 2021 focusing on hybrid cloud infrastructure, digital products and services, predictive analytics, data security, software development and roughly 6,000 apps\n\n- The IT budget for 2023 is anticipated to only increase, stated Lori Beer, Global CIO, JPMC\n\nBlockchain: Decentralized finance and blockchain are new technologies that can be deployed in both public and private model\n\n- JPMC is at the forefront of this innovation and uses a blockchain network called Liink to enable banks to share complex information, and also uses a blockchain to move tokenized US dollar deposits with JPM Coin\n\nThe company also leverages AWS for running various applications. The company has leveraged AWS Lake Formation to support its multiple lines of business in order to maximize data reuse and to ensure data governance. JPMorgan Chase created a Data Mesh internally called a Federated Data Lake where multiple teams and applications use different AWS accounts (Producer) to onboard data, which is registered to AWS Glue Catalog and access entitled AWS Lake Formation in a central account (Governor)",
  //   "pOVScore": 4,
  //   "firmographicsScore": 2.40,
  //   "iCTSpend": 3.2,
  //   "billingRelationship": 3.40,
  //   "intent": 2,
  //   "pastPerformance": 2.90,
  //   "futurePotential": 3.06,
  //   "accountPotentialityScore": 3.15 ,
  //   "businessPotentiality":"Excellent Prospect"
  //   },
  //   {
  //   "accountName":"Wells Fargo & Company",
  //   "hQ":"Americas",
  //   "industry":"BFSI",
  //   "industryGD":"Retail Banking",
  //   "latestRevenue": 82859,
  //   "americasRevenue": 0.33,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue": 0.29,
  //   "eMEARevenueScore": 2,
  //   "aPACRevenue": 0.38,
  //   "aPACRevenueScore": 2,
  //   "sumofRevenuesplit": 6,
  //   "revenueGeoSplitScore": 4,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 3.5,
  //   "employeesSize": 243674,
  //   "employeesScore": 3,
  //   "noCountriesPresence": 15,
  //   "countriesScore": 1,
  //   "americaspresenceTotalPresence": 0.33,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.23,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.355,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.04,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.023,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 8,
  //  "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 2.5,
  //   "relevantICTSpend2022": 487,
  //   "relevantICTSpend2023": 535.213,
  //   "relevantICTSpend2024": 591.94,
  //   "relevantICTSpend2025": 657.65,
  //   "relevantICTSpend2026": 735.25,
  //   "averageRelevantICTSpend": 630.01,
  //   "americasPortionICTSpend": 0.33,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend": 0.29,
  //   "eMEAPortionICTSpendScore": 2,
  //   "aPACPortionICTSpend": 0.38,
  //   "aPACPortionICTSpendScore": 2,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 6,
  //   "iCTSplitRegionWiseScore": 4,
  //   "cumulativeRelevantICTSpending": 1614.15,
  //   "relevantICTPercentileFY24": 0.46,
  //   "relevantICTPercentileRankingFY25": 0.51,
  //   "relevantICTPercentileRankingFY26": 0.51,
  //   "averageRelevantICTPercentileRanking": 0.49,
  //   "strengthICTSpendScore": 2,
  //   "referentialWalletShare": 0.003,
  //   "referentialWalletPercentileRanking": 0.55,
  //   "referentialWalletShareScore": 2,
  //   "industryCAGR": 0.108,
  //   "industryCAGRScore": 4,
  //   "revenue": 23.02,
  //   "historicRevenueScore": 4,
  //   "noPortfoliosSold": 2,
  //   "portfolioSoldScore": 2,
  //   "portfolioSoldDetails":"Network, UCC",
  //   "noProductssold": 7,
  //   "productsSoldDetails":"Ethernet,International IP,IPL Lease,VPN,ILL,Global SIP Connect, NPL Lease",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 3,
  //   "borderlessGrowth":"The bank has a specific focus on the India center to enhance the bank's delivery capabilities in driving process excellence, innovation, automation, AI, and digital capabilities. The organization plans to pivot being more agile with a higher degree of cloud adoption and higher input of knowledge-based tools and digital analytics has progressed seamlessly\n\nWells Fargos Indian division has renewed its lease for two commercial buildings in Bangalore which houses its technology backend offices, till June 2032 totaling over 8.47 lakh sq. ft. in the largest office lease transaction in the country so far in 2022",
  //   "enhanceProductivityEfficiency":"The bank planned to allow some flexibility for corporate, technology, operations and call-center employees, although arrangements will vary by job type\n\nCorporate employees are expected to spend a minimum of three days a week in the office, while the majority of technology workers will be given more options to work remotely, according to the plan. Operations and call-center workers are asked to return on a rotational basis, while branch workers will stay at their workplaces, which have largely stayed open during the coronavirus outbreak",
  //   "deliverCustomerExperienceProductInnovation":"Some of the common CX related challenges faced by the company's customer base are:'tAverage wait time of 33 Mins 'Absence of Chatbot",
  //   "managingRisks":null,
  //   "buildAgility":"Wells Fargo formed a new digital infrastructure strategy, selecting Microsoft Azure as its primary public cloud provider and Google Cloud to provide additional business-critical public cloud services. Under this partnership, Wells Fargo leverages the Microsoft Azure platform to create innovative solutions across its functions, while Google Cloud helps drive advanced workloads as well as complex AI and data solutions, allowing the company to quickly deliver personalized experiences for its customers and clients\n\nIn addition to this, Wells Fargo has invested in adopting Blockchain technology for its transactions. The company in partnership with HSBC uses its blockchain forex (FX) settlement solution. Under this partnership, Wells Fargo uses HSBCs FX Everywhere platform for interbank FX transactions",
  //   "pOVScore": 3.5,
  //   "firmographicsScore": 3,
  //   "iCTSpend": 2.8,
  //   "billingRelationship": 3.2,
  //   "intent": 3,
  //   "pastPerformance": 3.1,
  //   "futurePotential": 3.1,
  //   "accountPotentialityScore": 3.1,
  //   "businessPotentiality":"Excellent Prospect"
  //   },
  //   {
  //   "accountName":"APPLE",
  //   "hQ":"Americas",
  //   "industry":"IT\/ITeS",
  //   "industryGD":"Hardware",
  //   "latestRevenue": 394328,
  //   "americasRevenue": 0.30,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue": 0.25,
  //   "eMEARevenueScore": 2,
  //   "aPACRevenue": 0.33,
  //   "aPACRevenueScore": 2,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 6,
  //   "revenueGeoSplitScore": 4,
  //   "revenueScore": 4,
  //   "finalRevenueScore": 4,
  //   "employeesSize": 164000,
  //   "employeesScore": 3,
  //   "noCountriesPresence": 25,
  //   "countriesScore": 1,
  //   "americaspresenceTotalPresence": 0.59,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.21,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.18,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.01,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 7,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 2.5,
  //   "relevantICTSpend2022": 3253,
  //   "relevantICTSpend2023": 3496.97,
  //   "relevantICTSpend2024": 3776.73,
  //   "relevantICTSpend2025": 4101.53,
  //   "relevantICTSpend2026": 4482.97,
  //   "averageRelevantICTSpend": 3964.55,
  //   "americasPortionICTSpend": 0.30,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend": 0.25,
  //   "eMEAPortionICTSpendScore": 2,
  //   "aPACPortionICTSpend": 0.33,
  //   "aPACPortionICTSpendScore": 2,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 6,
  //   "iCTSplitRegionWiseScore": 4,
  //   "cumulativeRelevantICTSpending": 10526.708,
  //   "relevantICTPercentileFY24": 1,
  //   "relevantICTPercentileRankingFY25": 1,
  //   "relevantICTPercentileRankingFY26": 1,
  //   "averageRelevantICTPercentileRanking": 1,
  //   "strengthICTSpendScore": 4,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.02,
  //   "referentialWalletShareScore": 4,
  //   "industryCAGR": 0.083,
  //   "industryCAGRScore": 3,
  //   "revenue": 19.87,
  //   "historicRevenueScore": 4,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Cloud, Network, UCC",
  //   "noProductssold": 8,
  //   "productsSoldDetails":"ILL,Ethernet,IPL Lease,NPL Lease,Global SIP Connect,Colo - INTL,International IP,VPN",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 10,
  //   "ageScore": 2,
  //   "intentScore": 3,
  //   "borderlessGrowth":"Apple set to launch its own physical stores in India this year, and has started hiring employees for retail stores at \"various locations\" in the country in Jan'23.\nApple plans to expand its presence in Ireland by establishing a new office building on its campus in Cork. The new building is expected to accommodate 1,300 employees, including new and existing employees (May 2022)\no The Construction at the site is expected to commence later in 2022 and be completed by 2025\nApple has been focusing on strengthening its geographical presence by establishing new retail outlets and offices across various countries such as Ireland, UAE, China, India, Germany, Turkey and the US. Further, it is looking to diversify its manufacturing activities outside of China, and reportedly focusing on Southeast-Asian manufacturing hubs such as India and Vietnam\nExpanded its presence in the UAE by doubling the capacity of its retail space, in Yas Mall, Abu Dhabi, and by opening its fourth retail destination outlet in Al Maryah Island (Feb 2022)\nAcquired AI Music, a London-based AI startup, that leverages AI to generate tailor-made music, offering a personalized experience to its users (Mar 2022)\nAcquired a UK based credit bureau, Credit Kudos, which leverages open banking data to enable tech-driven credit assessment. The acquisition could enable Apple to expand its credit services, such as credit cards and BNPL, beyond the US market (Mar 2022)",
  //   "enhanceProductivityEfficiency":"Initiated hiring employees for its exclusive retail stores, that it plans to establish in Delhi and Mumbai, India",
  //   "deliverCustomerExperienceProductInnovation":"Apple, Google and Mozilla collaborated together to improve browsing experience on the internet in Dec'22. \nThe company partnered with Goldman Sachs to launch a new savings account offering for Apple Card. It announced a new account for Apple Card to allow users to save and grow their rewards in a Savings account from Goldman Sachs (Oct'22)\nIt announced its plans to offer customers tools and know-how to repair and service their MacBook laptops at home (Aug'22)",
  //   "managingRisks":"Apple is previewing a groundbreaking security capability that offers specialized additional protection to users who may be at risk of highly targeted cyberattacks from private companies developing state-sponsored mercenary spyware. Apple is also providing details of its $10 million grant to bolster research exposing such threats. So, it introduced a lockdown feature to prevent spyware from accessing Apple devices.\nApple will continue to strengthen Lockdown Mode and add new protections to it over time. To invite feedback and collaboration from the security research community, Apple has also established a new category within the Apple Security Bounty program to reward researchers who find Lockdown Mode bypasses and help improve its protections.",
  //   "buildAgility":"In October 2022, the company partnered with Mercedes-Benz AG, to provide spatial audio to drivers worldwide. As part of the agreement, Apple Musics Spatial Audio with support for Dolby Atmos is expected to be available as a native experience in Mercedes-Benz vehicles. Through the partnership, Apple could provide new music experiences to customers worldwide. The partnership could help the company to bring wholly immersive music to subscribers across the world. In May 2022, Apple entered into a partnership with SAP SE to expand partnerships across the digital supply chain. This partnership would help in four areas supply chain resilience, sustainability, business process transformation, and no-code application development. In January 2022, the company collaborated with CITYROW Interactive LLC to take their workouts and wellness to the next level. Under this deal, Apple would integrate Apple Watch with CITYROW GO Max Rower to track real-time fitness and progress metrics.",
  //   "pOVScore": 3.5,
  //   "firmographicsScore": 3.2,
  //   "iCTSpend": 3.80,
  //   "billingRelationship": 3.00,
  //   "intent": 3,
  //   "pastPerformance": 3.15,
  //   "futurePotential": 3.46,
  //   "accountPotentialityScore": 3.35,
  //   "businessPotentiality":"Excellent Prospect"
  //   },
  //   {
  //   "accountName":"Morgan Stanley",
  //   "hQ":"Americas",
  //   "industry":"BFSI",
  //   "industryGD":"Financial Markets",
  //   "latestRevenue": 65936,
  //   "americasRevenue": 0.25,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue": 0.13,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.12,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2.5,
  //   "employeesSize": 78000,
  //   "employeesScore": 2,
  //   "noCountriesPresence": 37,
  //   "countriesScore": 2,
  //   "americaspresenceTotalPresence": 0.43,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.2,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.23,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.06,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.07,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 7,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 3,
  //   "relevantICTSpend2022": 541,
  //   "relevantICTSpend2023": 584.28,
  //   "relevantICTSpend2024": 633.94,
  //   "relevantICTSpend2025": 690.99,
  //   "relevantICTSpend2026": 758.02,
  //   "averageRelevantICTSpend": 666.81,
  //   "americasPortionICTSpend": 0.25,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend": 0.13,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.12,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 1759.22,
  //   "relevantICTPercentileFY24": 0.55,
  //   "relevantICTPercentileRankingFY25": 0.55,
  //   "relevantICTPercentileRankingFY26": 0.55,
  //   "averageRelevantICTPercentileRanking": 0.55,
  //   "strengthICTSpendScore": 3,
  //   "referentialWalletShare": 0.002,
  //   "referentialWalletPercentileRanking": 0.46,
  //   "referentialWalletShareScore": 3,
  //   "industryCAGR": 0.088,
  //   "industryCAGRScore": 3,
  //   "revenue": 19.79,
  //   "historicRevenueScore": 4,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Cloud, Network, UCC",
  //   "noProductssold": 8,
  //   "productsSoldDetails":"Colo - INTL,ILL,Ethernet,IPL Lease,NPL Lease,VPN,Global SIP Connect,International IP",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 1,
  //   "borderlessGrowth":"The company announced its plans for a new office in Athens, Greece (Nov'22)\nThe company acquired the technological assets of Blooom (Dec'22)\nMorgan Stanley procured 335,000 sq ft of office space in Oberoi Commerz III commercial tower in Mumbai, India for 9.5 years. This is in addition to the 1.1 million sq ft of office space in the same tower procured by it in July 2020 (Mar 2022)\no The tower is under construction and is expected to be completed by the end of the first quarter of 2023, following which the bank plans to move into the office by early 2024\nMorgan Stanley acquired American Financial Systems (AFS), an executive benefit plan services provider, to combine AFS solutions with its workplace offerings, thereby providing an end-to-end integrated suite of solutions to its clients (Jun 2022)\no With this, Morgan Stanley aims to help its clients manage their deferred cash offerings\nAcquired a controlling stake in SpendMend, a recovery audit firm, from Sheridan Capital Partners, a healthcare private equity firm, in a bid to strengthen its play in the cost containment segment within the healthcare sector and enable hospitals to optimize their cost (Mar 2022)\no The bank plans to continue partnering with healthcare businesses engaged in outsourced services, in a bid to enhance operational efficiencies\nAcquired Cook Street Consulting, a US-based institutional retirement consulting firm, to further strengthen its institutional consulting business (Feb 2022)",
  //   "enhanceProductivityEfficiency":"Morgan Stanley has cut approximately 2% of jobs from its operations across the globe and is set to slash headcounts worldwide in the next few weeks amid a slow growth in its dealmaking business in the light of increasing inflation and an economic slump (Dec'22)\n",
  //   "deliverCustomerExperienceProductInnovation":"Morgan Stanley partnered with Carver Edison, a US-based fintech player, to incorporate the latters application programming interface within its platform, to enable its clients to access the latest technology, thereby simplifying and streamlining the administrative tasks required to manage employee stock purchase plans (Jul 2022)",
  //   "managingRisks":"Morgan Stanley agreed to a settlement figure of $60 million to resolve a data breach lawsuit. The company was subject to a class-action suit following two data exposure incidents involving approximately 15 million current and former clients (Jun'22)",
  //   "buildAgility":"Established a strategic cloud partnership with Microsoft till Jun'24 in a bid to accelerate the modernization of its IT environment and improve operational efficiency\no The partnership will enable the migration of Morgan Stanleys workload to Microsofts Azure cloud platform to improvise its technology environment\no Further, it aims to improve its workplace environment by leveraging Microsoft 365 and other collaboration tools\no Moreover, it also plans to support its developers by offering them cloud-native solutions to enable faster implementations of apps\nMorgan Stanley has rolled out a project in the current year to move to SD-WAN across the Americas, Europe, and then in the APAC region including India across more than 100-110 sites.",
  //   "pOVScore": 3,
  //   "firmographicsScore": 2.6,
  //   "iCTSpend": 2.80,
  //   "billingRelationship": 3.40,
  //   "intent": 1,
  //   "pastPerformance": 3,
  //   "futurePotential": 2.26,
  //   "accountPotentialityScore": 2.85,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Boeing Company",
  //   "hQ":"Americas",
  //   "industry":"Automobile and Manufacturing",
  //   "industryGD":"Manufacturing - Aerospace and Defense",
  //   "latestRevenue": 62286,
  //   "americasRevenue": 0.58,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.22,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.12,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 3,
  //   "revenueGeoSplitScore": 1,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2,
  //   "employeesSize": 142000,
  //   "employeesScore": 3,
  //   "noCountriesPresence": 47,
  //   "countriesScore": 2,
  //   "americaspresenceTotalPresence": 0.61,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.18,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.07,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.01,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.10,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 6,
  //   "geoSplitScore": 2,
  //   "totalGeoSpreadScore": 2,
  //   "relevantICTSpend2022": 1181,
  //   "relevantICTSpend2023": 1250.67,
  //   "relevantICTSpend2024": 1328.22,
  //   "relevantICTSpend2025": 1418.54,
  //   "relevantICTSpend2026": 1523.51,
  //   "averageRelevantICTSpend": 1380.23,
  //   "americasPortionICTSpend": 0.58,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.22,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.12,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 3,
  //   "iCTSplitRegionWiseScore": 1,
  //   "cumulativeRelevantICTSpending": 3759.90,
  //   "relevantICTPercentileFY24": 0.85,
  //   "relevantICTPercentileRankingFY25": 0.85,
  //   "relevantICTPercentileRankingFY26": 0.85,
  //   "averageRelevantICTPercentileRanking": 0.81,
  //   "strengthICTSpendScore": 4,
  //   "referentialWalletShare": 0.003,
  //   "referentialWalletPercentileRanking": 0.97,
  //   "referentialWalletShareScore": 4,
  //   "industryCAGR": 0.066,
  //   "industryCAGRScore": 1,
  //   "revenue": 16.90,
  //   "historicRevenueScore": 4,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Security, Network, UCC",
  //   "noProductssold": 5,
  //   "productsSoldDetails":"ILL,MSS,Ethernet,International IP,VPN",
  //   "productsSoldScore": 2,
  //   "ageRelationship": 11,
  //   "ageScore": 3,
  //   "intentScore": 2,
  //   "borderlessGrowth":"The company considers partnerships with industries and government of various countries to sustain the demand for its aircraft offerings\n\n-\tBoeing and Air India formed an agreement for the latter to use Boeing's fuel-efficient airplanes to expand Air India s future fleet with plans to invest in 190 737 MAX, 20 787 Dreamliner and 10 777X airplanes (Feb23)\n\n-\tBoeing signed a Memorandum of Understanding (MOU) with Indonesian aircraft company PT Dirgantara Indonesia (PTDI) to explore teaming opportunities in manufacturing, support and maintenance of defense products and training (Nov22)\n\nBoeing is also investing in advancing its manufacturing and distribution facilities to enhance its products and expand capacity\n\n-\tOpened distribution center in Germany, expanding capacity to meet growing demand across Europe for specialized materials and chemicals. The facility will serve a broad customer base, including commercial airlines, business and general aviation, original equipment manufacturers and their subcontractors in the commercial and defense sectors (Oct22)\n\n-\tInvested USD 5 million to expand and fund an advanced manufacturing facility, accelerate workforce development programs, and grow the regions talent pipeline and technical and manufacturing abilities (Aug22)\n\n-\tThe company also planned to launch a new Boeing Research and Technology (BR&T) center to focus on sustainability and support a newly expanded cooperation agreement with Japan's Ministry of Economy, Trade and industry (METI) (Aug22)",
  //   "enhanceProductivityEfficiency":"Boeing reportedly plans to incorporate 10,000 new employees in 2023, roughly half the number hired in 2022. The company's workforce rose by 10% in 2022 with 23,000 new employees who were brought on board to compensate for attrition, layoffs, and the retirement of thousands of workers\n\nMoreover, Boeing has inked a partnership deal with augmented reality (AR) firm Red 6 to develop an advanced training technology for fighter pilot trainees. According to the agreement, Red 6 will integrate its Airborne Tactical Augmented Reality System (ATARS) into two Boeing-manufactured next-generation aircraft, the T-7 and F-15EX. The system allows pilots to interact with unmanned aircraft, threats, and targets in real-time, high-speed environments while training in their actual jets (Sep22)",
  //   "deliverCustomerExperienceProductInnovation":"The Boeing Company witnesses certain CX-related challenges:\n-\tAbsence of Chatbot\/LiveChat feature on website\n-\tOn call wait-time of ~5 minutes",
  //   "managingRisks":"Jeppesen, a Boeing subsidiary, was affected by an aviation cyber incident where receipt and processing of notice to air missions, which informs pilots and airlines about potential hazards during flights were affected. The company however, successfully completed a full restoration after the incident with products and services working as usual and providing accurate data",
  //   "buildAgility":"With an aim to strengthen commercial air travel safety, Boeing is focusing on expanding its advanced data analytics capabilities. The company partnered with Aireon, a provider of space-based automatic dependent surveillance-broadcast (ADS-B) services, to adopt its flight data stream and added this to their data analytics ecosystem to help predict and prevent safety risks, while identifying other opportunities to strengthen our Safety Management System (Jun22)\n\nIn 2022, Boeing launched an integrated approach to all digital efforts to support its next suite of products within a digital ecosystem. This digital environment will provide connectivity for data-driven decision making from design and production to manufacturing and services\n\nIn doing this, Boeing is developing new ways to share data through a digital thread that will integrate products, customers and suppliers. Company recently extended its collaborations with Microsoft and Google to update its technology infrastructure by adding Cloud and AI capabilities (Apr22)\n\nThe company  also planned to migrate its applications from on-premises data centers to AWS and build a technology foundation that will improve engineering and manufacturing processes",
  //   "pOVScore": 3,
  //   "firmographicsScore": 2.2,
  //   "iCTSpend": 2.80,
  //   "billingRelationship": 2.80,
  //   "intent": 2,
  //   "pastPerformance": 2.5,
  //   "futurePotential": 2.6,
  //   "accountPotentialityScore": 2.65 ,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"VISA INTERNATIONAL SERVICE ASSOCIATION",
  //   "hQ":"Americas",
  //   "industry":"BFSI",
  //   "industryGD":"Retail Banking",
  //   "latestRevenue": 29310,
  //   "americasRevenue": 0.46,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue":null,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue":null,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue": 0.54,
  //   "sumofRevenuesplit": 3,
  //   "revenueGeoSplitScore": 1,
  //   "revenueScore": 2,
  //   "finalRevenueScore": 1.5,
  //   "employeesSize": 21500,
  //   "employeesScore": 1,
  //   "noCountriesPresence": 37,
  //   "countriesScore": 2,
  //   "americaspresenceTotalPresence": 0.46,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.2,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.26,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.05,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.03,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 7,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 3,
  //   "relevantICTSpend2022": 492,
  //   "relevantICTSpend2023": 540.70,
  //   "relevantICTSpend2024": 598.02,
  //   "relevantICTSpend2025": 664.40,
  //   "relevantICTSpend2026": 742.80,
  //   "averageRelevantICTSpend": 636.48,
  //   "americasPortionICTSpend": 0.46,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend":null,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend":null,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend": 0.54,
  //   "sumICTsplit": 3,
  //   "iCTSplitRegionWiseScore": 1,
  //   "cumulativeRelevantICTSpending": 1630.73,
  //   "relevantICTPercentileFY24": 0.48,
  //   "relevantICTPercentileRankingFY25": 0.52,
  //   "relevantICTPercentileRankingFY26": 0.52,
  //   "averageRelevantICTPercentileRanking": 0.51,
  //   "strengthICTSpendScore": 3,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.52,
  //   "referentialWalletShareScore": 2,
  //   "industryCAGR": 0.108,
  //   "industryCAGRScore": 4,
  //   "revenue": 16.54,
  //   "historicRevenueScore": 4,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Security, Network, UCC",
  //   "noProductssold": 9,
  //   "productsSoldDetails":"MSS,ILL,Ethernet,VPN,Global SIP Connect,International IP,Microsoft Cloud Solution,IZO WAN,NPL Lease",
  //   "productsSoldScore": 4,
  //   "ageRelationship": 13,
  //   "ageScore": 3,
  //   "intentScore": 2,
  //   "borderlessGrowth":"Visa announced the establishment of local business operations in the Democratic Republic of Congo (DRC) (Aug'22)\nThe company announced its plans to open a state-of-the-art Innovation Center in Riyadh, Saudi Arabia. (Oct'22)\nPlans to invest US$1 billion in its business across Africa (Dec'22)\nThe company acquired Tink, an open banking platform for more than US$2 billion (Mar'22)\n",
  //   "enhanceProductivityEfficiency":null,
  //   "deliverCustomerExperienceProductInnovation":"The company entered into a strategic partnership with VNPAY to enhance the digital payments experience in Vietnam. (Feb'22)\nThe company collaborated with Crypto.com and BC Card to provide innovative digital financial experiences to customers (Mar'22)\nVisa and PopID announced a partnership to collaborate on launching facial verification payment acceptance in the Middle East region (Apr'22)",
  //   "managingRisks":null,
  //   "buildAgility":"Visa Inc. is betting on the cloud in a move it says will make the process of enabling card payments easier for small businesses. The company is broadly launching a platform that moves the brains of payment-processing software to the cloud, Visa V, -1.01%. Visa is piloting a platform called the Visa Acceptance Cloud (VAC), which lets payment service providers embed transaction software into digital devices beyond standard payment terminals (Jan'22) \n",
  //   "pOVScore": 3,
  //   "firmographicsScore": 2,
  //   "iCTSpend": 2.40,
  //   "billingRelationship": 3.6,
  //   "intent": 2,
  //   "pastPerformance": 2.8,
  //   "futurePotential": 2.46,
  //   "accountPotentialityScore": 2.7,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"BARCLAYS",
  //   "hQ":"UKI",
  //   "industry":"BFSI",
  //   "industryGD":"Financial Markets",
  //   "latestRevenue": 38047,
  //   "americasRevenue": 0.15,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.62,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.05,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 3,
  //   "revenueGeoSplitScore": 1,
  //   "revenueScore": 2,
  //   "finalRevenueScore": 1.5,
  //   "employeesSize": 81600,
  //   "employeesScore": 2,
  //   "noCountriesPresence": 67,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.23,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.69,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.04,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.00,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.01,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 6,
  //   "geoSplitScore": 2,
  //   "totalGeoSpreadScore": 2.5,
  //   "relevantICTSpend2022": 429,
  //   "relevantICTSpend2023": 463.32,
  //   "relevantICTSpend2024": 502.70,
  //   "relevantICTSpend2025": 547.94,
  //   "relevantICTSpend2026": 601.09,
  //   "averageRelevantICTSpend": 528.76,
  //   "americasPortionICTSpend": 0.15,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.62,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.05,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 3,
  //   "iCTSplitRegionWiseScore": 1,
  //   "cumulativeRelevantICTSpending": 1395.02,
  //   "relevantICTPercentileFY24": 0.45,
  //   "relevantICTPercentileRankingFY25": 0.45,
  //   "relevantICTPercentileRankingFY26": 0.45,
  //   "averageRelevantICTPercentileRanking": 0.45,
  //   "strengthICTSpendScore": 2,
  //   "referentialWalletShare": 0.003,
  //   "referentialWalletPercentileRanking": 0.59,
  //   "referentialWalletShareScore": 2,
  //   "industryCAGR": 0.088,
  //   "industryCAGRScore": 3,
  //   "revenue": 10.17,
  //   "historicRevenueScore": 4,
  //   "noPortfoliosSold": 2,
  //   "portfolioSoldScore": 2,
  //   "portfolioSoldDetails":"Cloud, Network",
  //   "noProductssold": 8,
  //   "productsSoldDetails":"ILL,Colo - INTL,IDC- Hosting,VPN,International IP,Ethernet,IPL Lease,IZO Private Connect",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 5,
  //   "ageScore": 1,
  //   "intentScore": 1,
  //   "borderlessGrowth":"Barclays acquired Kensington Mortgage Company, one of the UKs top mortgage lenders, with 25 years of experience and around 600 staff. The acquisitions aims to reinforce Barclays commitment to the UK residential mortgage market and presents an exciting opportunity to broaden its product range and capabilities (Aug22)\n\nBesides this acquisition, Barclays signed an off-plan lease for a new, larger office space in Paris. The agreement, for a 12-year period, will see the bank move its French headquarters to 52 Avenue Hoche in the 8th arrondissement. The building is owned by an institutional investor advised by J.P. Morgan Global Alternatives, and will be fully renovated with Barclays expected to take possession of the space in 2024 (Jul22)\n\nThis was an addition to its newly opened campus in Tradeston, Glasgow that houses Technology, Operations, and Functions Teams, bringing new high-value roles to the city which is on track to have around 5,000 employees on campus by 2023 (Oct21)\n\nMoreover, the companys Indian unit, Barclays Bank PLC India invested over INR 3,000 crore in the Bank by its Head Office to accelerate its growth ambitions in India. With this infusion, the Banks total invested capital in the country will increase to over INR 8,300 crore (Aug21)\n\n-\tThe expansion in Tier 1 capital reinforces Barclays commitment to India, and will enable further growth of the Banks Corporate & Investment Banking and Private Clients businesses",
  //   "enhanceProductivityEfficiency":"Barclays increased its workforce from 81,600 employees in 2021 to 87,400 employees in 2022 and is planning to further increase its workforce in 2023\n\nMoreover, the company also embedded hybrid working, with colleagues spending a mix of time between Barclays' sites and at home. The company provided its employees with the collaboration tools and technology to succeed in a hybrid environment simultaneously continuing to develop and optimise its workspaces",
  //   "deliverCustomerExperienceProductInnovation":"Serving multiple regions, Barclays has different websites for different regions. Some of these websites lack certain features that could impact Barclays customer base\n\n-\tAbsence of Chatbot\/LiveChat feature\n\n-\tNo call-back facility for certain branches (For instance Barclays UK)\n\n-\tAverage on-call wait-time of ~3minutes\n\nBesides, the company continuously strives to enhance CX for its customers. The company leverages solutions such as voice biometrics and personalized CX. It also leverages Salesforce DMP to enable capturing, unifying, and activating its customer data across multiple channels in a single platform\n\nThese factors become more prominent as the company plans to expand its operations by introducing new applications\/platforms",
  //   "managingRisks":"Barclays was hacked by using a Monzo account and a payments initiation service provider (PISP). PISPs are a newer concept, introduced by the revised European Payment Services Directive (PSD2), and give retail customers the ability to pay companies directly from their bank account instead of using a debit or credit card. The attack included cyber thieves convincing victims to share passcodes\/Pinsentry codes as is done to defraud customers through (Oct21)",
  //   "buildAgility":"To deliver a more personalised digital experience, reduce cost and create additional capacity to support more of its customers, Barclays is continuing to invest in its digital capabilities, upgrading its systems, moving to cloud technology, and implementing automation of manual processes (As per 2022 Annual Filings)\n\nOwing to this, the bank signed a strategic cloud partnership, in which the HPE GreenLake edge-to-cloud platform will be integral to Barclays hybrid multi-cloud strategy and digital transformation across Barclays global businesses. The automated and open cloud platform will host workloads and support the bank in delivering an enhanced personalized banking experience for its customers (Dec21)",
  //   "pOVScore": 2.5,
  //   "firmographicsScore": 2,
  //   "iCTSpend": 2,
  //   "billingRelationship": 2.60,
  //   "intent": 1,
  //   "pastPerformance": 2.33,
  //   "futurePotential": 1.83,
  //   "accountPotentialityScore": 2.2,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Accenture",
  //   "hQ":"UKI",
  //   "industry":"IT\/ITeS",
  //   "industryGD":"IT services",
  //   "latestRevenue": 61594,
  //   "americasRevenue": 0.47,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.33,
  //   "eMEARevenueScore": 2,
  //   "aPACRevenue": 0.2,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2.5,
  //   "employeesSize": 721000,
  //   "employeesScore": 4,
  //   "noCountriesPresence": 50,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.44,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.29,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.04,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.05,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.15,
  //   "indiaScore": 2,
  //   "corpObjective":null,
  //   "sumGeoSplit": 8,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 3.5,
  //   "relevantICTSpend2022": 457,
  //   "relevantICTSpend2023": 491.275,
  //   "relevantICTSpend2024": 530.577,
  //   "relevantICTSpend2025": 576.20,
  //   "relevantICTSpend2026": 629.79,
  //   "averageRelevantICTSpend": 556.96,
  //   "americasPortionICTSpend": 0.47,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.33,
  //   "eMEAPortionICTSpendScore": 2,
  //   "aPACPortionICTSpend": 0.2,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 1478.85,
  //   "relevantICTPercentileFY24": 0.44,
  //   "relevantICTPercentileRankingFY25": 0.44,
  //   "relevantICTPercentileRankingFY26": 0.44,
  //   "averageRelevantICTPercentileRanking": 0.44,
  //   "strengthICTSpendScore": 2,
  //   "referentialWalletShare": 0.003,
  //   "referentialWalletPercentileRanking": 0.57,
  //   "referentialWalletShareScore": 2,
  //   "industryCAGR": 0.083,
  //   "industryCAGRScore": 3,
  //   "revenue": 12.41,
  //   "historicRevenueScore": 4,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Network, UCC, Security, Mobility & IoT",
  //   "noProductssold": 7,
  //   "productsSoldDetails":"ILL,MSS,Ethernet,VPN,SAAS,Global SIP Connect,IoT India",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 3,
  //   "borderlessGrowth":"Accenture focuses on business expansion through both organic and inorganic initiatives. The company acquired 3 companies in FY23 namely Inspirage, an integrated supply chain specialist firm focused on Oracle technology, Morphus, a cyber defense, risk management and cyber threat intelligence services provider and Bionest, a strategy and consulting firm. It intends to pursue acquisitions that would complement its existing business and provide a competitive edge in local markets. In December 2022, the company acquired Allgemeines Rechenzentrum GmbH (ARZ), a technology service provider. The acquisition of ARZs business capabilities expands the companys cloud-based banking offerings, including core banking services to online banking, and regulatory services for clients across Europe. The addition of ARZ is expected to support Accentures vision to develop an innovative cloud-based banking-as-service platform. In October 2022, the company completed the acquisition of Stellantis World Class Manufacturing Training & Consulting business. In October 2022, the company acquired Blackcomb Consultants, an independent Guidewire partner in North America. In September 2022, the company acquired MacGregor Partners, a supply chain consultancy and technology provider. In the same month, the company acquired Carbon Intelligence, a carbon and climate change strategy consultancy. \nThe company opened a new office in Oklahoma City, Oklahoma, the US. (Jan'23)\nThe company introduced four new sovereign cloud centers in Kronberg, Germany; Trondheim, Norway; Paris and Rome to assist regulated industries in developing new products and services (Apr'22)\nThe company announced its plans to establish a new regional hub in Birmingham city center (Jul'22)",
  //   "enhanceProductivityEfficiency":"Accenture announces hiring in Jaipur as the organsation has launched its new Advanced Technology Center and Intelligent Operations Center in Jaipur, India. (Jul'22)\nAccenture is hiring diverse candidates in India under Reimagine Your Career Program (Jun'22)",
  //   "deliverCustomerExperienceProductInnovation":"The company along with Google and Integrated Health Information Systems entered into a partnership to improve population health, delivery of care, and patient engagement (Feb'23)\nAccenture acquired Romp to Boost Brand Transformation Capabilities and Advance Customer Experience across Southeast Asia (Aug'22)\n",
  //   "managingRisks":"Partnered with Vodafone to provide managed security services to small to medium-sized enterprises (SME) in Germany. The services will help SMEs be more resilient to cyber threats, providing leading cybersecurity talent and industry expertise to organizations that do not have the capacity, time or resources to keep up with this rapidly evolving space (Mar'22)",
  //   "buildAgility":"The company entered into a partnership with Google to help retailers modernize their businesses and benefit from cloud technology (Feb'23)\nGoogle Cloud and Accenture are expanding their partnership to increase developing data and artificial intelligence (AI) solutions for customers. Accenture and Google Cloud are collaborating to help customers build a strong digital core reinvent themselves in the cloud by using machine learning (ML), AI, data analytics, and cybersecurity\nAccenture and Red Hat expanded their partnership in hybrid cloud innovation to include the co-development of new solutions combining Accenture Cloud First and Red Hat OpenShift capabilities in areas including automation, mainframe modernization, Edge Computing and Sovereign Cloud (May'22)",
  //   "pOVScore": 3.5,
  //   "firmographicsScore": 3.2,
  //   "iCTSpend": 2.2,
  //   "billingRelationship": 3.40,
  //   "intent": 3,
  //   "pastPerformance": 3.33,
  //   "futurePotential": 2.9,
  //   "accountPotentialityScore": 3.05,
  //   "businessPotentiality":"Excellent Prospect"
  //   },
  //   {
  //   "accountName":"BANK OF AMERICA",
  //   "hQ":"Americas",
  //   "industry":"BFSI",
  //   "industryGD":"Retail Banking",
  //   "latestRevenue": 94950,
  //   "americasRevenue": 0.69,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.05,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.26,
  //   "aPACRevenueScore": 2,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2.5,
  //   "employeesSize": 210000,
  //   "employeesScore": 3,
  //   "noCountriesPresence": 37,
  //   "countriesScore": 2,
  //   "americaspresenceTotalPresence": 0.25,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.19,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.37,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.11,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.06,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 8,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 3,
  //   "relevantICTSpend2022": 986,
  //   "relevantICTSpend2023": 1083.61,
  //   "relevantICTSpend2024": 1198.47,
  //   "relevantICTSpend2025": 1331.50,
  //   "relevantICTSpend2026": 1488.62,
  //   "averageRelevantICTSpend": 1275.55,
  //   "americasPortionICTSpend": 0.69,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.05,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.26,
  //   "aPACPortionICTSpendScore": 2,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 3268.09,
  //   "relevantICTPercentileFY24": 0.81,
  //   "relevantICTPercentileRankingFY25": 0.81,
  //   "relevantICTPercentileRankingFY26": 0.81,
  //   "averageRelevantICTPercentileRanking": 0.82,
  //   "strengthICTSpendScore": 4,
  //   "referentialWalletShare": 0.005,
  //   "referentialWalletPercentileRanking": 0.18,
  //   "referentialWalletShareScore": 4,
  //   "industryCAGR": 0.108,
  //   "industryCAGRScore": 4,
  //   "revenue": 9.47,
  //   "historicRevenueScore": 3,
  //   "noPortfoliosSold": 2,
  //   "portfolioSoldScore": 2,
  //   "portfolioSoldDetails":"Network, UCC",
  //   "noProductssold": 6,
  //   "productsSoldDetails":"ILL,Ethernet,NPL Lease,VPN,International IP,Global SIP Connect",
  //   "productsSoldScore": 2,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 1,
  //   "borderlessGrowth":"BofA planned to open more than 500 new branches across the United States till 2023\n- Bank of America is moving into each of the new cities with an existing base of wealth management clients as a legacy of its takeover of brokerage Merrill Lynch in 2008\n- Apart from the new branches, more than 1,500 existing locations would be redesigned with new technology, furnishings and layout\nBank of America Private Bank, a business division of Bank of America, launched a new office in Amelia Island, the US as a part of its business strategy to strengthen the ecosystem of services for local high-net-worth individuals and families (Mar'22)\nBofA expanded its Virtual Account Management (VAM) solution to companies in the US. This geographical expansion of the solution is after addition of the Netherlands to the existing UK and Ireland capabilities in 2021 (Jun'22)\n- Through VAM, large companies can streamline their bank account structures and drive greater efficiency in their treasury operations and global liquidity management",
  //   "enhanceProductivityEfficiency":"Plans to increase the headcount of its ESG-based investment team in Asia, as a part of its strategy to enhance its sustainable finance initiatives in China (Mar'22)\n- The bank is also accelerating its efforts in connection to projects and equity financing, hedging and investment products in Asia\nThe company is focusing on expanding its team size across various divisions. It plans to hire more than 10,000 employees by 2025 to strengthen its operations and scale-up business processes across various regions",
  //   "deliverCustomerExperienceProductInnovation":"Bank of America is focusing on expanding the range of its financial solutions to enhance its user experience. As a part of its strategy, it plans to launch a unified app for its customers to provide them easy access to its portfolio of products & services. Further, it has been focusing on launching new products & services such as credit cards, credit lines, and online payment service solutions for its customers Besides this, the company can also extend its on-call customer support service reach",
  //   "managingRisks":"The company witnessed a cyberattack affecting clients who applied for the Paycheck Protection Program (May20) Also, the company has been facing frequent cyberattacks after the pandemic, according to the banks CTO",
  //   "buildAgility":"Bank of America collaborated with IBM Cloud, to jointly establish a set of cloud security and compliance framework for Financial Services, that will allow financial institutions to confidently host key applications and workload\n- The company is looking to identify a financial services-ready solution that offers security and economics as its private cloud with enhanced scalability. and therefore partnered with IBM to create a third-party cloud that puts data resiliency, privacy and customer information safety needs at the forefront of decision-making\nAs part of its digital transformation, Bank of America is leveraging the Microsoft Cloud to deliver new business efficiencies, support digital culture change\n- With Microsoft Office 365 and Azure, the bank will have access to the full breadth and depth of cloud capabilities, underscored by Microsofts investments in security, transparency and regulatory compliance",
  //   "pOVScore": 3.5,
  //   "firmographicsScore": 2.80,
  //   "iCTSpend": 3.60,
  //   "billingRelationship": 2.6,
  //   "intent": 1,
  //   "pastPerformance": 2.7,
  //   "futurePotential": 2.76,
  //   "accountPotentialityScore": 3.1,
  //   "businessPotentiality":"Excellent Prospect"
  //   },
  //   {
  //   "accountName":"DELL - EMC",
  //   "hQ":"Americas",
  //   "industry":"IT\/ITeS",
  //   "industryGD":"IT services",
  //   "latestRevenue": 101197,
  //   "americasRevenue": 0.46,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue":null,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue":null,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue": 0.54,
  //   "sumofRevenuesplit": 3,
  //   "revenueGeoSplitScore": 1,
  //   "revenueScore": 4,
  //   "finalRevenueScore": 2.5,
  //   "employeesSize": 133000,
  //   "employeesScore": 3,
  //   "noCountriesPresence":+100,
  //   "countriesScore": 4,
  //   "americaspresenceTotalPresence": 0.32,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.33,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.22,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.08,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.03,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 8,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 4,
  //   "relevantICTSpend2022": 840,
  //   "relevantICTSpend2023": 903,
  //   "relevantICTSpend2024": 975.24,
  //   "relevantICTSpend2025": 1059.11,
  //   "relevantICTSpend2026": 1157.60,
  //   "averageRelevantICTSpend": 1023.73,
  //   "americasPortionICTSpend": 0.46,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend":null,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend":null,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend": 0.54,
  //   "sumICTsplit": 3,
  //   "iCTSplitRegionWiseScore": 1,
  //   "cumulativeRelevantICTSpending": 2718.24,
  //   "relevantICTPercentileFY24": 0.71,
  //   "relevantICTPercentileRankingFY25": 0.71,
  //   "relevantICTPercentileRankingFY26": 0.73,
  //   "averageRelevantICTPercentileRanking": 0.72,
  //   "strengthICTSpendScore": 3,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.30,
  //   "referentialWalletShareScore": 3,
  //   "industryCAGR": 0.083,
  //   "industryCAGRScore": 3,
  //   "revenue": 9.03,
  //   "historicRevenueScore": 3,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Cloud, Network, UCC",
  //   "noProductssold": 11,
  //   "productsSoldDetails":"IDC- Hosting,ILL,Ethernet,NPL Lease,VPN,Global SIP Connect,International IP,IPL Lease,Microsoft Cloud Solution,CISCO Powered Solution, IZO Internet",
  //   "productsSoldScore": 4,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 1,
  //   "borderlessGrowth":"Post the acquisition of EMC in 2015, the company has expanded in terms of offerings and capabilities\n\nAt Dell Technologies world, Dell unveiled new software enhancements across its storage portfolio including Dell PowerStroke Upgrades to improve application performance and add more VMware integrations (May22)",
  //   "enhanceProductivityEfficiency":"While for some employees, the company is deploying return-to-site processes in certain regions based on its ongoing assessments of local conditions, for few other office employees, Dell is continuing to monitor regional conditions and utilize remote work practices to ensure the health and safety of its employees, customers, and business partners",
  //   "deliverCustomerExperienceProductInnovation":"Dell Technologies is serving a huge customer base and faces multiple customer-support related challenges \n\n- On-call wait time of 8 mins (Avg 4m)\n\n- Call Back option is not available",
  //   "managingRisks":null,
  //   "buildAgility":"Dell itself being one of the leading companies in digital transformation, mostly leverages its internal\/in-house capabilities. Despite this, the company extends its partnerships with leading cloud providers\n\nIn partnership with RedHat and by combining its Kubernetes platform in OpenShift with Dells infrastructure, company plans to provide flexibility in hybrid cloud operations (Sep22)\n\nIn a co-engineering partnership with VMware, Dell is developing infrastructure solutions to support multi-cloud ecosystem and edge computing (Aug22)",
  //   "pOVScore": 2.5,
  //   "firmographicsScore": 3.2,
  //   "iCTSpend": 2.6,
  //   "billingRelationship": 3.60,
  //   "intent": 1,
  //   "pastPerformance": 3.40,
  //   "futurePotential": 2.0,
  //   "accountPotentialityScore": 2.9,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"MasterCard India Services Pvt Ltd",
  //   "hQ":"Americas",
  //   "industry":"IT\/ITeS",
  //   "industryGD":"Retail Banking",
  //   "latestRevenue": 18884,
  //   "americasRevenue": 0.35,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue": null,
  //   "eMEARevenueScore": 2,
  //   "aPACRevenue":null,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue": 0.65,
  //   "sumofRevenuesplit": 5,
  //   "revenueGeoSplitScore": 3,
  //   "revenueScore": 1,
  //   "finalRevenueScore": 2,
  //   "employeesSize": 24000,
  //   "employeesScore": 1,
  //   "noCountriesPresence": 78,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.25,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.39,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.18,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.11,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.05,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 7,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 3.5,
  //   "relevantICTSpend2022": 372,
  //   "relevantICTSpend2023": 408.88,
  //   "relevantICTSpend2024": 452.16,
  //   "relevantICTSpend2025": 502.35,
  //   "relevantICTSpend2026": 561.63,
  //   "averageRelevantICTSpend": 481.24,
  //   "americasPortionICTSpend": 0.35,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend":null,
  //   "eMEAPortionICTSpendScore": 2,
  //   "aPACPortionICTSpend":null,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend": 0.65,
  //   "sumICTsplit": 5,
  //   "iCTSplitRegionWiseScore": 3,
  //   "cumulativeRelevantICTSpending": 1232.99,
  //   "relevantICTPercentileFY24": 0.40,
  //   "relevantICTPercentileRankingFY25": 0.40,
  //   "relevantICTPercentileRankingFY26": 0.40,
  //   "averageRelevantICTPercentileRanking": 0.40,
  //   "strengthICTSpendScore": 2,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.61,
  //   "referentialWalletShareScore": 2,
  //   "industryCAGR": 0.108,
  //   "industryCAGRScore": 4,
  //   "revenue": 7.60,
  //   "historicRevenueScore": 3,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Cloud, Network, UCC",
  //   "noProductssold": 10,
  //   "productsSoldDetails":"Colo - INTL,IDC- Hosting,ILL,Ethernet,NPL Lease,VPN,Global SIP Connect,International IP,IPL Lease,IZO WAN",
  //   "productsSoldScore": 4,
  //   "ageRelationship": 12,
  //   "ageScore": 3,
  //   "intentScore": 1,
  //   "borderlessGrowth":"Mastercard unveiled its European Technology Hub in Dublin to serve as innovation engine for digital commerce (Apr'22)\n- The building enables Mastercard to accommodate its headcount target of over 2000 people in Dublin by 2025, and looks forward to expand its existing workforce of 975. The new campus will promote Mastercards ongoing commitment to not only Dublin, but Europe as a key region in its global footprint",
  //   "enhanceProductivityEfficiency":"Mastercard would be hiring 500 young professionals as it expands its data and services unit, an effort that will include launching consulting practices focused on cryptocurrencies and open banking.",
  //   "deliverCustomerExperienceProductInnovation":"To modernize account-based payments, Mastercard in collaboration with JP Morgan Payments developed Pay-by-Bank, an ACH payment that uses open banking enabling consumers to permit their financial data to be shared seamlessly between trusted parties to let them pay bills directly from their bank account with greater security and enhance customer expereince (Nov'22)\n- JP Morgan Payments and Mastercard are piloting Pay-By-Bank with a small number of US-based billers and merchants in 2022 and expect to expand in 2023\n- Pay-by-Bank uses ML in Mastercards Smart Payment Decisioning Tools to analyze the best time to initiate the payment based on bill payers historical transaction behavior and risk patterns, which protects the consumer and merchant by ensuring secure payments\nMastercard customers witnessed processing issues in using their payment cards in the United States (May'22)\n- Reports of the outages began to spike around 12:30 PM and customers have reported outages in several states across the country, such as Connecticut, New Jersey, Pennsylvania, Maryland and Kentucky",
  //   "managingRisks":"The company launched an enhanced identity solution designed to improve the online shopping experience and tackle digital fraud in a new collaboration with Microsoft Corporation (Apr'22)\n- The solution pairs Mastercards network insights with merchants own data to confirm consumer is who they claim to be, providing financial institutions with additional intelligence needed to optimize their authorization decisions and approve more genuine transactions\n- Microsofts Dynamics 365 Fraud Protections proprietary risk assessment, which leverages adaptive AI to assist in real-time fraud detection by identifying risky behaviors across purchase, account and in-store activities, has been been integrated with Mastercards Digital Transaction insights\nThe company launched a cybersecurity Experience Center at Global Intelligence and Cyber Centre of Excellence in Vancouver for local, national and international technology communities to collaborate on cyber security innovation (May'22)\n- This Global Intelligence and Cyber Center of Excellence is leading innovation in cybersecuritm AI and IoT. Research from the Centre is already enhancing Mastercard solutions, combining the Centres biometric security algorithms with existing cyber capabilities is creating new approaches to enhance online security",
  //   "buildAgility":"Partnering for Digital Offerings:\nMastercard has teamed up with Microsoft to offer innovative solutions for individual and business customers\nMastercard announced a series of partnerships with Microsoft to leverage its cloud technology and innovative payment solutions, in order to minimize inefficiencies in payment processing, and build a global trade platform for verifying and clearing business payments\nMastercard also integrated its cloud-based payment platform with Microsofts cloud-based enterprise resource planning solution, thereby providing SMEs with a single connection point to eliminate payment hurdles faced by merchants \nMastercard has partnered with Verizon to launch innovative payment technologies:\nUnder the partnership, Mastercard will harness Verizons 5G network to develop next-generation payment solutions such as contactless payments, autonomous checkout technology, and cloud POS solutions\nThe solutions will enable connected devices to receive payments and facilitate touchless checkout at retail stores\nThe alliance, which aims to yield innovations by 2023, looks to further digitize and disrupt global consumer spending at retailers and other merchants",
  //   "pOVScore": 4,
  //   "firmographicsScore": 2.40,
  //   "iCTSpend": 2.6,
  //   "billingRelationship": 3.40,
  //   "intent": 1,
  //   "pastPerformance": 2.90,
  //   "futurePotential": 2.5,
  //   "accountPotentialityScore": 2.94,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Goldman Sachs",
  //   "hQ":"Americas",
  //   "industry":"BFSI",
  //   "industryGD":"Financial Markets",
  //   "latestRevenue": 47370,
  //   "americasRevenue": 0.63,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.24,
  //   "eMEARevenueScore": 2,
  //   "aPACRevenue": 0.13,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 2,
  //   "finalRevenueScore": 2,
  //   "employeesSize": 47000,
  //   "employeesScore": 1,
  //   "noCountriesPresence": 38,
  //   "countriesScore": 2,
  //   "americaspresenceTotalPresence": 0.39,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.29,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.21,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.05,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.03,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 7,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 3,
  //   "relevantICTSpend2022": 269,
  //   "relevantICTSpend2023": 290.52,
  //   "relevantICTSpend2024": 315.21,
  //   "relevantICTSpend2025": 343.58,
  //   "relevantICTSpend2026": 376.91,
  //   "averageRelevantICTSpend": 331.55,
  //   "americasPortionICTSpend": 0.63,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.24,
  //   "eMEAPortionICTSpendScore": 2,
  //   "aPACPortionICTSpend": 0.13,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 874.73,
  //   "relevantICTPercentileFY24": 0.26,
  //   "relevantICTPercentileRankingFY25": 0.26,
  //   "relevantICTPercentileRankingFY26": 0.26,
  //   "averageRelevantICTPercentileRanking": 0.26,
  //   "strengthICTSpendScore": 2,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.75,
  //   "referentialWalletShareScore": 1,
  //   "industryCAGR": 0.088,
  //   "industryCAGRScore": 3,
  //   "revenue": 6.61,
  //   "historicRevenueScore": 3,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Security, Network, UCC",
  //   "noProductssold": 9,
  //   "productsSoldDetails":"MSS,ILL,Ethernet,IPL Lease,NPL Lease,VPN,Global SIP Connect,CISCO Powered Solution,IZO Private Connect",
  //   "productsSoldScore": 4,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 2,
  //   "borderlessGrowth":"Expansion of offerings and capacity across Americas, Asia-Pacific and Europe, and acquisitions are significant to Goldman Sachs business growth\n\nThe companys most recent expansion plan includes Goldman Sachs expanding Transaction Banking (TxB) to the European Union. Originally launched in the US in 2020 and expanded to the UK in 2021, this growth will deepen Goldman Sachs relationships with existing clients who have banking needs in the EU and allow the company to serve new clients across the Continent (Sep22)\n\n-\tStarting with a new location in Frankfurt, and with plans to expand to Amsterdam, TxB will serve clients treasury needs, including deposits and payments into over 160 countries in more than 120 currencies\n\nThe company also planned to open a new office tower in Dallas that would hold be a part of the companys expansion beyond its Manhattan base (Jul22) \n\n-\tGoldman Sachs would create a minimum of 5,000 jobs at the tower by the end of 2028, with an average base salary of USD 90,000, \n\nGoldman Sachs planned to build an internal family office division to cater to the wealth needs of its top executives (Feb22)\nThe company also opened a new office in Hyderabad, India with the aim to expand its global center for engineering and business innovation in India (July21)\n\n    - Company plans to have 2500 employees by 2023\n\nGoldman Sachs latest significant acquisitions also require to be integrated into its operations\nThe company acquired NN Investment Partners from NN Group for USD 1.7 Bn to leverage its existing investment processes thereby helping the firm to deepen ESG integrations across its product range and deliver investment solutions at scale, across all asset classes  (Apr22) \n\nThe company also completed the acquisition of GreenSky Inc, for USD 2.24 billion to make use of its simple and transparent lending solutions in order to provide consumers with the opportunity to save, spend, borrow and invest, and meet customers where they transact (Mar22)",
  //   "enhanceProductivityEfficiency":"The companys workforce increased from 40,500 employees in 2020 to 43,900 employees in 2021 (As per the companys latest annual filings). Hiring from 2023 will be slow hiring as the company plans to better assess challenging operating environment in the present and closely re-examine all of the companys forward spending and investment plans to ensure the best use of its resources\nMoreover, as a part of its business expansion processes across India, Dallas and Europe, the company plans to hire additional employees over a course of few years in the future",
  //   "deliverCustomerExperienceProductInnovation":"Goldman Sachs is serving a huge customer base through a network of 93 locations in 36 countries across four continents has led to multiple customer-support related challenges \n\n-\tAverage on-call wait time of 8 mins (Avg 4m)\n\n-\tCall Back option is not available\n",
  //   "managingRisks":null,
  //   "buildAgility":"Goldman Sachs is in a partnership with AWS to advance its business and accelerate innovation for its customers\n\nUsing AWS, Goldman Sachs has transformed the way it operates internally from automated digital forensics to digital supply chain and procurement and externally by serving customers through innovations such as the Goldman Sachs Financial Cloud for Data, which is a suite of cloud-based data and analytics solutions for financial institutions that integrates with AWS Data Exchange\n\nThe Financial Cloud platform that Goldman Sachs built leveraging AWS will offer GS Data and Analytics tools in the cloud to help developers build data-driven applications. It significantly increases the power of Goldman Sachs front-office analytics tools, such as PlotTool Pro and GS Quant, the firms Python toolkit (Nov21)  \n\nGoldman Sachs furthermore leverages Artificial Intelligence to provide security measures to protect against data breaches. AI cyber security detects and blocks the fraud applications while collecting real time data from users on a large scale. The company sets up a fun of USD 72.5 million to invest in field of AI algorithms along with analytics (May21)\n",
  //   "pOVScore": 3.5,
  //   "firmographicsScore": 2.2,
  //   "iCTSpend": 1.80,
  //   "billingRelationship": 3.60,
  //   "intent": 2,
  //   "pastPerformance": 2.90,
  //   "futurePotential": 2.46,
  //   "accountPotentialityScore": 2.67,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"PepsiCo Incorporated",
  //   "hQ":"Americas",
  //   "industry":"Consumer & Health Care",
  //   "industryGD":"Consumer Goods",
  //   "latestRevenue": 79474,
  //   "americasRevenue": 0.68,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.24,
  //   "eMEARevenueScore": 2,
  //   "aPACRevenue": 0.08,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2.5,
  //   "employeesSize": 309000,
  //   "employeesScore": 4,
  //   "noCountriesPresence": 30,
  //   "countriesScore": 2,
  //   "americaspresenceTotalPresence": 0.41,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.46,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.07,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.03,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.00,
  //   "indiaScore": 1,
  //   "corpObjective":`PepsiCo’s strategy is to become the global leader in convenient foods and beverages. The company’s long-term aim is to focus on becoming faster, stronger, and better. To become faster, the company strives to maintain growth and market share in high-return food and snack businesses in North America, enhance growth and presence in international snacks and food, while investing in drinks to balance growth and returns.
  //   --The company focuses on PepsiCo Positive (pep+), a strategic end-to-end transformation initiative for its business, how it will strive to create growth and value by operating within planetary boundaries and positive change for the planet and people. pep+ will guide PepsiCo to transform business operations, from sourcing ingredients, making and selling products, leveraging billions of connections with consumers, and engaging people to make choices that are better for themselves and the planet.
  //   --pep+ focuses on three key pillars Positive Agriculture, Positive Value Chain, and Positive Choices.
  //   -Under the Positive Agriculture, the company focuses on regenerating practices to restore the Earth across land equal to its entire agricultural footprint, sourcing key crops and ingredients, and improving livelihoods.
  //   -Under the Positive Value Chain, it concentrates on building a circular and inclusive value chain for becoming net water positive by 2030; achieving net-zero emissions by 2040; and introducing more sustainable packaging into the value chain.
  //   -Under the Positive Choices, PepsiCo intends to improve its portfolio of convenient food and beverage products. It also strives to reduce added sugars and sodium using science-based targets across the portfolio and cooking food offerings with healthier oils.`,
  //   "sumGeoSplit": 5,
  //   "geoSplitScore": 1,
  //   "totalGeoSpreadScore": 1.5,
  //   "relevantICTSpend2022": 250,
  //   "relevantICTSpend2023": 262.5,
  //   "relevantICTSpend2024": 276.15,
  //   "relevantICTSpend2025": 291.89,
  //   "relevantICTSpend2026": 310.27,
  //   "averageRelevantICTSpend": 285.20,
  //   "americasPortionICTSpend": 0.68,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.24,
  //   "eMEAPortionICTSpendScore": 2,
  //   "aPACPortionICTSpend": 0.08,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 788.65,
  //   "relevantICTPercentileFY24": 0.20,
  //   "relevantICTPercentileRankingFY25": 0.20,
  //   "relevantICTPercentileRankingFY26": 0.20,
  //   "averageRelevantICTPercentileRanking": 0.20,
  //   "strengthICTSpendScore": 1,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.81,
  //   "referentialWalletShareScore": 1,
  //   "industryCAGR": 0.055,
  //   "industryCAGRScore": 1,
  //   "revenue": 6.65,
  //   "historicRevenueScore": 3,
  //   "noPortfoliosSold": 2,
  //   "portfolioSoldScore": 2,
  //   "portfolioSoldDetails":"Network, UCC",
  //   "noProductssold": 9,
  //   "productsSoldDetails":"ILL,VPN,InstaCC,Global SIP Connect,International IP,IPL Lease,IZO WAN,CISCO Powered Solution, Ethernet",
  //   "productsSoldScore": 4,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 3,
  //   "borderlessGrowth":"PepsiCo planned to invest INR 186 crores in expanding its food manufacturing plant in Uttar Pradesh, India (Jun'22). This additional investment of INR 186 crores will add a new manufacturing line which will produce nacho chip brand Doritos\nThe company's North America Beverage business segment planned to invest USD 260 million in expansion of its manufacturing facility in Georgia (Mar'22). The expanded advanced manufacturing plant will increase production five-fold by 2025, making it one of the largest manufacturing facilities in the company portfolio\nPepsiCo formed two Digital Hubs in North America and Europe, with plans to expand to more locations creating 500+ new data\/digital jobs from 2021 to 2024. Resources and capabilities housed in these Digital Hubs will drive PepsiCo's digitalization agenda and create a strong global digital delivery network\n",
  //   "enhanceProductivityEfficiency":"PepsiCos manufacturing facility expansion is expected to create ~1500 direct and indirect jobs in India, ~450 jobs in Europe and ~300 new jobs in the United States over the course of next two years. Besides, the companys recently launched digital hubs will continue hiring resource for data\/digital jobs. PepsiCos Digital hubs in North America and Europe, plans to create 500+ new data\/digital jobs from 2021 to 2024",
  //   "deliverCustomerExperienceProductInnovation":"PepsiCo leverages AI primarily for\n- sending out personalized messages\n- analysing social media posts and other consumer insights to incorporate customer demand in R&D of new products\n- mechanics to be more efficient with their time so they could focus on planned maintenance and be proactive before equipment failed",
  //   "managingRisks":"PepsiCo witnessed a cyber attack that locked out its workers of the Kronos timekeeping system. The hack left workers without a way to sign in and out of their shifts and disrupted the companys ability to track employees' wages and hours (Dec'21)\nThe company was unprepared to track workers hours with an alternative system, and chose not to install one in the meantime. Instead, PepsiCo decided to estimate hours worked in 2021 based on past pay periods and other imprecise methods",
  //   "buildAgility":"Pepsicos Gatorade brand, partnered with IoT and smart packaging company, impacX, to leverage the latters innovative technology powered wellness and hydration tracking smart bottles (Oct22)\nGatorade Smart Gx bottles are embedded with impacXs IoT technology which when connected to the Gatorade Gx App, tracks the activity and coaches them to achieve their hydration and wellness goals once they have entered personal information catered to their current fitness and health journey \nPepsiCo signed a partnership agreement with Microsoft to use the Microsoft Azure Machine Learning tool for predicting product demand at retail stores across the U.S. In a pilot project, PepsiCos data scientists utilized the tool to create daily lists of priorities for field associates for each store in their territory. The lists enabled the field associates to predict the snacks which each store had to stock to fulfil shoppers demands",
  //   "pOVScore": 3.5,
  //   "firmographicsScore": 2.40,
  //   "iCTSpend": 1.2,
  //   "billingRelationship": 3.40,
  //   "intent": 3,
  //   "pastPerformance": 2.90,
  //   "futurePotential": 2.56,
  //   "accountPotentialityScore": 2.60,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Deloitte Consulting",
  //   "hQ":"Americas",
  //   "industry":"Professional Services",
  //   "industryGD":"Business and Consumer Services",
  //   "latestRevenue": 25800,
  //   "americasRevenue": 0.30,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue": 0.51,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.18,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 2,
  //   "finalRevenueScore": 2,
  //   "employeesSize": 415000,
  //   "employeesScore": 4,
  //   "noCountriesPresence": 150,
  //   "countriesScore": 4,
  //   "americaspresenceTotalPresence": 0.30,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.47,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.17,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.03,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.00,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 7,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 4,
  //   "relevantICTSpend2022": 258,
  //   "relevantICTSpend2023": 278.38,
  //   "relevantICTSpend2024": 299.53,
  //   "relevantICTSpend2025": 323.80,
  //   "relevantICTSpend2026": 351.64,
  //   "averageRelevantICTSpend": 313.34,
  //   "americasPortionICTSpend": 0.30,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend": 0.51,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.18,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 835.92,
  //   "relevantICTPercentileFY24": 0.24,
  //   "relevantICTPercentileRankingFY25": 0.24,
  //   "relevantICTPercentileRankingFY26": 0.24,
  //   "averageRelevantICTPercentileRanking": 0.24,
  //   "strengthICTSpendScore": 1,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.79,
  //   "referentialWalletShareScore": 1,
  //   "industryCAGR": 0.084,
  //   "industryCAGRScore": 3,
  //   "revenue": 7.06,
  //   "historicRevenueScore": 3,
  //   "noPortfoliosSold": 2,
  //   "portfolioSoldScore": 2,
  //   "portfolioSoldDetails":"Network, UCC",
  //   "noProductssold": 4,
  //   "productsSoldDetails":"ILL, Ethernet, VPN, Global SIP Connect",
  //   "productsSoldScore": 2,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 1,
  //   "borderlessGrowth":"Deloitte Consulting, in order to deep-dice and diversify its consulting expertise in domains other than its conventional primary offerings which include strategy and analytics, human capital, customer and marketing, core business operations and enterprise technology is increasingly engaging in extending its consulting services through acquisitions\n\nThe company completed the acquisition of substantially all of the assets of BIAS Corporation, a cloud consulting firm that provides Oracle Cloud Infrastructure (OCI) marketplace. Together, the two organizations will help clients build powerful foundations for the future enabled by Oracle Cloud Infrastructure and Oracle Cloud Applications (Mar22)\n\nWith this acquisition, Oracle cloud infrastructure, applications, sales, and marketing professionals from BIAS, based in the United States and India, have joined Deloitte Consulting. This team brings agile methodologies like TruNorth which can help clients to plot their transformation journey to the cloud\nThe new group of experienced cloud professionals will continue working together within Deloitte Consulting's cloud engineering practice and key members of the BIAS Corporation executive team including Jeff Harvey, co-founder & CEO, John Ezzell, co-founder & EVP and Krishnan Balasubramanian, CTO, have joined Deloitte Consulting in key leadership roles",
  //   "enhanceProductivityEfficiency":"Deloitte Consultings plans of acquiring consulting entities require the employee integration into the parent company. This will create a need for more licenses of collaboration tools",
  //   "deliverCustomerExperienceProductInnovation":"Deloitte Consulting is serving a huge customer base through a and faces customer-support related challenges \n\n- Average on-call wait time of 7 mins (Avg 2m)\n\n- Call Back option is not available",
  //   "managingRisks":null,
  //   "buildAgility":"With increasing database of customers and consulting capabilities, Deloitte Consulting looks forward to leverage AI\/ML, Analytics and Cloud Storage options to better analyse demand and maintain a secure repository\t",
  //   "pOVScore": 2.5,
  //   "firmographicsScore": 3.2,
  //   "iCTSpend": 1.6,
  //   "billingRelationship": 2.6,
  //   "intent": 1,
  //   "pastPerformance": 2.90,
  //   "futurePotential": 1.7,
  //   "accountPotentialityScore": 2.40,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Bosch Group",
  //   "hQ":"Cont. EU",
  //   "industry":"Automobile and Manufacturing",
  //   "industryGD":"Automotive",
  //   "latestRevenue": 93120,
  //   "americasRevenue": 0.16,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.53,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.31,
  //   "aPACRevenueScore": 2,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2.5,
  //   "employeesSize": 399703,
  //   "employeesScore": 4,
  //   "noCountriesPresence": 155,
  //   "countriesScore": 4,
  //   "americaspresenceTotalPresence": 0.16,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.46,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.29,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.07,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.02,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 7,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 4,
  //   "relevantICTSpend2022": 621,
  //   "relevantICTSpend2023": 657.639,
  //   "relevantICTSpend2024": 698.41,
  //   "relevantICTSpend2025": 745.90,
  //   "relevantICTSpend2026": 801.10,
  //   "averageRelevantICTSpend": 725.76,
  //   "americasPortionICTSpend": 0.16,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.53,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.31,
  //   "aPACPortionICTSpendScore": 2,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 1977.05,
  //   "relevantICTPercentileFY24": 0.59,
  //   "relevantICTPercentileRankingFY25": 0.57,
  //   "relevantICTPercentileRankingFY26": 0.57,
  //   "averageRelevantICTPercentileRanking": 0.57,
  //   "strengthICTSpendScore": 3,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.45,
  //   "referentialWalletShareScore": 3,
  //   "industryCAGR": 0.066,
  //   "industryCAGRScore": 1,
  //   "revenue": 6.26,
  //   "historicRevenueScore": 3,
  //   "noPortfoliosSold": 4,
  //   "portfolioSoldScore": 4,
  //   "portfolioSoldDetails":"Security, Cloud, Network, UCC, Mobility & IoT",
  //   "noProductssold": 8,
  //   "productsSoldDetails":"MSS,Ethernet,VPN,Global SIP Connect,MNAAS,IDC- Hosting,ILL,MOVE",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 3,
  //   "borderlessGrowth":"In January 2023, the company invested about US$1 billion in a new R&D and assembly center in Suzhou, China. This will help the company to provide more innovative products to its customers and expand its reach in China. In December 2022, the company launched its Digital Twin  IAPM solution in the Middle East region\nBosch Engineering unveiled new campus in Holzkirchen. Offering 17,000 square meters of state-of-the-art lab and office space, the three-story building will in the medium term accommodate up to 900 associates. Bosch Engineering and ITK Engineering both offer innovative development services in the automotive, off-highway, rail engineering, and medical systems sectors. (Jul'22)\nFor both companies, it is their second-largest corporate location, topped only by their headquarters in Ruelzheim and Abstatt respectively.\nBosch Ltd plans to invest more than Rs 200 crore in India in the next five years in advanced automotive technologies and in the digital mobility space.\nThe company is also quietly and cautiously optimistic about having a double-digit growth in FY2022-23 over the previous fiscal year. (Feb'22)\nThe company also launched its mobility marketplace, providing all its mobility related assets under a single platform. It is also working towards improving the employability of youths through partnerships with Industrial Training Institutes (ITIs) and Government interventions.\nBosch Mexico will expand the capacity of its Queretaro plant, dedicated to the manufacture of automotive technology. The plan includes installing new high-tech production lines and a warehouse on around 12,000 square meters. The expansion will represent an investment of US$146 million, which means more than tripling the sites workforce with the creation of more than 400 new jobs. (Feb'22)",
  //   "enhanceProductivityEfficiency":"Bosch has planned on migrating to Microsoft Teams for its collaboration platform (Source: Primary Research) \nAnnounced a collaboration with QT Company to deploy Qts unified cross-platform HMI design and development framework to provide automakers with the tools to create a solution-ready digital cockpit. The solution offers a turnkey approach for automotive original equipment manufacturers (OEMs) seeking to develop their human-machine interfaces (HMIs) to run for example on AUTOSAR architectures. (Jun'22)",
  //   "deliverCustomerExperienceProductInnovation":"Bosch Power Tools, a part of the Bosch Group, announced the expansion and opening of its battery platforms to other renowned partners, to enhance customer experience\n> Its Professional 18V battery System for professional cordless tools added Fein, a Germany-based manufacturer of power tools, and Heraeus, a Germany based technology group with a focus on precious and special metals, medical technology, quartz glass, sensors, to its list of compatible partners\n> Bosch's Power for All Alliance battery platform, which was created for applications in the home and garden, also added two new members, Steinel, a Germany-based electrical and electronic manufacturing company, and Flymo, a UK-based manufacturer of garden equipment",
  //   "managingRisks":"Unknown attackers have allegedly breached and infiltrated the servers of Bosch iSite and made away with the source code of the manufacturing giants 5G IoT connectivity platform.\nBosch iSite is a 5G wearable technology and IoT software platform aimed at connecting construction workers across building sites. The leaker claims to have acquired the source code by exploiting a SonarQube zero-day vulnerability (Mar'22)\n",
  //   "buildAgility":"Strategic partnerships and agreements could allow the company to secure growth opportunities and enhance its operational capabilities. In November 2022, the company and Sono Motors entered into a partnership for servicing and repairing the Sion within the framework of the Bosch Car Service Workshop concept. Within the framework of the Bosch Car Service workshop concept, all maintenance and repair services will be offered according to modern standards\nAirtel deploys countrys maiden private 5G network at Bosch in Bengaluru, India. Airtel has implemented two industrial grade use cases for quality improvement and operational efficiency at Boschs facility. (Jul'22)\nThe low latency and reliable connectivity facilitated through this private 5G network at our facility will enable us to enhance our efficiency and productivity. Usage of 5G will significantly reduce IT wired infrastructure and enhance the operational efficiency.- Subhash P, Head of Technical Functions, Bosch Automotive Electronics India \nThe company and Volkswagen AG entered into a partnership to develop a common software platform to bring hands-free driving functions to the German carmakers entire fleet.\nBosch and AWS enter into collaboration to digitalize logistics that aim to improve efficiency and sustainability in the transportation and logistics industry. (Apr'22)\nBosch will be responsible for developing and operating the logistics platform, the core of which is a marketplace for digital services, while AWS will contribute its comprehensive cloud offering and expertise. The platform will facilitate smooth interaction between a variety of services and data, enabling transportation and logistics companies to benefit much more from the opportunities of digitalization without having to set up their own resource- and cost-intensive IT projects.",
  //   "pOVScore": 4,
  //   "firmographicsScore": 3.40,
  //   "iCTSpend": 2.40,
  //   "billingRelationship": 3.40,
  //   "intent": 3,
  //   "pastPerformance": 3.40,
  //   "futurePotential": 3.13,
  //   "accountPotentialityScore": 3.25,
  //   "businessPotentiality":"Excellent Prospect"
  //   },
  //   {
  //   "accountName":"BNP PARIBAS",
  //   "hQ":"Cont. EU",
  //   "industry":"BFSI",
  //   "industryGD":"Retail Banking",
  //   "latestRevenue": 86989,
  //   "americasRevenue": 0.09,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.82,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.09,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 3,
  //   "revenueGeoSplitScore": 1,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2,
  //   "employeesSize": 189765,
  //   "employeesScore": 3,
  //   "noCountriesPresence": 54,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.03,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.82,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.04,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.03,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.01,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 5,
  //   "geoSplitScore": 1,
  //   "totalGeoSpreadScore": 2,
  //   "relevantICTSpend2022": 834,
  //   "relevantICTSpend2023": 916.56,
  //   "relevantICTSpend2024": 1013.72,
  //   "relevantICTSpend2025": 1126.24,
  //   "relevantICTSpend2026": 1259.14,
  //   "averageRelevantICTSpend": 1078.91,
  //   "americasPortionICTSpend": 0.09,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.82,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.09,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 3,
  //   "iCTSplitRegionWiseScore": 1,
  //   "cumulativeRelevantICTSpending": 2764.28,
  //   "relevantICTPercentileFY24": 0.77,
  //   "relevantICTPercentileRankingFY25": 0.79,
  //   "relevantICTPercentileRankingFY26": 0.79,
  //   "averageRelevantICTPercentileRanking": 0.78,
  //   "strengthICTSpendScore": 4,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.24,
  //   "referentialWalletShareScore": 4,
  //   "industryCAGR": 0.108,
  //   "industryCAGRScore": 4,
  //   "revenue": 6.11,
  //   "historicRevenueScore": 3,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Security, Cloud, Network, UCC",
  //   "noProductssold": 12,
  //   "productsSoldDetails":"Colo - INTL,IDC- Hosting,MSS,ILL,Ethernet,NPL Lease,VPN,International IP,CISCO Powered Solution,IZO Private Connect,IZO WAN,CISCO Powered Solution",
  //   "productsSoldScore": 4,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 3,
  //   "borderlessGrowth":"Business expansion through facility expansion and significant acquisitions\n\n-\tBNP Paribas Securities Corp, a unit of BNP Paribas, planned to open a new office in the metro-Miami area. The Miami office will support the continued growth of its Global Markets business in the US, amongst others, and the increasing number of clients with a foothold in South Florida. The hub will provide an additional gateway to its regional clients, as well as expand on its network of US campuses and is expected to house ~50 employees (Jan23)\n\n-\tBNP Paribas completed the acquisition of the Aura and Echo buildings in the Exeo development for its new headquarters in Lisbon, Portugal to materialize the companys commitments toward sustainability, both in terms of its construction and of the integrated sustainable mobility system. The move to the first building is expected to take place in the first semester of 2024, with the second move taking place the following year (Apr22)\n\n-\tBNP Paribas signed an agreement for the acquisition of Kantox, a leading fintech for automation of currency risk management to deploy Kantox technology to large corporate as well as SME and Mid-Cap clients, capitalizing on market knowledge and local presence of the Group (Oct22)",
  //   "enhanceProductivityEfficiency":"To support the implementation of its strategic plan, BNP Paribas had plans to recruit 7,000 employees in France in 2022 (the companys annual year is between July-June), particularly in the areas of sales to individual and corporate customers, IT (data, cloud, cybersecurity, etc.) and support and control functions (audit, compliance, risk, etc.)\n\nThe company is committed to Flexible Working in several regions and offers the optimum flexibility to the way they work. This Flexible Working policy is operated on a hybrid basis between Office working and Home working according to role eligibility. In April, the French group signed a remote work charter with union representatives in Europe, allowing over 132,000 employees across 22 countries to work remotely 50% of the time",
  //   "deliverCustomerExperienceProductInnovation":"For BNP Paribas, designing the bank of the future majorly relies on improving the customer experience \n\nTo reduce the time needed to open an account, BMCI in Morocco and BGL BNP Paribas in Luxembourg are developing new technological solutions. For BMCI, owing to QlickEER, the time it takes to open an account has gone from two days to 20 minutes, with full account details delivered on the same day. Similar progress has been made at BGL BNP Paribas, which relies on video identification to open an account remotely. BGL BNP Paribas offers an electronic signature, in partnership with the LuxTrust certification authority, and the possibility for customers to use the Web Banking\n\nAs a part of this strategy, BNP Paribas acquired FLOA, an expert in CX provision, to enable BNP to strengthen its portfolio of innovative payment and credit solutions to provide a complete offer to its customers in Europe (Feb22)\n\nThe company also engages a customer for ~11 minutes on-call in case of any challenge coupled with absence of a LiveChat feature on website",
  //   "managingRisks":"BNP Paribas has cut off its Russia-based workforce from its internal computer systems as it seeks to bolster its defences against any potential cyber attack (Mar22). Owing to this, the company has placed heightened alert with its cybersecurity teams that extensively monitoring the companys networks",
  //   "buildAgility":"The company is striving to advance its digital solutions by leveraging cloud technologies. In a similar effort, the company incorporated Zuoras cloud-based usage-based offerings. This partnership will enable BNP Paribas Leasing Solutions partners to provide their clients with usage-based solutions, allowing for personalized billing based on how and when machinery is utilized (Jul22)\n\nThe companys partnership with IBM is also aimed at using IBMs Cloud for Financial Services. Based on IBM Cloud technology, the BNP Paribas-dedicated MZR located in Paris will now be equipped with the security and controls to begin onboarding the bank's workloads and ecosystem partners to the IBM Cloud for Financial Services. BNP Paribas already migrated more than 40 line-of-business applications to the platform, with plans to speed up the migration in the future\n\nBNP Paribas also engages in employing Blockchain technology to its product platforms. Its partnerships with Eastspring Investments and STACS to develop blockchain-powered trade lifecycle management solution Mercury helps financial institutions reduce complexities and costs involved in the fee calculation process for trade lifecycle management of ETDs",
  //   "pOVScore": 3.5,
  //   "firmographicsScore": 2.2,
  //   "iCTSpend": 3.40,
  //   "billingRelationship": 3.60,
  //   "intent": 3,
  //   "pastPerformance": 2.90,
  //   "futurePotential": 3.33,
  //   "accountPotentialityScore": 3.15 ,
  //   "businessPotentiality":"Excellent Prospect"
  //   },
  //   {
  //   "accountName":"CITI BANK",
  //   "hQ":"Americas",
  //   "industry":"BFSI",
  //   "industryGD":"Retail Banking",
  //   "latestRevenue": 71884,
  //   "americasRevenue": 0.71,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.31,
  //   "eMEARevenueScore": 2,
  //   "aPACRevenue": 0.08,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2.5,
  //   "employeesSize": 231000,
  //   "employeesScore": 3,
  //   "noCountriesPresence": 55,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.21,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.30,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.17,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.27,
  //   "mECAAScore": 2,
  //   "indiaPresenceTotalPresence": 0.03,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 9,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 3.5,
  //   "relevantICTSpend2022": 1459,
  //   "relevantICTSpend2023": 1603.441,
  //   "relevantICTSpend2024": 1773.40,
  //   "relevantICTSpend2025": 1970.25,
  //   "relevantICTSpend2026": 2202.74,
  //   "averageRelevantICTSpend": 1887.46,
  //   "americasPortionICTSpend": 0.71,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.31,
  //   "eMEAPortionICTSpendScore": 2,
  //   "aPACPortionICTSpend": 0.08,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 4835.84,
  //   "relevantICTPercentileFY24": 0.91,
  //   "relevantICTPercentileRankingFY25": 0.91,
  //   "relevantICTPercentileRankingFY26": 0.91,
  //   "averageRelevantICTPercentileRanking": 0.91,
  //   "strengthICTSpendScore": 4,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.10,
  //   "referentialWalletShareScore": 4,
  //   "industryCAGR": 0.108,
  //   "industryCAGRScore": 4,
  //   "revenue": 9.35,
  //   "historicRevenueScore": 3,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Security, Network, UCC",
  //   "noProductssold": 8,
  //   "productsSoldDetails":"MSS,ILL,Ethernet,VPN,Global SIP Connect,International IP,IPL Lease,IZO WAN",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 1,
  //   "borderlessGrowth":">>The company announced its plans to transform its London headquarters, home to its UK and EMEA operations which is expected to be completed in 2025. \n>>The company announced its plan to establish its commercial and consumer banking operation in Nigeria in 2023\n>>According to Nasdaq, Citigroup may acquire Deutsche Bank Mexico S.A, a Mexico-based commercial bank, subsidiary of Deutsche Bank AG, an investment bank and financial services company.",
  //   "enhanceProductivityEfficiency":">>Plans to recruit more wealth managers in Hong Kong as it strengthens its private banking push with a focus on Chinas Greater Bay Area.\nThe bank, which is said to be the biggest foreign lender in Hong Kong in terms of employee headcount, plans to increase its employee headcount in the city to 1,000 by 2025. \n>>Citigroup Inc plans to hire around 3,000 new staff for its Asia institutional business in the next few years, sharpening its focus in a fast-growing region where it has exited consumer banking in most markets.",
  //   "deliverCustomerExperienceProductInnovation":">>IBM partnered with Citigroup till April 2025 to provide machine learning, natural language processing (NLP) and advanced analytics solutions available through IBM Watson Discovery, IBM Cloud Pak for Data and IBM OpenPages with Watson to transform the daily work of the banks 2500 auditors.\n>> Citi introduced Citi Self Invest, a self directed digital offering (robo-advice) designed to provide wealth clients with a seamless experience to help them achieve their financial goals.",
  //   "managingRisks":">>Citi has invested in quantum finance to quantify risks and to protect its network and data resources Citi developed a three pronged approach to digital security channel protection, transaction monitoring, and data privacy. It has also invested in cybersecurity firms including Immersive Labs, Socure, Trulioo, Verodin, and Pindrop Security to leverage their expertise in identity verification and fraud prevention. Additionally, Citi is focusing on biometric authentication to identify vulnerabilities and protect against data breaches",
  //   "buildAgility":">>Citi has partnered with Snowflake, Volante Technologies, Cachematrix, Cloud Foundry, Oracle, Mastercard, IBM Cloud, and Feedzai, to leverage cloud computing technology for payment initiation, streamline post trade processes, accelerate application development process, and enhance its infrastructure capabilities",
  //   "pOVScore": 4,
  //   "firmographicsScore": 3,
  //   "iCTSpend": 3.60,
  //   "billingRelationship": 3.2,
  //   "intent": 1,
  //   "pastPerformance": 3.1,
  //   "futurePotential": 2.86,
  //   "accountPotentialityScore": 3.3,
  //   "businessPotentiality":"Excellent Prospect"
  //   },
  //   {
  //   "accountName":"HSBC",
  //   "hQ":"UKI",
  //   "industry":"BFSI",
  //   "industryGD":"Retail Banking",
  //   "latestRevenue": 49552,
  //   "americasRevenue": 0.02,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.46,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.52,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 3,
  //   "revenueGeoSplitScore": 1,
  //   "revenueScore": 2,
  //   "finalRevenueScore": 1.5,
  //   "employeesSize": 223444,
  //   "employeesScore": 3,
  //   "noCountriesPresence": 64,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.32,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.38,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.23,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.03,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.01,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 7,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 3.5,
  //   "relevantICTSpend2022": 1211,
  //   "relevantICTSpend2023": 1330.88,
  //   "relevantICTSpend2024": 1471.96,
  //   "relevantICTSpend2025": 1635.35,
  //   "relevantICTSpend2026": 1828.32,
  //   "averageRelevantICTSpend": 1566.63,
  //   "americasPortionICTSpend": 0.02,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.46,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.52,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 3,
  //   "iCTSplitRegionWiseScore": 1,
  //   "cumulativeRelevantICTSpending": 4013.85,
  //   "relevantICTPercentileFY24": 0.89 ,
  //   "relevantICTPercentileRankingFY25": 0.89 ,
  //   "relevantICTPercentileRankingFY26": 0.89 ,
  //   "averageRelevantICTPercentileRanking": 0.89 ,
  //   "strengthICTSpendScore": 4,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.14 ,
  //   "referentialWalletShareScore": 4,
  //   "industryCAGR": 0.108,
  //   "industryCAGRScore": 4,
  //   "revenue": 4.63,
  //   "historicRevenueScore": 2,
  //   "noPortfoliosSold": 2,
  //   "portfolioSoldScore": 2,
  //   "portfolioSoldDetails":"Network, UCC",
  //   "noProductssold": 6,
  //   "productsSoldDetails":"ILL,Ethernet,NPL Lease,VPN,Global SIP Connect, IZO Private Connect",
  //   "productsSoldScore": 2,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 2,
  //   "borderlessGrowth":"The company announced its plans to open a new branch in Lingang (Aug'22)\nThe company announced its plans to invest US$448 million in its China operations (Jun'22)\nPlanned to relocate its US headquarters to a new tower in Manhattan by 2024, to accommodate its hybrid workforce and strengthen its customer experience (May'22)\nHSBC Insurance Asia Pacific Holdings, a subsidiary of HSBC Holdings, planned to increase its stake in Punjab National Bank, an India-based bank, to expand its presence in the Indian market (Feb 2022)\nIn February 2022, HSBC subsidiary, Insurance (Asia Pacific) Holdings Limited completed the acquisition of AXA Insurance Pte Limited (AXA Singapore) for a consideration of US$529 million. This acquisition expands insurance capabilities in Singapore, build banking and wealth management platform for both retail and corporate clients.",
  //   "enhanceProductivityEfficiency":null,
  //   "deliverCustomerExperienceProductInnovation":"HSBC UK, a UK-based subsidiary of HSBC Holdings, introduced Remote Assisted Digital, a video call support feature for its customers, to provide online advice service on My Investment portal via Zoom appointment (Mar 2022)\nPartnered with Mastercard, a US-based financial services company, to enable its business customers to reduce payment friction and improve efficiency in accounts payable processes, as well as generate insights on company-wide spend to make better decisions, manage risk more effectively, and optimize liquidity and working capital (Mar 2022)\nHSBC Kinetic, a mobile business banking application of HSBC, provides cutting edge technology solutions to its customers and creates various opportunities for small businesses\n> Launched Kinetic, an app-based business account that allows sole traders and other small and medium-sized enterprises to apply for an account in minutes and manage their finances on the go",
  //   "managingRisks":"Focuses on protecting its organization by investing in cybersecurity solutions, helping it to execute business priorities and grow safely\n> It aims to prevent, detect, and mitigate the impacts of persistent and increasingly advanced cyber threats\n>Invested in the use of AI and advanced analytics techniques to manage financial crime risk, notably new automated capabilities in name and transaction screening",
  //   "buildAgility":"The company partnered with Oracle to accelerate the banks digital transformation (Oct'22)\n- The company and Oracle NetSuite unveiled the only solution to embed banking services into a cloud enterprise resource planning (ERP) system, NetSuite AP Automation. \nCollaborated with IBM, an America-based technology company, for a pilot project leveraging advanced token and digital wallet settlement capability encompassing direct transactions between two central bank digital currencies (CBDC) in a hybrid cloud environment \nIt has focus on modernizing its data and analytics infrastructure through investments in Cloud technology, data visualization, ML, and AI .",
  //   "pOVScore": 3,
  //   "firmographicsScore": 2.60,
  //   "iCTSpend": 3.40,
  //   "billingRelationship": 2.40,
  //   "intent": 2,
  //   "pastPerformance": 2.50,
  //   "futurePotential": 2.80,
  //   "accountPotentialityScore": 2.80,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Johnson & Johnson Limited",
  //   "hQ":"Americas",
  //   "industry":"Consumer & Health Care",
  //   "industryGD":"Medical Devices",
  //   "latestRevenue": 94943,
  //   "americasRevenue": 0.56,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.26,
  //   "eMEARevenueScore": 2,
  //   "aPACRevenue": 0.18,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2.5,
  //   "employeesSize": 141700,
  //   "employeesScore": 3,
  //   "noCountriesPresence": 65,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.46,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.36,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.09,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.06,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.00,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 6,
  //   "geoSplitScore": 2,
  //   "totalGeoSpreadScore": 2.5,
  //   "relevantICTSpend2022": 312,
  //   "relevantICTSpend2023": 333.528,
  //   "relevantICTSpend2024": 357.87,
  //   "relevantICTSpend2025": 385.78,
  //   "relevantICTSpend2026": 418.19,
  //   "averageRelevantICTSpend": 373.84,
  //   "americasPortionICTSpend": 0.56,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.26,
  //   "eMEAPortionICTSpendScore": 2,
  //   "aPACPortionICTSpend": 0.18,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 1003.40,
  //   "relevantICTPercentileFY24": 0.34,
  //   "relevantICTPercentileRankingFY25": 0.32,
  //   "relevantICTPercentileRankingFY26": 0.32,
  //   "averageRelevantICTPercentileRanking": 0.33,
  //   "strengthICTSpendScore": 2,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.67,
  //   "referentialWalletShareScore": 2,
  //   "industryCAGR": 0.076,
  //   "industryCAGRScore": 2,
  //   "revenue": 3.83,
  //   "historicRevenueScore": 2,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Network, UCC, Mobility & IoT",
  //   "noProductssold": 8,
  //   "productsSoldDetails":"ILL,Ethernet,VPN,IoT India,Global SIP Connect,NPL Lease,Microsoft Cloud Solution,InstaCC",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 9,
  //   "ageScore": 2,
  //   "intentScore": 1,
  //   "borderlessGrowth":"Operating across a diverse range of industries such as medical devices, pharmaceuticals, and consumer packaged goods, Johnson & Johnson looks forward to growth in terms of expansion of research and development, production capabilities and acquisition of entties that add\/complement its operations\/product portfolio\n\nAs a part of this strategy, J&J completed its acquisition of Abiomed, Inc. to accelerate growth in J&Js MedTech business and deliver innovative medical technologies (Dec22)\n\nThe company also established two independent companies with Kenvue as the name for the planned New Consumer Health Company. With rich knowledge of human needs and deep consumer insights, Kenvue will deliver meaningful, personal health solutions (Sep22)\n\nJ&J later opened its San Francisco Bay Campus, a Research & Development (R&D) facility in the Bay Area, one of the worlds most established global hubs for innovation and entrepreneurship. The nearly 200,000 square-foot facility will house up to 400 employees, more than doubling the R&D presence of J&J in the Bay Area. The campus bridges key scientific and technological capabilities by co-locating Janssen R&D, J&J Innovation and J&J Technology. It will further integrate the Company into the Bay Area innovation ecosystem to strengthen and increase collaborations with innovators to accelerate growth (Sep22)\n\nThe company also launched the new J&J Satellite Center for Global Health Discovery (Satellite Center) at Singapores Duke-NUS Medical School, jointly established by Duke University and the National University of Singapore (NUS) as a graduate-entry medical school and research powerhouse. As the first of the J&J Centers for Global Health Discovery (J&J Centers) in the Asia-Pacific region, the Satellite Center at Duke-NUS aims to help drive new solutions to address flaviviruses, which disproportionately impact communities across the region, by bringing together the talent and expertise of the worlds largest healthcare company with that of a leading academic institution (Jun22)\n",
  //   "enhanceProductivityEfficiency":"The company has put procedures in place to protect its essential workforce in manufacturing, distribution, commercial and research operations while ensuring appropriate remote\/hybrid working protocols have been established for other employees\n\nMoreover, the companys employee count increased from 136,400 in 2020 to 144,300 in 2021 demonstrating the companys efforts in hiring talented resources",
  //   "deliverCustomerExperienceProductInnovation":"J&J was recently awarded two new Lighthouse designations: one for its approach to end-to-end customer connectivity in its orthopaedics business and one for its Vision Care order-fulfillment operations in London. That brings the company total to seven Lighthouse designations across all sectors: Pharmaceutical, Medical Devices and Consumer Health (Nov21)\n\nMoreover, the pandemic has changed the commerce and people expect a personalized experience and a quicker response time from companies than in the past. These changes drove the need for a dynamic virtual call center that relies on advanced technology such as intelligence-based call routing and auto answer. As a result of the improved customer experience, the score of J&Js Customer Satisfaction Survey jumped 6.4%, going from 85.5% in 2017 to 91.9% in 2020",
  //   "managingRisks":"According to Marene Allison, chief information security officer at Johnson & Johnson, the company witnesses ~15.5 billion incidents a day, as of 2021. Now how many of them become attacks and get investigated is a much lower number. While some of them are malware, others have some criminal element that over the last 10 years has increased from very small to very large. J&J can look forward to mitigating these breach risks",
  //   "buildAgility":"To advance its research, production and overall operational analysis, J&J leverages several digital technologies. Automation forms the core of the companys digital strategy\n\nJanssen Research & Development, LLC, a Janssen Pharmaceuticals company and subsidiary of J&J, and Iterative Scopes, a developer of AI-based technologies for gastrointestinal diseases, entered into collaboration for accelerating Janssens clinical trials for inflammatory bowel diseases (IBD). Under the partnership, Janssens data science and immunology teams and Iterative Scopes will accelerate the clinical trials using AI and computer vision tools (Jan22)\n\nThese automation initiatives are supported through cloud-based platforms. For instance, for lower response time automated results, J&J is leveraging AI\/ML algorithms and its partnership with Microsoft provides J&J with an ability to develop a dashboard to monitor its digital surgery ecosystem (Jan22)",
  //   "pOVScore": 4,
  //   "firmographicsScore": 2.6,
  //   "iCTSpend": 2,
  //   "billingRelationship": 2.6,
  //   "intent": 1,
  //   "pastPerformance": 2.6,
  //   "futurePotential": 2.33,
  //   "accountPotentialityScore": 2.65,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"KPMG",
  //   "hQ":"Cont. EU",
  //   "industry":"Professional Services",
  //   "industryGD":"Business and Consumer Services",
  //   "latestRevenue": 34640,
  //   "americasRevenue": 0.4,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue": 0.42,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.18,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 2,
  //   "finalRevenueScore": 2,
  //   "employeesSize": 265000,
  //   "employeesScore": 4,
  //   "noCountriesPresence": 155,
  //   "countriesScore": 4,
  //   "americaspresenceTotalPresence": 0.30,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.42,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.17,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.05,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.04,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 7,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 4,
  //   "relevantICTSpend2022": 282,
  //   "relevantICTSpend2023": 304.278,
  //   "relevantICTSpend2024": 327.40,
  //   "relevantICTSpend2025": 353.92,
  //   "relevantICTSpend2026": 384.36,
  //   "averageRelevantICTSpend": 342.49,
  //   "americasPortionICTSpend": 0.4,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend": 0.42,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.18,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 913.68,
  //   "relevantICTPercentileFY24": 0.27,
  //   "relevantICTPercentileRankingFY25": 0.27,
  //   "relevantICTPercentileRankingFY26": 0.27,
  //   "averageRelevantICTPercentileRanking": 0.27,
  //   "strengthICTSpendScore": 2,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.73,
  //   "referentialWalletShareScore": 2,
  //   "industryCAGR": 0.084,
  //   "industryCAGRScore": 3,
  //   "revenue": 3.96,
  //   "historicRevenueScore": 2,
  //   "noPortfoliosSold": 2,
  //   "portfolioSoldScore": 2,
  //   "portfolioSoldDetails":"Network, UCC",
  //   "noProductssold": 7,
  //   "productsSoldDetails":"ILL,CDN,Ethernet,VPN,Global SIP Connect,IZO Private Connect,IZO WAN",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 14,
  //   "ageScore": 3,
  //   "intentScore": 1,
  //   "borderlessGrowth":"KPMG plans to move its US headquarters from Manhattans West Side to the new Hudson Yards neighborhood (Aug'22)\nThe firm plans to vacate the roughly 800,000 square feet it currently occupies at three Midtown Manhattan office buildings that were built between the 1960s and 80s. It expects to move in 2025 to Two Manhattan West, an under-construction skyscraper developed by Brookfield Properties. It will serve as KPMGs new U.S. headquarters and represents one of the largest office lease signings in New York City this year.\nKPMG in the U.S. and KPMG in Canada opened the first KPMG metaverse collaboration hub, where employees, clients and communities will connect, engage and explore opportunities for growth across industries and sectors. The collaboration hub is the next step in both firms' journeys to lead their people and clients into Web 3.0. Both firms have formed dedicated teams to help clients develop and execute their own metaverse strategies. (Jun'22)\nAcquired FMBT LLP, an accounting firm that provides small and medium-sized businesses with leading-edge, personalized professional services. (Jul'22)\nKPMG in Quebec acquired DayOne Consulting, a consulting firm in the implementation, support and integration of the Workday management system. The addition of the DayOne Consulting teams enhances the firm's existing technology, data, digitization, and automation offerings by providing the complete Workday management system including finance, human resources, payroll, and scheduling. (Apr'22)\nIn April 2022, E2open Parent Holdings, Inc. announces its strategic partnership with KPMG LLP for building a new E2open practice for aiding clients in supply chain transformation through technology adoption, services and expertise.",
  //   "enhanceProductivityEfficiency":"KPMG in India launched its first KPMG Innovation Kaleidoscope centre, a collaborative workspace for KPMG in Indias people, clients, and businesses. It is aimed at accelerating an organization's innovation journey by engaging with the firms experts to develop cutting-edge solutions to help address complex and dynamic business challenges. (Jul'22)\nKPMG LLP plans to hire 3,500 UK engineers, data scientists and designers in the next three years, part of the consulting firms push into digital tools and applications services. (May'22)\nThe company currently has about 15,300 partners and staff in the UK. The new hires will more than double the current 3,000 tech staff.\nIn May 2022, KPMG Singapore announced salary adjustments for its employees. The company plans on increasing the starting pays for entry level professional staff by up to 20%. The firm is also paying out market-competitive bonuses to attract and retain top talent within and outside the profession.",
  //   "deliverCustomerExperienceProductInnovation":"KPMG has an integration of its Intelligent Interactions solution with Google Clouds new Contact Center AI, a solution that combines multiple AI products to improve the customer service experience and productivity of contact centers. In the future it has a vision to enhance the customer expereince by partnering with the companies",
  //   "managingRisks":"KPMG in India partnered with Palo Alto Networks to deliver Managed Security Services powered by Palo Alto Networks Cortextm XDR and XSOAR security platform, Zero Trust, and multi-cloud cybersecurity solutions to KPMG clients and customers in India (Jan'22)\nThis partnership brings together the deep cybersecurity expertise, information protection, threat intelligence, and consulting practices of KPMG in India with Palo Alto Networks cybersecurity solutions and services. Palo Alto Networks Cortex XSOAR is a comprehensive security orchestration, automation and response (SOAR) platform that unifies case management, automation, real-time collaboration, and threat intelligence management to serve security teams across the incident lifecycle.\nKPMG firms are leveraging ServiceNows Audit Management and Legal Service Delivery products to support the transformation of contracting workflow processes to assist KPMGs internal audit management process. This adoption will increase productivity and efficiency across the organization and flow through to help clients with their own transformations.",
  //   "buildAgility":"KPMG is partnering with many cloud vendors to have multi cloud platform for its business to be more strengthened.\nKPMG is going to invest in Microsoft Azure and Azure AI for KPMGs global cloud-based platform, to gain advancements across Audit, Tax and Advisory and the expertise of highly-skilled KPMG professionals to help them transform their businesses\nKPMG and Microsoft are helping companies to enable their operations to be future-ready through AI, machine learning, automation and data & analytics applications on the KPMG proprietary Digital Gateway platform, enabled by the Microsoft Azure cloud. As part of KPMGs US$5 billion investment in technology, people and innovation to accelerate digital transformation, and more than US$1billion in tax and legal technology, specifically, KPMG is utilizing Microsoft Azure and Azure AI as the backbone for a common, global cloud-based platform that helps to strengthen its range of digital offerings with new innovations in cloud-based audit capabilities, tax solutions and risk management. (Jun'22)\nIn April 2022, KPMG announced its partnership with Intapp, a leading provider of cloud-based software for the global professional and financial services industry. The partnership will enable both the companies to offer purpose-built solutions and services to private capital, investment banking, legal, accounting, and consulting firms for harnessing the full power of the cloud",
  //   "pOVScore": 3.5,
  //   "firmographicsScore": 3.2,
  //   "iCTSpend": 2.2,
  //   "billingRelationship": 2.6,
  //   "intent": 1,
  //   "pastPerformance": 2.90,
  //   "futurePotential": 2.24,
  //   "accountPotentialityScore": 2.75 ,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"CARGILL INDIA PVT LTD",
  //   "hQ":"Americas",
  //   "industry":"Conglomerates",
  //   "industryGD":"Other",
  //   "latestRevenue": 165000,
  //   "americasRevenue": 0.25,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue": 0.47,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.29,
  //   "aPACRevenueScore": 2,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 5,
  //   "revenueGeoSplitScore": 3,
  //   "revenueScore": 4,
  //   "finalRevenueScore": 3.5,
  //   "employeesSize": 155000,
  //   "employeesScore": 3,
  //   "noCountriesPresence": 50,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.25,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.35,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.26 ,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.11,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.016,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 8,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 3.5,
  //   "relevantICTSpend2022": 802,
  //   "relevantICTSpend2023": 865.358,
  //   "relevantICTSpend2024": 931.12,
  //   "relevantICTSpend2025": 1006.54,
  //   "relevantICTSpend2026": 1093.10,
  //   "averageRelevantICTSpend": 974.03,
  //   "americasPortionICTSpend": 0.25,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend": 0.47,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.29,
  //   "aPACPortionICTSpendScore": 2,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 5,
  //   "iCTSplitRegionWiseScore": 3,
  //   "cumulativeRelevantICTSpending": 2598.48,
  //   "relevantICTPercentileFY24": 0.69, 
  //   "relevantICTPercentileRankingFY25": 0.69, 
  //   "relevantICTPercentileRankingFY26": 0.69, 
  //   "averageRelevantICTPercentileRanking": 0.69, 
  //   "strengthICTSpendScore": 3,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.32,
  //   "referentialWalletShareScore": 3,
  //   "industryCAGR": 0.083,
  //   "industryCAGRScore": 3,
  //   "revenue": 3.68,
  //   "historicRevenueScore": 2,
  //   "noPortfoliosSold": 2,
  //   "portfolioSoldScore": 2,
  //   "portfolioSoldDetails":"Network, UCC",
  //   "noProductssold": 6,
  //   "productsSoldDetails":"ILL,VPN,Global SIP Connect,International IP,IZO WAN,SDWAN",
  //   "productsSoldScore": 2,
  //   "ageRelationship": 11,
  //   "ageScore": 3,
  //   "intentScore": 1,
  //   "borderlessGrowth":"Ramping up its Research & Development (R&D) focus, Cargill has opened the Cargill Innovation Center in Gurugram, Haryana, to develop innovative solutions that address food and beverage (F&B) market trends (Jan'23)\nCargill has completed the acquisition of Owensboro Grain Company, a fifth-generation family-owned soybean processing facility and refinery located in Owensboro, Ky.\nThe addition of Owensboro Grain Company will enhance Cargill's efforts to increase capacity across its North American oilseeds network to support growing demand for oilseeds driven by food, feed and renewable fuel markets. (Jan'23)\nPlans to establish a new soybean processing facility in Missouri, US with a production capacity of 62 MM bushels, to strengthen its portfolio of oilseeds across the region and support the growing domestic and global demand for oilseeds driven by food, feed, and fuel markets (May 2022)\n> The facility is expected to hire ~45 employees and become operational by 2026\nPlans to invest USD 50 MM to expand and upgrade its Global Animal Nutrition Innovation Center in Elk River, the US to establish enhanced animal facilities, including a new dairy innovation unit, onsite feed mill, visitors space, and an additional laboratory for nutrient research and development (Apr 2022)\n> The facility is expected to become operational by 2023\nThe company along with Moira Capital Partners, Newtree Impact and SGEIC invested USD5.75 million in Cubiq Foods (May'22)\n-Cargill, in particular, is a strategic partner to Cubiq Foods, sourcing key ingredients for its plant-based offerings. The companys investment is the first step in the partnership that includes a product development plan and a commercial agreement to market and sell Cubiq Foods products\nAcquired a 24.5% stake in Salmones Multiexport (Multi X), a subsidiary of US-based company Multiexport Foods, for ~USD 290 MM to strengthen their portfolio of seafood (Mar 2022)",
  //   "enhanceProductivityEfficiency":null,
  //   "deliverCustomerExperienceProductInnovation":"Cargill developed two AI-based solutions through strategic partnerships, to facilitate poultry farmers to enhance the efficiency and health of their flocks (Jan 2022)\n>A patent-pending Cargills tool named Galleon facilitates poultry farmers to assess the health of livestock\n>Partnered with Knex, a US-based digital technology enabler, to develop Birdoo to offer real-time livestock weight measurement and insights, leveraging AI, advanced imaging, and predictive analytics, to facilitate Cargill manufacturers make informed decisions faster\nLaunched 'Digital Saathi, an AI-based app, for small farmers based in 5 districts of Karnataka, India, to provide access to multiple stakeholders, online advisory services, discussion forums, market price and weather forecasts news, to enhance their digital experience and decision making\n>The app aims to engage with ~30,000 farmers in Karnataka by May 2022\n>Furthermore, the app is available for an Android phone in the Kannada language",
  //   "managingRisks":null,
  //   "buildAgility":"Cargill invested in ProfilePrint (Aug'22)\n-Cargill has invested in Singapore start-up ProfilePrint, which grades food ingredients using artificial intelligence (AI) technology, increasing efficiency and reducing wastage along the supply chain\n-Cargill has completed pilot programmes with ProfilePrint to validate the application of the technology across its portfolio\nCargill, is digitising and implementing smart manufacturing in all its plants and establishments. Along with smart manufacturing, modernising its infrastructure is a major area of focus for Cargill as part of an overall digital transformation strategy. The company has moved from traditional multiprotocol label switching (MPLS) wide area network connectivity to the more efficient SD-WAN in 200 sites across Asia (Mar'22)\n",
  //   "pOVScore": 3,
  //   "firmographicsScore": 3.40,
  //   "iCTSpend": 3.00,
  //   "billingRelationship": 2.2,
  //   "intent": 1,
  //   "pastPerformance": 2.80,
  //   "futurePotential": 2.33,
  //   "accountPotentialityScore": 2.80,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"DEUTSCHE BANK",
  //   "hQ":"Cont. EU",
  //   "industry":"BFSI",
  //   "industryGD":"Retail Banking",
  //   "latestRevenue": 39790,
  //   "americasRevenue": 0.22,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue": 0.66,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.12,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 2,
  //   "finalRevenueScore": 2,
  //   "employeesSize": 84556,
  //   "employeesScore": 2,
  //   "noCountriesPresence": 58,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.22,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.6,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.1,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.06,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.02,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 6,
  //   "geoSplitScore": 2,
  //   "totalGeoSpreadScore": 2.5,
  //   "relevantICTSpend2022": 826,
  //   "relevantICTSpend2023": 907.77,
  //   "relevantICTSpend2024": 1003.99,
  //   "relevantICTSpend2025": 1115.44,
  //   "relevantICTSpend2026": 1247.06,
  //   "averageRelevantICTSpend": 1068.56,
  //   "americasPortionICTSpend": 0.22,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend": 0.66,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.12,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 2737.77,
  //   "relevantICTPercentileFY24": 0.75,
  //   "relevantICTPercentileRankingFY25": 0.77,
  //   "relevantICTPercentileRankingFY26": 0.77,
  //   "averageRelevantICTPercentileRanking": 0.76,
  //   "strengthICTSpendScore": 4,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.27,
  //   "referentialWalletShareScore": 3,
  //   "industryCAGR": 0.108,
  //   "industryCAGRScore": 4,
  //   "revenue": 4.56,
  //   "historicRevenueScore": 2,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Cloud, Network, UCC",
  //   "noProductssold": 9,
  //   "productsSoldDetails":"IDC- Hosting,ILL,Ethernet,NPL Lease,VPN,Global SIP Connect,IPL Lease,Microsoft Cloud Solution,CISCO Powered Solution",
  //   "productsSoldScore": 4,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 1,
  //   "borderlessGrowth":"The company plans to establish its next Technology Centre in Berlin, Germany. The centre will primarily support the bank through application development and the integration of new technologies. Berlin is a hub for Artificial Intelligence and Machine Learning expertise, which represents a key opportunity for the bank to create significant value for its clients and further enhance the efficient running of its operations (Jun'22)\nDeutsche Bank wants to expand across all verticals it is present in APAC region especially in India region. India is the only market outside Europe where the bank has a retail presence. The company is looking at expansion across all units, including the affluent retail banking and private banking activities, as much as the corporate and investment banking space. It is looking at growth and have infused about $1 billion in capital in the last three years into the India unit, and also looks forward to more opportunities to grow. (May'22)",
  //   "enhanceProductivityEfficiency":"Planned to hire 2,500 employees for technology roles in India. The hirings will focus on bolstering Deutsche Banks technology workforce to strengthen its internal engineering and IT capabilities. In the past two years, the bank has doubled its team size to 5,000 in India, which is home to a third of its total technology team.\nDeutsche Bank outlined its strategic and financial roadmap through 2025, building on the progress of its transformation programme. Deutsche Bank aims to build on its position as Global Hausbank by becoming the first point of contact in all financial matters for an even larger number of clients.\nThe bank aims to further strengthen cross-divisional collaboration through four leading core businesses, harness growth by driving its business strategies, and self-fund investments by enhancing efficiency.\nIf successful, this strategy would enable anticipated capital distribution to shareholders of around � 8 billion in respect of the financial years from 2021-2025, subject to the requisite approvals.",
  //   "deliverCustomerExperienceProductInnovation":null,
  //   "managingRisks":null,
  //   "buildAgility":"Deutsche Bank Extends Partnership with Kyndryl to Support the Banks Ongoing Transformation. Kyndryl will continue to run Deutsche Banks Continental European core banking and mission critical IT infrastructures to support the banks technology transformation, to increase flexibility with on-demand scalability and global service availability. Furthermore, Kyndryl will support the banks cloud migration strategy as part of its broader effort to adopt public cloud services. (Oct'22)\nDeutsche Bank has partnered and invested in companies including Google Cloud, Oracle, Silverflow Avaloq, Symphony, HCL Technologies, SeaLights and AirTrunk to leverage the power of cloud technology in digitizing its infrastructure. The company has a focus to build cloud-based solutions and streamline tech architecture in its IT strategy\n",
  //   "pOVScore": 3.5,
  //   "firmographicsScore": 2.2,
  //   "iCTSpend": 3.2,
  //   "billingRelationship": 3.40,
  //   "intent": 1,
  //   "pastPerformance": 2.80,
  //   "futurePotential": 2.56,
  //   "accountPotentialityScore": 2.95,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Hitachi Group",
  //   "hQ":"APAC",
  //   "industry":"Conglomerates",
  //   "industryGD":"Communications & IT",
  //   "latestRevenue": 91382,
  //   "americasRevenue": 0.15,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.13,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.72,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 3,
  //   "revenueGeoSplitScore": 1,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2,
  //   "employeesSize": 368247,
  //   "employeesScore": 4,
  //   "noCountriesPresence": 30,
  //   "countriesScore": 2,
  //   "americaspresenceTotalPresence": 0.19,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.17,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.51,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.08,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.03,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 7,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 3,
  //   "relevantICTSpend2022": 690,
  //   "relevantICTSpend2023": 741.75,
  //   "relevantICTSpend2024": 801.09,
  //   "relevantICTSpend2025": 869.98,
  //   "relevantICTSpend2026": 950.89,
  //   "averageRelevantICTSpend": 840.92,
  //   "americasPortionICTSpend": 0.15,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.13,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.72,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 3,
  //   "iCTSplitRegionWiseScore": 1,
  //   "cumulativeRelevantICTSpending": 2232.84,
  //   "relevantICTPercentileFY24": 0.6,
  //   "relevantICTPercentileRankingFY25": 0.6,
  //   "relevantICTPercentileRankingFY26": 0.63,
  //   "averageRelevantICTPercentileRanking": 0.64,
  //   "strengthICTSpendScore": 3,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.31,
  //   "referentialWalletShareScore": 3,
  //   "industryCAGR": 0.083,
  //   "industryCAGRScore": 3,
  //   "revenue": 2.18,
  //   "historicRevenueScore": 1,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Security, Network, UCC",
  //   "noProductssold": 9,
  //   "productsSoldDetails":"ILL,VPN,Global SIP Connect,CISCO Powered Solution,MSS,International IP,IZO Private Connect,Microsoft Cloud Solution, Ethernet",
  //   "productsSoldScore": 4,
  //   "ageRelationship": 0,
  //   "ageScore": 1,
  //   "intentScore": 1,
  //   "borderlessGrowth":"Hitachi marked a profitable year 2022 owing to significant acquisition across various domains that complemented its growth coupled with facility expansion strategies\n\nHitachi Energy invests USD 37 million to expand transformer manufacturing facility in South Boston, Virginia (Oct22)\n-\tThis expansion will benefit from financial support from the Commonwealth of Virginia and Halifax County and is intended to address fast-growing customer demand\n\nMoreover, GlobalLogic Inc., a Hitachi Group subsidiary and Digital Engineering company, planned the opening of two new engineering and sales centers in Mexico. The centers will be located at Guadalajara and Mexico City. The expansion will help GlobalLogic meet the robust demand for digital solutions, as companies across industries and around the globe continue to transform their products and digital experiences to better engage their customers, access new revenue streams, and make their offerings more sustainable. The sites expand on GlobalLogic's existing Latin American presence, which includes engineering and sales centers in Argentina and Chile (Oct22)\n\nThe companys digital infrastructure, data management and analytics, and digital solutions subsidiary of Hitachi Ltd., Hitachi Vantara opened the Hitachi Application Reliability Center (HARC) in Dallas. Hitachi Vantara's first physical cloud and engineering center of excellence in North America is designed to help clients modernize their IT operations with an agile, engineering-led approach. The global HARC program is expected to add more than 600 jobs worldwide, including 120 to Dallas by 2025 (Sep22)",
  //   "enhanceProductivityEfficiency":"To expand the social innovation business, Hitachi must retain and develop digital talent to drive Lumada Business growth. In the mid-term management plan 2024, the company aims to become a global DX company with plans to increase the ranks of digital talent from 67,000 in 2021 to 98,000 by 2024 mainly overseas, including GlobalLogic and Hitachi Vantara\n\nThe company will also hire additional resource as a part of its geographic\/facility expansion plans",
  //   "deliverCustomerExperienceProductInnovation":null,
  //   "managingRisks":null,
  //   "buildAgility":"Hitachi Systems, Ltd., a wholly owned subsidiary of Hitachi, Ltd entered into a strategic collaboration agreement with AWS to expand the range of managed services offered (Aug22)\n\n-\tThis new three-year strategic collaboration agreement will allow Hitachi Systems to incorporate the agility, scalability, and security of AWS cloud services into the managed services Hitachi Systems provides. This will help customers achieve the goal of Digital Transformation (DX) faster\n\nThe company also acquired Flexware Innovation, Inc. which is a leading manufacturing Systems Integrator (SI). Flexware Innovation was a strategic acquisition for Hitachi due to its focus on the total seamless solution (Sep22)\n\n-\tWith this acquisition of Flexware Innovation, Hitachi will strengthen and enhance its business in the domain of MES (Manufacturing Execution Systems), SCADA (Supervisory Control and Data Acquisition), Software Development, Business Intelligence (BI), and ERP (Enterprise Resource Planning) implementation capabilities in North America, and accelerate the digitalization with automation",
  //   "pOVScore": 3,
  //   "firmographicsScore": 2.80,
  //   "iCTSpend": 2.6,
  //   "billingRelationship": 2.60,
  //   "intent": 1,
  //   "pastPerformance": 2.7,
  //   "futurePotential": 2.19,
  //   "accountPotentialityScore": 2.65,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"UBS",
  //   "hQ":"Cont. EU",
  //   "industry":"BFSI",
  //   "industryGD":"Financial Markets",
  //   "latestRevenue": 35542,
  //   "americasRevenue": 0.41,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue": 0.42,
  //   "eMEARevenueScore": 2,
  //   "aPACRevenue": 0.17,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 5,
  //   "revenueGeoSplitScore": 3,
  //   "revenueScore": 2,
  //   "finalRevenueScore": 2.5,
  //   "employeesSize": 72009,
  //   "employeesScore": 2,
  //   "noCountriesPresence": 46,
  //   "countriesScore": 2,
  //   "americaspresenceTotalPresence": 0.38,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.53,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.05,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.01,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.00,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 6,
  //   "geoSplitScore": 2,
  //   "totalGeoSpreadScore": 2,
  //   "relevantICTSpend2022": 714,
  //   "relevantICTSpend2023": 771.12,
  //   "relevantICTSpend2024": 836.66,
  //   "relevantICTSpend2025": 911.96,
  //   "relevantICTSpend2026": 1000.42,
  //   "averageRelevantICTSpend": 880.04,
  //   "americasPortionICTSpend": 0.41,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend": 0.42,
  //   "eMEAPortionICTSpendScore": 2,
  //   "aPACPortionICTSpend": 0.17,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 5,
  //   "iCTSplitRegionWiseScore": 3,
  //   "cumulativeRelevantICTSpending": 2321.78,
  //   "relevantICTPercentileFY24": 0.67,
  //   "relevantICTPercentileRankingFY25": 0.67,
  //   "relevantICTPercentileRankingFY26": 0.67,
  //   "averageRelevantICTPercentileRanking": 0.67,
  //   "strengthICTSpendScore": 3,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.041,
  //   "referentialWalletShareScore": 3,
  //   "industryCAGR": 0.088,
  //   "industryCAGRScore": 3,
  //   "revenue": 2.86,
  //   "historicRevenueScore": 1,
  //   "noPortfoliosSold": 1,
  //   "portfolioSoldScore": 1,
  //   "portfolioSoldDetails":"Network",
  //   "noProductssold": 4,
  //   "productsSoldDetails":"ILL,Ethernet,VPN,IPL Lease",
  //   "productsSoldScore": 2,
  //   "ageRelationship": 14,
  //   "ageScore": 3,
  //   "intentScore": 3,
  //   "borderlessGrowth":"UBSs expansion plans majorly include expanding product coverage across different regions\n\nThe company launched digital wealth management platform, WE.UBS, in Shenzhen, China.  It is the first digital wealth management platform in Asia Pacific under UBS and the first digital-led wealth management platform launched by a global wealth manager in China (Oct22)\n\nUBS also launched a digital offering for companies in Switzerland. As part of UBS key4 business, UBS is launching the UBS key4 business marketplace for new and existing Swiss corporate clients (Oct22)",
  //   "enhanceProductivityEfficiency":"The company added 9,363 new hires in 2021 (>1,700 in junior talent programs). The company also aspires for women to hold 30% of Director level and above roles by 2025\n\nThe company has also allowed majority of its employees to adopt a permanent hybrid working model. As per the plan, as many as two-thirds of its employees can opt for a mix of work from home and the office. The offer is based on roles and locations",
  //   "deliverCustomerExperienceProductInnovation":"UBS aims to convene the global ecosystem for investing where thought leadership is impactful, people and ideas are connected\n- Owing to this vision, the company looks forward to improving its delivery through a personalized app-store experience, with relevant recommendations. It is facing challenges regarding the new apps to be integrated to its UBS NEO Appstore\n- It is also planning to implement Smart Service Desk solutions that offer intelligent, omnichannel, automated UX\n\nBesides, challenges faced by the company include :\n\n- Average on call wait time of 8 minutes\n- Absence of LiveChat\/Chatbot feature on website",
  //   "managingRisks":null,
  //   "buildAgility":"UBS signed significant partnerships for cloud-based applications that are anticipated to drive the companys operations in future\n\nUBS and Microsoft entered a landmark expansion of their partnership to accelerate UBSs public cloud footprint over the next five years. Through this transformational initiative, UBS plans to have more than 50% of its applications, including critical workloads, running on Microsoft Azure, which is UBSs primary cloud platform. The partnership furthers UBSs cloud first strategy and the modernization of its global technology estate (Oct22)\n\nBesides, UBS Next invested in US-based company Trust & Will, a fully digital estate planning platform to further digitalize and personalize an increasingly important aspect of wealth management: estate planning (Jan'22)\n\n- Trust & Wills platform provides a secure way to set up trusts, wills, and guardianships online in the US. The company's platform modernizes estate planning with a design-first approach, layered on top of customer support that helps families customize documents to meet their needs, while ensuring they adhere to individual state guidelines",
  //   "pOVScore": 3,
  //   "firmographicsScore": 2.2,
  //   "iCTSpend": 3.00,
  //   "billingRelationship": 1.80,
  //   "intent": 3,
  //   "pastPerformance": 2,
  //   "futurePotential": 3,
  //   "accountPotentialityScore": 2.50,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Stellantis",
  //   "hQ":"Cont. EU",
  //   "industry":"Automobile and Manufacturing",
  //   "industryGD":"Automotive",
  //   "latestRevenue": 176681,
  //   "americasRevenue": 0.625,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.33,
  //   "eMEARevenueScore": 2,
  //   "aPACRevenue": 0.04,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 4,
  //   "finalRevenueScore": 3,
  //   "employeesSize": 281595,
  //   "employeesScore": 4,
  //   "noCountriesPresence": 18,
  //   "countriesScore": 1,
  //   "americaspresenceTotalPresence": 0.30,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.42,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.10,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.05,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.10,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 6,
  //   "geoSplitScore": 2,
  //   "totalGeoSpreadScore": 1.5,
  //   "relevantICTSpend2022": 1300,
  //   "relevantICTSpend2023": 1376.7,
  //   "relevantICTSpend2024": 1462.05,
  //   "relevantICTSpend2025": 1561.47,
  //   "relevantICTSpend2026": 1677.02,
  //   "averageRelevantICTSpend": 1519.31,
  //   "americasPortionICTSpend": 0.625,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.33,
  //   "eMEAPortionICTSpendScore": 2,
  //   "aPACPortionICTSpend": 0.04,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 4138.75,
  //   "relevantICTPercentileFY24": 0.87,
  //   "relevantICTPercentileRankingFY25": 0.87,
  //   "relevantICTPercentileRankingFY26": 0.87,
  //   "averageRelevantICTPercentileRanking": 0.87,
  //   "strengthICTSpendScore": 4,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.12,
  //   "referentialWalletShareScore": 4,
  //   "industryCAGR": 0.066,
  //   "industryCAGRScore": 1,
  //   "revenue": 1.51,
  //   "historicRevenueScore": 1,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Security, Network, UCC",
  //   "noProductssold": 5,
  //   "productsSoldDetails":"MSS,International IP,IZO Private Connect,VPN,Global SIP Connect",
  //   "productsSoldScore": 2,
  //   "ageRelationship": 0,
  //   "ageScore": 1,
  //   "intentScore": 1,
  //   "borderlessGrowth":"The company announced its plans to open a new software development hub near a manufacturing plant in Poland (Feb'23)\nThe company announced its plans to establish a new business unit to expand its data services business (Jan'23)\nPlans to acquire a stake in Symbio, a zero-emission hydrogen mobility firm (Dec'22)\nAcquired aiMotive, a developer of advanced artificial intelligence and autonomous driving software (Dec'22)\nThe company inaugurated a new software center in Bengaluru, Karnataka, India (Oct'22)\nIt announced to invest US$99 million in three North American plants for production of a new four-cylinder turbocharged engine (Aug'22)\n",
  //   "enhanceProductivityEfficiency":null,
  //   "deliverCustomerExperienceProductInnovation":"Stellantis India is expanding its customer experience both for Citroen and Jeep, with high-definition 3D car and accessories configurator, integrated finance and insurance calculator, and an online trade-in facilitator (Nov'22)\n>The brands, through its phygital network, have developed an omnichannel purchase experience for its customers in line with its AnyTime, AnyWhere, AnyDevice, AnyContent (ATAWADAC) offering.\nLeveraged TCS to  transform the customer experience journey with a more streamlined and personalized sales and service experience across channels. TCS helped more than 1,000 dealers in Brazil and Argentina migrate from the old CRM platform that supported customer care processes to an omnichannel platform based on Salesforce, using its contextual knowledge and experience gained over similar successful customer care and recall outreach transformations, carried out for Stellantis in North America and Europe. The platform reimagines the 360-degree customer experience journey and provides insights about each customer's needs, recurrence, and history. (Apr'22)",
  //   "managingRisks":null,
  //   "buildAgility":"Signed a multiyear deal to use Qualcomms next-generation connected-car technology in its vehicle lineup (Apr'22)\n- Qualcomm announced a multi-year collaboration with Stellantis to deploy Snapdragon Digital Chassis in-vehicle tech in millions of the companys 14 vehicle brands beginning in 2024, starting with Maserati. \nThe company entered into a collaboration with Amazon to deliver software solutions for Stellantis new digital cabin platform, STLA SmartCockpit (Jan'22)\n- Stellantis will accelerate its shift to becoming a sustainable mobility tech company through this relationship, which involves Amazon Devices, Amazon Web Services (AWS), and Amazon Last Mile. Stellantis and Amazon will collaborate to deploy Amazons technology and software expertise across Stellantis organization, including vehicle development, building connected in-vehicle experiences, and training the next generation of automotive software engineers.",
  //   "pOVScore": 3,
  //   "firmographicsScore": 2.6,
  //   "iCTSpend": 3.00,
  //   "billingRelationship": 1.8,
  //   "intent": 1,
  //   "pastPerformance": 2.2,
  //   "futurePotential": 2.33,
  //   "accountPotentialityScore": 2.5,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"General Electric Company",
  //   "hQ":"Americas",
  //   "industry":"Conglomerates",
  //   "industryGD":"Manufacturing",
  //   "latestRevenue": 74196,
  //   "americasRevenue": 0.5,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.3,
  //   "eMEARevenueScore": 2,
  //   "aPACRevenue": 0.2,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2.5,
  //   "employeesSize": 168000,
  //   "employeesScore": 3,
  //   "noCountriesPresence":+100,
  //   "countriesScore": 4,
  //   "americaspresenceTotalPresence": 0.14,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.32,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.21,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.29,
  //   "mECAAScore": 2,
  //   "indiaPresenceTotalPresence": 0.01,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 8,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 4,
  //   "relevantICTSpend2022": 663,
  //   "relevantICTSpend2023": 702.11,
  //   "relevantICTSpend2024": 745.64,
  //   "relevantICTSpend2025": 796.35,
  //   "relevantICTSpend2026": 855.28,
  //   "averageRelevantICTSpend": 774.84,
  //   "americasPortionICTSpend": 0.5,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.3,
  //   "eMEAPortionICTSpendScore": 2,
  //   "aPACPortionICTSpend": 0.2,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 2110.76,
  //   "relevantICTPercentileFY24": 0.61,
  //   "relevantICTPercentileRankingFY25": 0.61,
  //   "relevantICTPercentileRankingFY26": 0.59,
  //   "averageRelevantICTPercentileRanking": 0.60,
  //   "strengthICTSpendScore": 3,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.40,
  //   "referentialWalletShareScore": 3,
  //   "industryCAGR": 0.066,
  //   "industryCAGRScore": 1,
  //   "revenue": 2.35,
  //   "historicRevenueScore": 1,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Cloud, Network, UCC",
  //   "noProductssold": 7,
  //   "productsSoldDetails":"ILL,Ethernet,NPL Lease,VPN,Global SIP Connect,CISCO Powered Solution,IZO Private Connect",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 1,
  //   "borderlessGrowth":"GE Aviation, GE Healthcare, and the combined GE Renewable Energy, GE Power, and GE Digital businesses to become three industry-leading, global, investment-grade public companies\n\nGE intends to execute tax-free spin-offs of Healthcare in early 2023 and of the Renewable Energy and Power company in early 2024\n\nAs independently run companies, the businesses will be better positioned to deliver long-term growth and create value for customers, investors, and employees\n\nBuilds on significant momentum from strengthened financial position and operating performance\n\nGE remains focused on driving operational improvement for sustainable profitable growth in the current portfolio of businesses, leading to high-single-digit free cash flow margins in 2023\n",
  //   "enhanceProductivityEfficiency":"As of December 31, 2022, General Electric Company and consolidated affiliates employed approximately 172,000 people, of whom approximately 58,000 were employed in the United States which is an increase from General Electric Company and consolidated affiliates approximately 168,000 people, of whom approximately 55,000 were employed in the United States in the year ended December 2021\n\nBesides this increase in workforce headcount, the company is providing hybrid working for some of its employees",
  //   "deliverCustomerExperienceProductInnovation":"Some of the common CX related challenges faced by the companys customer base are:'Current wait time of 3 Mins'Absence of Chatbot",
  //   "managingRisks":null,
  //   "buildAgility":"General Electric leverages AWS to migrate ~9,000 workloads, including 300 disparate ERP systems, to AWS while reducing its data center footprint from 34 to four till 2023. According to Jim Fowler, General Electric's chief information officer, AWS is the companys trusted partner that is going to run the company for the next 140 years. As an example, the GE Oil & Gas division has started this journey by migrating more than half of its core applications to AWS while achieving a 52 percent reduction in its total cost of ownership",
  //   "pOVScore": 3,
  //   "firmographicsScore": 3.2,
  //   "iCTSpend": 2.40,
  //   "billingRelationship": 2.8,
  //   "intent": 1,
  //   "pastPerformance": 3,
  //   "futurePotential": 2.13,
  //   "accountPotentialityScore": 2.75,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Unilever",
  //   "hQ":"UKI",
  //   "industry":"Consumer & Health Care",
  //   "industryGD":"Consumer Goods",
  //   "latestRevenue": 57134,
  //   "americasRevenue": 0.32,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue": 0.22,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.46,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2.5,
  //   "employeesSize": 148000,
  //   "employeesScore": 3,
  //   "noCountriesPresence": 67,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.32,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.40,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.12,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.10,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.02,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 6,
  //   "geoSplitScore": 2,
  //   "totalGeoSpreadScore": 2.5,
  //   "relevantICTSpend2022": 266,
  //   "relevantICTSpend2023": 279.3,
  //   "relevantICTSpend2024": 293.82,
  //   "relevantICTSpend2025": 310.57,
  //   "relevantICTSpend2026": 330.13,
  //   "averageRelevantICTSpend": 303.45,
  //   "americasPortionICTSpend": 0.32,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend": 0.22,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.46,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 839.12,
  //   "relevantICTPercentileFY24": 0.22,
  //   "relevantICTPercentileRankingFY25": 0.22,
  //   "relevantICTPercentileRankingFY26": 0.22,
  //   "averageRelevantICTPercentileRanking": 0.22,
  //   "strengthICTSpendScore": 1,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.77,
  //   "referentialWalletShareScore": 1,
  //   "industryCAGR": 0.055,
  //   "industryCAGRScore": 1,
  //   "revenue": 2.34,
  //   "historicRevenueScore": 1,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Network, UCC, Mobility & IoT",
  //   "noProductssold": 7,
  //   "productsSoldDetails":"ILL,CDN,Ethernet,VPN,Global SIP Connect,Mobile New,MMX",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 14,
  //   "ageScore": 3,
  //   "intentScore": 3,
  //   "borderlessGrowth":"Unilever and Cube Real Estate marked the start of work on the new Unilever Campus in Kingston on which the work will now begin to build Unilevers new town centre campus, sustainable office, home to around 2,000 jobs (Oct22)\n\nThe company also signed an agreement to acquire a majority stake in Nutrafol, a leading provider of hair wellness products. Unilever currently holds a minority stake (13.2%) in Nutrafol through Unilever Ventures (May22)",
  //   "enhanceProductivityEfficiency":"The company implemented a hybrid model for its office-based employees. Their global guiding principles for hybrid working state that the company expects its employees to spend at least 40% of their time in the office",
  //   "deliverCustomerExperienceProductInnovation":"The company is transforming its core business processes across functions by using technology and data to create a superior customer experience. Owing to digital technologies adoption, Unilevers digitally enrolled customers grew by 4% more than offline-only stores in 2021. And the company can use the data from these apps to predict sales, manage inventory, offer insight-based advice to retailers and improve its customer experience",
  //   "managingRisks":null,
  //   "buildAgility":"\nTo manage its SKUs, Unilever is using a new data-driven tool that gives it a holistic and granular assessment of its portfolio through advanced analytics and insights. It brings together the best of machine and human intelligence to allow the company to make faster better-informed decisions\n\nMoreover, Unilever partnered with SAP to pilot blockchain based supply chain solution GreenToken to improve traceability and transparency in Unilever's worldwide supply chain for palm oil. Unilever used GreenToken in Indonesia to source oil palm fruit. GreenToken solution enabled Unilever to trace, verify, and report on the origins and route that palm oil takes in real-time (Jul22)\n\nIn addition to digitalizing operations, the company also leverages AI in its internal talent marketplace, Flex, enabling the company to match the skills needed for projects to people, regardless of where they sit in the organisation. It helped Unilever reprioritise more than 110,000 hours to around 1,350 critical projects in 2021",
  //   "pOVScore": 3,
  //   "firmographicsScore": 2.6,
  //   "iCTSpend": 1.2,
  //   "billingRelationship": 2.6,
  //   "intent": 3,
  //   "pastPerformance": 2.6,
  //   "futurePotential": 2.4,
  //   "accountPotentialityScore": 2.35,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"AXA",
  //   "hQ":"Cont. EU",
  //   "industry":"BFSI",
  //   "industryGD":"Insurance",
  //   "latestRevenue": 145134,
  //   "americasRevenue": 0.28,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue": 0.61,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.11,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 4,
  //   "finalRevenueScore": 3,
  //   "employeesSize": 92398,
  //   "employeesScore": 2,
  //   "noCountriesPresence": 60,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.12,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.49,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.24,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.09,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.03,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 6,
  //   "geoSplitScore": 2,
  //   "totalGeoSpreadScore": 2.5,
  //   "relevantICTSpend2022": 938,
  //   "relevantICTSpend2023": 989.59,
  //   "relevantICTSpend2024": 1046.98,
  //   "relevantICTSpend2025": 1113.99,
  //   "relevantICTSpend2026": 1191.97,
  //   "averageRelevantICTSpend": 1085.63,
  //   "americasPortionICTSpend": 0.28,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend": 0.61,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.11,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 2974.57,
  //   "relevantICTPercentileFY24": 0.79,
  //   "relevantICTPercentileRankingFY25": 0.75,
  //   "relevantICTPercentileRankingFY26": 0.75,
  //   "averageRelevantICTPercentileRanking": 0.76,
  //   "strengthICTSpendScore": 4,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.22,
  //   "referentialWalletShareScore": 4,
  //   "industryCAGR": 0.062,
  //   "industryCAGRScore": 1,
  //   "revenue": 2.75,
  //   "historicRevenueScore": 1,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Cloud, Network, UCC, Security",
  //   "noProductssold": 12,
  //   "productsSoldDetails":"IDC- Hosting,MSS,ILL,Ethernet,InstaCC,Global SIP Connect,International IP,VPN,IZO Private Connect,IZO WAN,IZO Internet,SDWAN",
  //   "productsSoldScore": 4,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 1,
  //   "borderlessGrowth":"AXA Group's major expansion realted activities for the year 2022 include:\n\nExpansion: AXA Mansard, a Nigeria-based subsidiary of AXA, established a new office in Ibadan, Nigeria, to provide insurance services in the country (Feb22)\n\n- With this expansion strategy, the company aims to increase insurance penetration in Nigeria\n\n- \"This location will bring us closer to our esteemed customers in Ibadan and its environs and beyond that, is that it will make insurance products available, accessible and contribute to driving penetration of insurance in Nigeria - Adeola Adegbanjo, Head, Retail Solutions Division, AXA Mansard\n\nAXA Climate, the parametric specialist risk unit of AXA, collaborated with CoreLogic, a US-based financial services company, to enhance and expand its parametric hail risk transfer product (Jan22)\n\n- The parametric insurance product is designed to help businesses recover from financial losses caused by hail events, including both direct property damage and business interruption\n\nAcquisitions: AXA Insurance UK, a UK-based subsidiary of AXA, acquired the renewal rights to Ageas UKs commercial business for GBP 47 MM (~USD 64 Mn) (Feb22)\n\n- Ageas is a Belgian based insurance company\n- As a part of the deal, Ageas Commercial lines business will transfer to AXA from July 2022\n- Additionally, 100 Ageas UK employees will move to AXA Commercial to provide ongoing support and service delivery\n\n- This acquisition is a positive step in the growth of our commercial business and further cements our commitment to the SME and Schemes market segments. I look forward to welcoming the new members of the AXA Commercial team and the additional underwriting and operational expertise they bring - Jon Walker, CEO, AXA Commercial\n\n",
  //   "enhanceProductivityEfficiency":"AXA Group extended its smart working strategy to all of its entities worldwide. This strategy aims to implement a hybrid way of working, combining remote work and office presence by enabling employees on a voluntary basis to work remotely with two days as a general guide. These principles will be deployed by 2023",
  //   "deliverCustomerExperienceProductInnovation":"AXA serves ~95 Mn customers across 50+ countries and acknowledging such a huge customer base has led to multiple CX related challenges such as:\n\n- Absence of Live-Chat feature for real-time communication with customer\n\n- No Call-back available\n\n- Average on-call wait time of 3 to 7 minutes\n\n- Time restricted call-center or customer care support (Mon-Fri 8 AM - 9 PM, Sat 8 AM  6 PM, Sun 9 AM  5 PM EST",
  //   "managingRisks":"According to Reuters, AXA experienced a massive cyberattack that targeted its Asia Assistance division, impacting IT operations in Thailand, Malaysia, Hong Kong and the Philippines (May21)\n\n- The attack took place few days after AXA announced that it would no longer reimburse customers for any ransomware payments made to threat group\n\n- According to Hackread, the Avaddon ransomware group is the attacker, claiming to have stolen 3 terabytes of data, including a long list of information: ID cards, passport copies, customer claims, denied reimbursements, payments to customers, contract and reports, customer IDs, bank account scanned papers, etc.\n\n- This incident has underpinned the need for AXA to be diligent with cybersecurity",
  //   "buildAgility":"AXA launched a strategic program to build a Digital Commercial Platform to aggregate different services to better serve its commercial customers, in line with its Driving Progress 2023 strategic plan (Jun22)\n\n- Aim of this platform is to leverage real time data and analytics collected through satellites, drones, sensors, with AXAs expertise in risk prevention to tackle evolving protection needs of corporate clients\n\n- The new platform will feature 2 initial programs. Under its smart services risk insights network, AXA will offer clients the opportunity to monitor all their assets, both fixed and in-transit in real time\n\n- Its AXA Climate will be data based open ecosystem providing sustainability services such as training, consulting, etc.\n\nThe company also leverage AI\/ML capabilities exhaustively across diverse use cases\n\nAXA Luxembourg, a subsidiary of AXA Group, partnered with Akur8, a France-based AI solution provider for insurance companies, to boost its pricing capabilities by leveraging Transparent AI proprietary technology (Dec21)\n\n- The company aimed to increase predictive performance, enhance accuracy, and maintain transparency and control on the models created, through this partnership\n\nThe company's branch AXA UK introduced a new ML solution, BETSIE, to help streamline and accelerate complex property claims (Jul'21)\n\n- BETSIE (Buildings Enhanced Triage Steering Intelligence Engine) increases the speed and accuracy of claims resolution by capturing essential data points and simplifying the claims triaging process\n\n- The tool was built in-house by AXA and leverages data analytics to accelerate decision-making and support claims handlers in identifying the most suitable triage route",
  //   "pOVScore": 3.5,
  //   "firmographicsScore": 2.6,
  //   "iCTSpend": 3.00,
  //   "billingRelationship": 3.2,
  //   "intent": 1,
  //   "pastPerformance": 2.90,
  //   "futurePotential": 2.5,
  //   "accountPotentialityScore": 2.95,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Ernst & Young Pvt.Ltd.",
  //   "hQ":"UKI",
  //   "industry":"Professional Services",
  //   "industryGD":"Business and Consumer Services",
  //   "latestRevenue": 45420,
  //   "americasRevenue": 0.46,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.38,
  //   "eMEARevenueScore": 2,
  //   "aPACRevenue": 0.16,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 4,
  //   "finalRevenueScore": 3,
  //   "employeesSize": 365399,
  //   "employeesScore": 4,
  //   "noCountriesPresence": 153,
  //   "countriesScore": 4,
  //   "americaspresenceTotalPresence": 0.26,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.38,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.21,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.10,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.02,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 7,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 4,
  //   "relevantICTSpend2022": 362,
  //   "relevantICTSpend2023": 390.59,
  //   "relevantICTSpend2024": 420.28,
  //   "relevantICTSpend2025": 454.32,
  //   "relevantICTSpend2026": 493.39,
  //   "averageRelevantICTSpend": 439.65,
  //   "americasPortionICTSpend": 0.46,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.38,
  //   "eMEAPortionICTSpendScore": 2,
  //   "aPACPortionICTSpend": 0.16,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 1172.88,
  //   "relevantICTPercentileFY24": 0.38,
  //   "relevantICTPercentileRankingFY25": 0.38,
  //   "relevantICTPercentileRankingFY26": 0.38,
  //   "averageRelevantICTPercentileRanking": 0.38,
  //   "strengthICTSpendScore": 2,
  //   "referentialWalletShare": 0.004,
  //   "referentialWalletPercentileRanking": 0.63,
  //   "referentialWalletShareScore": 2,
  //   "industryCAGR": 0.084,
  //   "industryCAGRScore": 3,
  //   "revenue": 1.74,
  //   "historicRevenueScore": 1,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Cloud, Network, UCC",
  //   "noProductssold": 7,
  //   "productsSoldDetails":"IDC- Hosting,ILL,Ethernet,IZO Private Connect,VPN,Global SIP Connect,CISCO Powered Solution",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 16,
  //   "ageScore": 4,
  //   "intentScore": 1,
  //   "borderlessGrowth":"EY's in expanding its consulting services through acquisitions. As a part of this strategy, the company completed the acquisition of SAP solutions provider eBorn Consulting to expand its consulting services in India (Jan23)\n\nSimilarly, EY also ifb SE (ifb), an international finance and risk management transformation and compliance consultancy, headquartered in Germany, with resources in Austria, Canada, Colombia, Luxemburg, Netherlands, Poland, Switzerland and the US who will join the EY organization (Dec22)\n\nMoreover, post its expansion plans in India 2021-2022, the companys branch EY Reading moved to new offices, which have been designed to facilitate the firms transition to a hybrid working model by providing a modern, collaborative and tech enabled office environment for its employees (Apr22)",
  //   "enhanceProductivityEfficiency":"EY confirmed that it will be moving to a hybrid working model in the UK, with the expectation that most of its people will normally spend at least two days a week working remotely with the remainder of their time spent working together in person at a client site or EY office (May21)\n\nMoreover, the company is also planning to hire new employees in India",
  //   "deliverCustomerExperienceProductInnovation":null,
  //   "managingRisks":null,
  //   "buildAgility":"EY is enabled by data and technology, for its diverse teams in over 150 countries to provide trust through assurance and help clients grow, transform and operate. The company leverages cloud solutions from Microsoft and Snowflake to strengthen its operations across various regions and its product offerings to client businesses",
  //   "pOVScore": 2,
  //   "firmographicsScore": 3.6,
  //   "iCTSpend": 2.2,
  //   "billingRelationship": 2.8,
  //   "intent": 1,
  //   "pastPerformance": 3.2,
  //   "futurePotential": 1.74,
  //   "accountPotentialityScore": 2.6,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"American Express",
  //   "hQ":"Americas",
  //   "industry":"BFSI",
  //   "industryGD":"Retail Banking",
  //   "latestRevenue": 42380,
  //   "americasRevenue": 0.84,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.09,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.07,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 3,
  //   "revenueGeoSplitScore": 1,
  //   "revenueScore": 2,
  //   "finalRevenueScore": 1.5,
  //   "employeesSize":64000,
  //   "employeesScore": 4,
  //   "noCountriesPresence": 31,
  //   "countriesScore": 2,
  //   "americaspresenceTotalPresence": 0.21,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.29,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.38,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.10,
  //   "indiaScore": 1,
  //   "corpObjective":`Amex’s focuses on the stimulating economic environment are built on four values: supporting its colleagues and achieving as a team, protecting its customers and brand, building up the company for growth in the future, and remaining financially strong. The company seeks to grow the business over the long term through four strategic priorities:
  //   -It aims to expand the leadership in the premium consumer space by continuing to deliver membership benefits that cover its customer’s everyday spending, travel, borrowing, and lifestyle needs.
  //   -The company seeks to build a strong position in commercial payments by growing its card value propositions, further distinguishing its corporate card and providing management solutions for accounts payable expense, and introducing innovative products and features, which include financing and merchant payment solutions for its business customers.
  //   -The company focuses on strengthening its global network to offer unique value by continuing to help merchants with online and offline commerce fraud protection services and marketing insights.
  //   - It wants to continue making the company an essential part of its customers’ digital lives by increasing digital features, services, and solutions, expanding its digital partnerships, and making directed acquisitions.`,
  //   "sumGeoSplit": 8,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 3,
  //   "relevantICTSpend2022": 915,
  //   "relevantICTSpend2023": 1005.58,
  //   "relevantICTSpend2024": 1112.17,
  //   "relevantICTSpend2025": 1235.62,
  //   "relevantICTSpend2026": 1381.43,
  //   "averageRelevantICTSpend": 1183.70,
  //   "americasPortionICTSpend": 0.84,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.09,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.07,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 3,
  //   "iCTSplitRegionWiseScore": 1,
  //   "cumulativeRelevantICTSpending": 3032.76,
  //   "relevantICTPercentileFY24": 0.81,
  //   "relevantICTPercentileRankingFY25": 0.81,
  //   "relevantICTPercentileRankingFY26": 0.81,
  //   "averageRelevantICTPercentileRanking": 0.81,
  //   "strengthICTSpendScore": 4,
  //   "referentialWalletShare": 0.006,
  //   "referentialWalletPercentileRanking": 0.20,
  //   "referentialWalletShareScore": 4,
  //   "industryCAGR": 0.108,
  //   "industryCAGRScore": 4,
  //   "revenue": 2.03,
  //   "historicRevenueScore": 1,
  //   "noPortfoliosSold": 2,
  //   "portfolioSoldScore": 2,
  //   "portfolioSoldDetails":"Network, UCC, Security",
  //   "noProductssold": 8,
  //   "productsSoldDetails":"ILL,Ethernet,IPL Lease,Global SIP Connect,International IP,NPL Lease,VPN,MSS",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 2,
  //   "borderlessGrowth":"Opened a new Decision Science Center of Excellence (CoE) in Singapore that will deliver global data-driven solutions. The CoE will focus on data science applications in the areas of credit and fraud risk model development and production using artificial intelligence (AI), machine learning (ML), and natural language processing (NLP) (Dec'22)\nAnnounced its plans to open a new Centurion Lounge (Airport Lounge for AMEX card holders) at the Hartsfield-Jackson Atlanta International Airport (ATL) which is expected to be open in March 2023 (Mar'22)\n-The new lounge, which is expected to open in 2023, will be the largest in the Centurion Network with approximately 26,000 square feet",
  //   "enhanceProductivityEfficiency":"American Express plans to hire 1,500 software engineers, coders, developers. The American card issuer will make 60% of the hires in the US and remaining in India & Europe. It has already hired over 3,600 techies this year and expects to hire more by the end of the year (Sep'22)\n",
  //   "deliverCustomerExperienceProductInnovation":"The company entered into a partnership with Boom Supersonic (Aviation & Aerospace) with aim of enhancing overall experiences of American Express card members (Apr'22)\nLaunched its first all-digital consumer checking offering (Feb'22)\n-The launch is mainly the response to the emergence of digital banking services, pressurizing traditional banks to enhance their digital strategies and offer more competitive banking offerings",
  //   "managingRisks":"American Express is expanding its digital partnership with various technology players to develop innovative digital features, solutions, and services for its customers. In 2021, for instance, Amex partnered with McAfee for cybersecurity technology, Tink for open banking technology, Sniip for payments technology, and Better.com and ODX for digital lending solutions",
  //   "buildAgility":"Expanded relationship with Microsoft to develop a suite of solutions built on Microsoft Cloud and AI technologies focused on reducing business travel friction for employees and businesses. The first solution developed through this collaboration will enhance the expense management process by addressing some of the pain points business travelers and expense processors face. Using AI and machine learning capabilities, the solution will bolster clients existing processes and tools by simplifying and automating manual expense reporting and approvals, enhancing audit efficacy, and streamlining reconciliation and reimbursements for accounting teams. Microsoft will pilot the solution with its employees, by integrating it into the companys internal expense system later this year. (Jan'23)\nEntered into a collaboration with Billtrust to enable suppliers to streamline the acceptance of American Express virtual cards (Apr'22)\n-The partnership will leverage automation offerings of Billtrust to enhance acceptance of AMEX virtual cards\n-The collaboration is designed to meet the accounts receivable (AR) needs of suppliers who are experiencing faster payments and increased cash flow",
  //   "pOVScore": 3.5,
  //   "firmographicsScore": 2.60,
  //   "iCTSpend": 3.40,
  //   "billingRelationship": 2.60,
  //   "intent": 2,
  //   "pastPerformance": 2.60,
  //   "futurePotential": 2.966666666666667,
  //   "accountPotentialityScore": 2.96,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"SOCIETE GENERALE",
  //   "hQ":"Cont. EU",
  //   "industry":"BFSI",
  //   "industryGD":"Retail Banking",
  //   "latestRevenue": 59851,
  //   "americasRevenue": 0.07,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.87,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.06,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 3,
  //   "revenueGeoSplitScore": 1,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2,
  //   "employeesSize": 131293,
  //   "employeesScore": 3,
  //   "noCountriesPresence": 61,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.05,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.68,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.06,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.16,
  //   "mECAAScore": 2,
  //   "indiaPresenceTotalPresence": 0.02,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 6,
  //   "geoSplitScore": 2,
  //   "totalGeoSpreadScore": 2.5,
  //   "relevantICTSpend2022": 574,
  //   "relevantICTSpend2023": 630.826,
  //   "relevantICTSpend2024": 697.69,
  //   "relevantICTSpend2025": 775.13,
  //   "relevantICTSpend2026": 866.60,
  //   "averageRelevantICTSpend": 742.56,
  //   "americasPortionICTSpend": 0.07,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.87,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.06,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 3,
  //   "iCTSplitRegionWiseScore": 1,
  //   "cumulativeRelevantICTSpending": 1902.51,
  //   "relevantICTPercentileFY24": 0.57,
  //   "relevantICTPercentileRankingFY25": 0.59,
  //   "relevantICTPercentileRankingFY26": 0.61,
  //   "averageRelevantICTPercentileRanking": 0.59,
  //   "strengthICTSpendScore": 3,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.44,
  //   "referentialWalletShareScore": 3,
  //   "industryCAGR": 0.108,
  //   "industryCAGRScore": 4,
  //   "revenue": 1.5180563142215746,
  //   "historicRevenueScore": 1,
  //   "noPortfoliosSold": 2,
  //   "portfolioSoldScore": 2,
  //   "portfolioSoldDetails":"Network, UCC",
  //   "noProductssold": 4,
  //   "productsSoldDetails":"ILL,Ethernet,VPN,Global SIP Connect",
  //   "productsSoldScore": 2,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 2,
  //   "borderlessGrowth":"The company has recently signed a definitive agreement to acquire PayXpert, a payment services company by acquiring a majority stake in the Fintech company Sep'22 and has acquired CEME Group and LeasePlan in FY22. The company also engages in partnership activities and merger deals to better serve customers in a particular geography\nSociete Generale completed the merger of its two retail banking networks in France, Soci�t� G�n�rale and Cr�dit du Nord Group. SG is now the Group's new retail bank France (Jan'23)\n",
  //   "enhanceProductivityEfficiency":null,
  //   "deliverCustomerExperienceProductInnovation":"Societe Generale in partnership with Reezocar (the earlier acquired startup) launched a platform dedicated to the automotive industry that offers the widest choice of vehicles, financing methods and insurance (Oct'22)\n- This digital platform, accessible directly from the Societe Generale website or App, allows clients to have a catalog of new or used vehicles\nThe company launched a new program to improve the customer experience in the transaction banking sector, by increasing the performance and productivity of its activities (Apr'22)\n- With the new \"Payment & Transaction Banking Accelerator\" (P&T BAX), Societe Generale reiterated the successful experience of the 4 editions of the Global Markets Incubator that have enabled startups to emerge and develop in partnership with Societe Generale",
  //   "managingRisks":"Societe Generale is focusing on extra vigilance in online communications, during the Russias war efforts to deal with spike in cyber attacks (Mar22) SocGen has been particularly hit by an investor sell-off amid concerns over its exposure to Russia through local unit Rosbank (which was divested), and its stock almost 40% since a multi-year high it touched in February, 2022 and still the banks capital could absorb a potential write-off of its local investment, stated Fitch Ratings",
  //   "buildAgility":"The American business of Societe Generale planned to shift its reliance from data centers to cloud with Microsoft Azure and AWS being preferred HPC providers (Jul'22)\n- According to Simon Letort, Chief Digital Officer and Head of Innovation for Americas at Societe Generale, the company wanted to reduce management costs associated with data centers and hence planend a move to cloud\nThe company extended its partnership with Surecomp, a provider of trade finance solutions to accelerate digital trade transformation (Mar'22)\n\n- Societe Generale adopted Surecomp's version of its IMEX (consists of an online, real-time processing and decision support system that handles the full range of trade finance instruments) solution for back-office trade finance processing automation across four countries in Asia\n- By using this digital solution, the bank is further streamlining its operations and enhancing the quality of its customer service to corporate in the region \nSociete Generale is stregthening its digital maturity by accelerating a strategy that aims to harness the full potential of data and AI\n- As a part of this strategy, the company developed AI-powered communication monitoring platform CAST, which automates communication channels. The AI and multilinguistic analytics tool monitors various audio and written communications channels across 16 countries\n- Societe Generale has more than 330 use cases of data in production, of which nearly 170 are based on AI: start-up applications, facial and biometric recognition, automatic credit ratings, analysis tools for market activities, etc.\n- The company also has built and contniues to build its wn tools on these cloud platforms",
  //   "pOVScore": 3,
  //   "firmographicsScore": 2.40,
  //   "iCTSpend": 2.8,
  //   "billingRelationship": 2.2,
  //   "intent": 2,
  //   "pastPerformance": 2.33,
  //   "futurePotential": 2.6,
  //   "accountPotentialityScore": 2.53,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"VOLKSWAGEN Aktiengesellschaft",
  //   "hQ":"Cont. EU",
  //   "industry":"Automobile and Manufacturing",
  //   "industryGD":"Automotive",
  //   "latestRevenue": 295850,
  //   "americasRevenue": 0.23,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue": 0.58,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.19,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 4,
  //   "finalRevenueScore": 3,
  //   "employeesSize": 674907,
  //   "employeesScore": 4,
  //   "noCountriesPresence": 123,
  //   "countriesScore": 4,
  //   "americaspresenceTotalPresence": 0.158,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.525,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.275,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.033,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.0083,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 6,
  //   "geoSplitScore": 2,
  //   "totalGeoSpreadScore": 3,
  //   "relevantICTSpend2022": 1973,
  //   "relevantICTSpend2023": 2089.407,
  //   "relevantICTSpend2024": 2218.95,
  //   "relevantICTSpend2025": 2369.83,
  //   "relevantICTSpend2026": 2545.20,
  //   "averageRelevantICTSpend": 2305.85,
  //   "americasPortionICTSpend": 0.23,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend": 0.58,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.19,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 6281.35,
  //   "relevantICTPercentileFY24": 0.95,
  //   "relevantICTPercentileRankingFY25": 0.95,
  //   "relevantICTPercentileRankingFY26": 0.95,
  //   "averageRelevantICTPercentileRanking": 0.95,
  //   "strengthICTSpendScore": 4,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking":0.06,
  //   "referentialWalletShareScore": 4,
  //   "industryCAGR": 0.066,
  //   "industryCAGRScore": 1,
  //   "revenue": 0.38,
  //   "historicRevenueScore": 1,
  //   "noPortfoliosSold": 2,
  //   "portfolioSoldScore": 2,
  //   "portfolioSoldDetails":"Network, UCC",
  //   "noProductssold": 4,
  //   "productsSoldDetails":"ILL,Ethernet,VPN,CISCO Powered Solution",
  //   "productsSoldScore": 2,
  //   "ageRelationship": 13,
  //   "ageScore": 3,
  //   "intentScore": 1,
  //   "borderlessGrowth":"Volkswagen delivered 572,100 all-electric vehicles (BEVs) to customers, following 452,800 in 2021\nMoreover, the Volkswagen Group and its battery company PowerCo SE founded intend to accelerate the build-up of their global batter business through rapid expansion to North America and launch a sustainable battery production plant in the region (Jul22)\n\n`KODA AUTO launches production of MEB battery systems at Mlad� Boleslav headquarters by investing around EUR 130 million in the new production line making the Mlad� Boleslav plant only European production facility for MEB battery systems outside Germany (May22)\n\nVolkswagen also established a European company (Soci�t� Europ�enne) to consolidate activities along the value chain for batteries, from processing raw materials to developing a unified Volkswagen battery to managing the European gigafactories (Dec21)\n\n-\tAs a part of this strategy, the group is planning to establish six gigafactories in Europe to cover the growing demand for battery cells within the Group. Battery cell production in Salzgitter is set to start in 2025 and is expected to provide jobs for more than 2,500 people in the future\n\nBesides, all of the companys production sites are linked up to DPP and equipped with first applications developed in-house for improving production and logistics",
  //   "enhanceProductivityEfficiency":"The companys workforce increased from 14,560 in 2020 to 14,680 in 2021 (As of Dec  according to the latest published report). Moreover, the company also has plans of hiring additional resource in FY 2023\n\nVolkswagen also supports flexible hybrid\/remote working for a portion of its employees under the employee benefit balance program\n\nBesides this, AR technology, particularly through use of output medium of data glasses is being tested in initial pilot projects in employee training and in remote support and collaborations",
  //   "deliverCustomerExperienceProductInnovation":"Volkswagen is continuing the consistent implementation of its ACCELERATE brand strategy and is creating the framework for strengthening the integrated customer experience in the age of digital mobility. Customer requirements and feedback have become the focal point for developing vehicles and services throughout the life cycle\n\nThe companys brands are launching brand-specific apps to assist users in case of any damage\/challenge. With a personalized website, improved myAudi app features, and additional consultation options, Audi is pushing the digitalization of marketing, sales, and aftersales further. Similarly, Volkswagen rolled out the Sarvottam 2.0 initiative aimed at providing their patrons a unique Volkswagen customer experience\n\nVolkswagen is partnered with the AA to offer Volkswagen Roadside Assistance for both new cars and approved used cars. In case of any vehicle breakdown or need immediate assistance, AA supports all motoring calls of customers. The partnership was renewed in 2019 for a course of two years. Moreover, with the planned launch of increased plug-in hybrid vehicles, there can be a rise in the demand for motor assistance support",
  //   "managingRisks":"Volkswagen and Audi, Volkswagens luxury brand, were hit by a data breach that exposed the contact information and, in some cases, personal details, such as driver license numbers, of customers in the United States and Canada (Jun21)\n\nMore than 3 million customers had at least basic contact information stolen from an outside company that worked with the automakers. The compromised data included phone numbers, email addresses, postal mailing addresses and, in some cases, vehicle identification numbers\n\nThe company reached out to ~90,000 people in the US, mostly Audi customers\/shoppers who had especially sensitive information taken in the breach and offered free credit protection to those who had very sensitive information taken",
  //   "buildAgility":"Volkswagen extensively leverages AI for Intelligent sustainability radar for the supply chain: the Porsche, Audi and Volkswagen brands are using AI to identify sustainability risks such as environmental pollution, human rights abuses, and corruption at an early stage. It also leverages AI-based computer vision for further development of technology and evaluation of new utilization possibilities\n\nVolkswagen and Google Cloud have also collaborated on a joint research project to investigate using ML to get fast and inexpensive estimates of the drag coefficient (Sep22)\n\nInnovative applications are also being developed using various digital technologies and made available to the entire group through a cloud-based Digital Production Platform (DPP). The expansion of DPP post-coid-19 was driven forward in collaboration with AWS and integration partner Siemens (2021) \n\nWith these two cloud partners, the company opened up the Industrial Cloud to other manufacturing and technology companies. The system is based on AWS technologies in the fields of Internet of Things (IoT), machine learning, data analytics, and computing services, which have been extended specifically to meet the requirements of Volkswagen and the automotive industry (2021)\n\n-\tNew partner companies will be able to connect with Volkswagen plants and to contribute their own software applications for optimizing production processes to the Industrial Cloud. With the Industrial Cloud, Volkswagen is creating a platform allowing partners to contribute their solutions enabling the Volkswagen Group to achieve global efficiencies at its plant\n\nThe company also strengthens its capabilities in the development of automated driving (AD) solutions. The Groups software company Car.Software Organisation has collaborated with Microsoft to build a cloud-based Automated Driving Platform (ADP) on Microsoft Azure and leverage its compute and data capabilities to deliver automated driving experiences even faster at global scale (2021)\n\\",
  //   "pOVScore": 4,
  //   "firmographicsScore": 3.2,
  //   "iCTSpend": 3.00,
  //   "billingRelationship": 2,
  //   "intent": 1,
  //   "pastPerformance": 2.6,
  //   "futurePotential": 2.66,
  //   "accountPotentialityScore": 2.90,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Siemens",
  //   "hQ":"Cont. EU",
  //   "industry":"Conglomerates",
  //   "industryGD":"Utilities",
  //   "latestRevenue": 85109,
  //   "americasRevenue": 0.29,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue": 0.48,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.23,
  //   "aPACRevenueScore": 2,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 5,
  //   "revenueGeoSplitScore": 3,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 3,
  //   "employeesSize": 308000,
  //   "employeesScore": 4,
  //   "noCountriesPresence": 79,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.19,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.36,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.15,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.27,
  //   "mECAAScore": 2,
  //   "indiaPresenceTotalPresence": 0.01,
  //   "indiaScore": 1,
  //   "corpObjective":`Siemens strives to secure long term value through accelerated growth and firm profitability with a simplified company structure. Under its Vision 2020+ strategy, the company intends to give more entrepreneurial freedom to individual businesses under its Siemens brand for heightening their focus on their respective markets.
  //   The company's four strategic priorities include: 
  //   -Customer impact to anticipate the needs of customer
  //   -Technology with purpose to develop innovative technology
  //   -Empowerment of its customers; and 
  //   -Growth mindset to continue learning and being adaptable to change.
  //   --Its Mobility’s R&D aims for the development of efficient vehicle platforms with optimized lifecycle cost and maximum customization flexibility; eco-friendly, alternative power supplies for trains (batteries, hydrogen, dual mode) and trucks (eHighway). The company seeks to strengthen its portfolio by investing in growth fields such as IoT integration services, distributed energy management, and infrastructure solutions for electric mobility.`,
  //   "sumGeoSplit": 7,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 3.5,
  //   "relevantICTSpend2022": 850,
  //   "relevantICTSpend2023": 910.35,
  //   "relevantICTSpend2024": 979.53,
  //   "relevantICTSpend2025": 1059.85,
  //   "relevantICTSpend2026": 1154.18,
  //   "averageRelevantICTSpend": 1025.98,
  //   "americasPortionICTSpend": 0.29,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend": 0.48,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.23,
  //   "aPACPortionICTSpendScore": 2,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 5,
  //   "iCTSplitRegionWiseScore": 3,
  //   "cumulativeRelevantICTSpending": 2739.88,
  //   "relevantICTPercentileFY24": 0.73,
  //   "relevantICTPercentileRankingFY25": 0.73,
  //   "relevantICTPercentileRankingFY26": 0.71,
  //   "averageRelevantICTPercentileRanking": 0.72,
  //   "strengthICTSpendScore": 3,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.26,
  //   "referentialWalletShareScore": 3,
  //   "industryCAGR": 0.079,
  //   "industryCAGRScore": 2,
  //   "revenue": 1.82,
  //   "historicRevenueScore": 1,
  //   "noPortfoliosSold": 4,
  //   "portfolioSoldScore": 4,
  //   "portfolioSoldDetails":"Cloud, Network, UCC, Mobility & IoT, Security",
  //   "noProductssold": 11,
  //   "productsSoldDetails":"ILL,Ethernet,NPL Lease,InstaCC,Global SIP Connect,MOVE,MSS,IZO Private Connect,Colo - INTL,International IP,CISCO Powered Solution",
  //   "productsSoldScore": 4,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 1,
  //   "borderlessGrowth":"Significant expansion activities of 2022 for Siemens include:\n\nSiemens completed the acquisition of UK-based consulting company Vendigital, which will become part of Siemens Advanta, the professional services business unit of Siemens (Jan23)\n\n-\tThe deal is expected to complement Siemens Advantas digital and strategic consulting service capabilities for industrial customers. The companys 100 employees are serving blue chip clients applying their expertise in data-led cost transformation, with a focus on supply chain management, procurement, cost and value engineering and operating strategy\n\nSiemens Smart Infrastructure (SI), the frontrunner in digital buildings, has completed the acquisition of Brightly Software, a leading US-based SaaS provider of asset and maintenance management solutions. The acquisition elevates SI to a leading position in the software market for buildings and built infrastructure (Aug22)\n\nExpanded its portfolio in the field of innovative predictive maintenance and asset intelligence with the acquisition of Senseye (Jun22)\n\nCreation of cybersecurity offering with the official inauguration of the Critical Infrastructure Defense Center (CIDC) in Fredericton, New Brunswick, Canada. The center is the first facility of its kind in the Siemens realm dedicated to Critical Infrastructure Protection (CIP) focused on Operations Technology (OT) (Apr22)\n\n-\tThe team of cyber experts based in Fredericton will support cyber and physical security needs of Canada as well as projects in the US, Europe and the Middle East",
  //   "enhanceProductivityEfficiency":"As of September 30, 2021, Siemens had around 303,000 employees (As pr the companys latest annual report)\n\nIn 2022, the Company recruited key domain experts in growth verticals, sales, engineering and digital domains in line with market requirements. It also focused on competency development in niche technical skills, leadership readiness as well as upskilling of people engaged in production and engineering in order to build a flexible and competitive workforce. Among the learning and development initiatives were AI-enabled learning that empower employees to build capabilities aligned to their career goals and learning aspirations",
  //   "deliverCustomerExperienceProductInnovation":"The  company has a good response time to its customers queries. It also has 24\/7 whistleblower hotline, Tell Us through which any compliance violations including potential cases can be notified. This is available for employees, directors, as well as external stakeholders. It is operated by a provider that is independent of Siemens to enable receipt of anonymous as well as protected information to be passed on without any bias or any sort of retaliation against whistleblowers",
  //   "managingRisks":"Siemens had discovered and shipped firmware updates to address a severe vulnerability in its SIMATIC S7-1200 and S7-1500 programmable logic controllers (PLCs) that could be exploited by a malicious actor to remotely gain access to protected areas of the memory and achieve unrestricted and undetected code execution (2021)\n\n-\tThe memory protection bypass vulnerability, tracked as CVE-2020-15782 (CVSS score: 8.1), was discovered by operational technology security company Claroty \n\n-\tAccording to Siemens, an unauthenticated, remote attacker with network access to TCP port 102 could potentially write arbitrary data and code to protected memory areas or read sensitive data to launch further attacks",
  //   "buildAgility":"Siemens very recently issued a digital bond, in accordance with Germanys Electronic Securities Act (Gesetz �ber elektronische Wertpapiere, eWpG). Worth EUR 60 million, it has a maturity of one year and is underpinned by a public blockchain. Issuing the bond on a blockchain offers several benefits compared to previous processes. For instance, it makes paper-based global certificates and central clearing unnecessary (Jan23)\n\nSiemens Digital Industries Software and AWS expanded their collaboration, which combines Siemens deep industry expertise with cloud services from AWS to help industrial companies accelerate digital transformation in the cloud. Together, AWS and Siemens plan to drive adoption of Siemens Xcelerator as a Service and make Siemens Xcelerator portfolio of integrated software, services, and application development platform more accessible, scalable, and flexible (Nov21)",
  //   "pOVScore": 3,
  //   "firmographicsScore": 3.40,
  //   "iCTSpend": 2.80,
  //   "billingRelationship": 3.40,
  //   "intent": 1,
  //   "pastPerformance": 3.40,
  //   "futurePotential": 2.26,
  //   "accountPotentialityScore": 3.05,
  //   "businessPotentiality":"Excellent Prospect"
  //   },
  //   {
  //   "accountName":"Hitachi ABB Power Grids, Energy  Ltd",
  //   "hQ":"Cont. EU",
  //   "industry":"Energy",
  //   "industryGD":"Manufacturing",
  //   "latestRevenue": 610,
  //   "americasRevenue": 0.1,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.13,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.77,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 3,
  //   "revenueGeoSplitScore": 1,
  //   "revenueScore": 1,
  //   "finalRevenueScore": 1,
  //   "employeesSize": 40000,
  //   "employeesScore": 1,
  //   "noCountriesPresence": 69,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.17,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.59,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.171875,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.02,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.05,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 7,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 3.5,
  //   "relevantICTSpend2022": 5.2,
  //   "relevantICTSpend2023": 5.50,
  //   "relevantICTSpend2024": 5.84,
  //   "relevantICTSpend2025": 6.24,
  //   "relevantICTSpend2026": 6.70,
  //   "averageRelevantICTSpend": 6.07,
  //   "americasPortionICTSpend": 0.1,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.13,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.77,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 3,
  //   "iCTSplitRegionWiseScore": 1,
  //   "cumulativeRelevantICTSpending": 16.55,
  //   "relevantICTPercentileFY24":0.06,
  //   "relevantICTPercentileRankingFY25":0.06,
  //   "relevantICTPercentileRankingFY26":0.06,
  //   "averageRelevantICTPercentileRanking": 0.06,
  //   "strengthICTSpendScore": 1,
  //   "referentialWalletShare": 0.30,
  //   "referentialWalletPercentileRanking": 0.95,
  //   "referentialWalletShareScore": 1,
  //   "industryCAGR": 0.066,
  //   "industryCAGRScore": 1,
  //   "revenue": 0.08,
  //   "historicRevenueScore": 1,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Security, Network, UCC",
  //   "noProductssold": 5,
  //   "productsSoldDetails":"MSS, VPN, SDWAN, Global SIP Connect, Microsoft Cloud Solution",
  //   "productsSoldScore": 2,
  //   "ageRelationship": 4,
  //   "ageScore": 1,
  //   "intentScore": 1,
  //   "borderlessGrowth":"Hitachi Energy inaugurated a new high-voltage direct current (HVDC) and power quality factory in Chennai. These pioneering solutions are key for growth in transmission, especially for the integration of renewables and electrical grid stability. The new factory will manufacture advanced power electronics for HVDC Light?, HVDC Classic, and STATCOM, together with MACH' control and protection system, the brain behind our advanced transmission and power quality solutions. It will deliver advanced solutions to support the acceleration of the energy transition, enabling Hitachi Energy to increase its production capacity.(Feb'23)\nHitachi Energy India launched its third factory in Karnataka, with a land spread of 5,000 sq meters, and will serve customers in power utilities, industries, renewable energy, and rail segments. It has invested close to �100 crore in building up the new facility. Hitachi Energy expects to double its existing power quality products capacity from 10,000 to 22,000 megavolt amperes of reactive power (MVAR) through its latest factory in Bengaluru. (Aug'22)\nHitachi Energy India, formerly ABB Power, is betting big on growth from from new data centres, electrification of railways, and implementation of renewable energy projects. Hitachi Energy also plans to make India an export hub and has set a target of exporting more than a quarter of its production in India, and it has already reached 25%. The company is also counting on new data centers and railways to drive growth (Feb'22)\n",
  //   "enhanceProductivityEfficiency":"Hitachi Energy will invest $37 million to expand its operation in Halifax County. The company will add 26,000 square feet to its facility for a new production line for the manufacture of larger transformers specifically to support the utility and renewable energy markets, which will create 165 new jobs (Oct'22)",
  //   "deliverCustomerExperienceProductInnovation":null,
  //   "managingRisks":null,
  //   "buildAgility":"Hitachi Energy has announced the launch of its new TRO600 series wireless routers with 5G capability, which are purpose-built to help industrial and utility customers achieve high reliability and resiliency in mission-critical operations. With the integration of 5G technology, Hitachi Energys TRO600 series routers enable a scalable, flexible and secure, hybrid wireless communication architecture. \nHitachi Energy and Schneider Electric have entered into a collaboration to provide greater customer value and accelerate the energy transition.This new collaboration builds on the trusted track record, global footprint, and extensive experience of both these sustainable energy technology leaders in delivering projects for renewables, data centers, mining, and other industry segments. Both companies expect this collaborative ecosystem to ensure benefits for customers across their operational life cycle, including a more holistic offering, strengthened supply chain and enhanced efficiencies.",
  //   "pOVScore": 3,
  //   "firmographicsScore": 2,
  //   "iCTSpend": 1,
  //   "billingRelationship": 1.8,
  //   "intent": 1,
  //   "pastPerformance": 1.9,
  //   "futurePotential": 1.66,
  //   "accountPotentialityScore": 1.85,
  //   "businessPotentiality":"Fair Prospect"
  //   },
  //   {
  //   "accountName":"BLOOMBERG",
  //   "hQ":"Americas",
  //   "industry":"BFSI",
  //   "industryGD":"Media",
  //   "latestRevenue": 11600,
  //   "americasRevenue": 0.58,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.12,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.29,
  //   "aPACRevenueScore": 2,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 1,
  //   "finalRevenueScore": 1.5,
  //   "employeesSize": 19000,
  //   "employeesScore": 1,
  //   "noCountriesPresence": 20,
  //   "countriesScore": 1,
  //   "americaspresenceTotalPresence": 0.58,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.06,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.25,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.06,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.03,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 6,
  //   "geoSplitScore": 2,
  //   "totalGeoSpreadScore": 1.5,
  //   "relevantICTSpend2022": 42,
  //   "relevantICTSpend2023": 44.68,
  //   "relevantICTSpend2024": 47.72,
  //   "relevantICTSpend2025": 51.25,
  //   "relevantICTSpend2026": 55.35,
  //   "averageRelevantICTSpend": 49.75,
  //   "americasPortionICTSpend": 0.58,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.12,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.29,
  //   "aPACPortionICTSpendScore": 2,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 134.41,
  //   "relevantICTPercentileFY24": 0.12 ,
  //   "relevantICTPercentileRankingFY25": 0.12 ,
  //   "relevantICTPercentileRankingFY26": 0.12 ,
  //   "averageRelevantICTPercentileRanking": 0.12,
  //   "strengthICTSpendScore": 1,
  //   "referentialWalletShare": 0.03,
  //   "referentialWalletPercentileRanking": 0.89,
  //   "referentialWalletShareScore": 1,
  //   "industryCAGR": 0.072,
  //   "industryCAGRScore": 2,
  //   "revenue": 8.24,
  //   "historicRevenueScore": 3,
  //   "noPortfoliosSold": 2,
  //   "portfolioSoldScore": 2,
  //   "portfolioSoldDetails":"Network, UCC",
  //   "noProductssold": 6,
  //   "productsSoldDetails":"NPL Lease,ILL,Ethernet,International IP,VPN,Global SIP Connect",
  //   "productsSoldScore": 2,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 1,
  //   "borderlessGrowth":"Bloombergs expansion plans are multidirectional. The company expanded coverage of cryptocurrency data on the Bloomberg Terminal to include the top 50 crypto assets, including Bitcoin, Ethereum, Binance Coin, XRP, Solana and more (Jun'22)\n\n- Bloomberg has been helping clients navigate the cryptocurrency space for almost a decade and began providing Bitcoin prices on the Bloomberg Terminal in 2013. With the growth of institutional interest in investment strategies involving cryptos, in 2018 Bloomberg expanded the scope of available instruments to 10, and now to the top 50 \n\nBloomberg launched a new venture in the UK, Bloomberg UK, as part of a wider international strategy (May'22)\n\n- This is a new cross-platform editorial brand dedicated to digital-first business and financial news for modern British audiences\n\n- Bloomberg UK plans to hire in the region and has launched a standalone website, a weekly video series, a podcast and new event series\n\nBloomberg entered a deal to take an additional 191,000 square feet at SL Greens 919 Third Avenue, United States (Dec'21)\n\n- Bloomberg will occupy the 28th to 33rd floors of the Midtown office tower and will have more than 748,000 sqft. at the building once its expansion is complete",
  //   "enhanceProductivityEfficiency":"The company is planning to hire ~500 employees altogether across experienced hires, students and recent graduates, internships, apprenticeships, and early engagement",
  //   "deliverCustomerExperienceProductInnovation":"Although Bloomberg's customer service teams are available 24 hours a day, 7 days a week, 365 days a year, the company lags behind in terms of following aspects:\n\n- No call-back facility for some of its businesses\n\n- Average on-call wait-time of ~3 minutes",
  //   "managingRisks":null,
  //   "buildAgility":"Bloombergs digital investments are also multifaceted. In terms of cloud strategy the company partnered with Google Cloud to enable mutual customers to easily access B-PIPE, Bloombergs real-time market data feed, to power front, middle and back-office applications and systems for trading, execution, and risk management (Mar'22)\n\n- B-PIPE is a consolidated market data feed for enterprise use that offers global real-time access to comprehensive, consolidated market data with industry-leading data normalization and intelligence, including access to 35 million instruments, over 330 exchanges and 80 billion ticks a day\n\n- Enabling access to B-PIPE through Google Clouds secure, sustainable, and scalable infrastructure can allow mutual customers to make investing decisions faster\n\nBloomberg also leveraged AWS to make its Data License content available to clients, enabling clients globally to receive content cloud-natively and dramatically reducing data on-boarding time (Sep'21)\n\n- Building upon Bloombergs existing relationship with AWS and the successful launch of its real-time data service, B-PIPE, on the cloud, Data License clients now have the cloud-native ability to receive Bloomberg OneData content, including reference, pricing, and regulatory data, as well as research, corporate actions and alternative data for over 50 million securities and 30 thousand fields\n\n- Availability of Data License content on cloud with AWS will complement Bloombergs existing solutions, including Enterprise Access Point and the Hypermedia API\n\nBesides, Bloomberg also marked its position in using Blockchain technology by collaborating with Elwood Technologies to enhance institutional cryptocurrency capabilities (Feb'22)\n\n- The integration combines Elwoods institutional cryptocurrency trading capabilities with Bloombergs data, analytics, and workflow tools, enabling the financial institutions and investment managers on the AIM platform to capture and manage their crypto investments alongside the rest of their portfolio for a unified investment process\n\nIn addition to this, the company has also been leveraging AI and analytics consistently since 2020\n",
  //   "pOVScore": 3,
  //   "firmographicsScore": 1.41,
  //   "iCTSpend": 1.4,
  //   "billingRelationship": 2.6,
  //   "intent": 1,
  //   "pastPerformance": 2,
  //   "futurePotential": 1.8,
  //   "accountPotentialityScore": 2,
  //   "businessPotentiality":"Fair Prospect"
  //   },
  //   {
  //   "accountName":"Intel Corporation",
  //   "hQ":"Americas",
  //   "industry":"IT\/ITeS",
  //   "industryGD":"Hardware",
  //   "latestRevenue": 63054,
  //   "americasRevenue": 0.26,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue": 0.18,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.56,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2.5,
  //   "employeesSize":121100,
  //   "employeesScore": 4,
  //   "noCountriesPresence": 63,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.22,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.43,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.23,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.04,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.05,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 7,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 3.5,
  //   "relevantICTSpend2022": 519,
  //   "relevantICTSpend2023": 557.92,
  //   "relevantICTSpend2024": 602.55,
  //   "relevantICTSpend2025": 654.37,
  //   "relevantICTSpend2026": 715.23,
  //   "averageRelevantICTSpend": 632.52,
  //   "americasPortionICTSpend": 0.26,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend": 0.18,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.56,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 1679.484,
  //   "relevantICTPercentileFY24": 0.53,
  //   "relevantICTPercentileRankingFY25": 0.48,
  //   "relevantICTPercentileRankingFY26": 0.48,
  //   "averageRelevantICTPercentileRanking": 0.50,
  //   "strengthICTSpendScore": 3,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.48,
  //   "referentialWalletShareScore": 3,
  //   "industryCAGR": 0.083,
  //   "industryCAGRScore": 3,
  //   "revenue": 5.62,
  //   "historicRevenueScore": 2,
  //   "noPortfoliosSold": 2,
  //   "portfolioSoldScore": 2,
  //   "portfolioSoldDetails":"Network, UCC",
  //   "noProductssold": 5,
  //   "productsSoldDetails":"ILL,Ethernet,IPL Lease,NPL Lease,Global SIP Connect",
  //   "productsSoldScore": 2,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 2,
  //   "borderlessGrowth":"Extending geographic footprint and acquiring entities that complement its portfolio\/growth are Intels core expansion strategies. The company marked 5 significant acquisition strategies in 2022 alone which were aimed at advancing different operating divisions of the company\n\nIn order to advance its support of the oneAPI ecosystem, the company completed the acquisition of Codeplay Software, a company providing cross-architecture open standards-based developer technologies (Jun22). This acquisition bolsters both companies commitment to open collaboration and standards  particularly driving the adoption of SYCL and the oneAPI ecosystem\n\nIntel had also acquired Siru Innovations, a Finnish firm focused on developing software and silicon building blocks, known as IP, for GPUs made by other companies. The Siru team will join Intel's fledgling Accelerated Computing Systems and Graphics Group (May22)\n\nEarlier in the year to commercialize open-source network technologies, Intel acquired private 5G network provider Ananki (Apr22)\n\nMoreover, Intel Corporation planned to invest more than USD 20 billion to build two new factories and to establish a new epicenter for advanced chipmaking in the Ohio. The investment will help boost production to meet the surging demand for advanced semiconductors, powering a new generation of innovative products from Intel and serving the needs of foundry customers as part of the companys IDM 2.0 strategy (Jan22)\n\n-\tThe initial phase of the project is expected to create 3,000 Intel jobs and 7,000 construction jobs over the course of the build",
  //   "enhanceProductivityEfficiency":"The company increased its employee count from 121,100 employees in 2021 to 131,900 employees in 2022. Moreover, as a part of expansion strategy, the company has onboarding of several employees in pipeline",
  //   "deliverCustomerExperienceProductInnovation":"Although Intel Corporations customer service teams are available 24 hours a day, 7 days a week, 365 days a year, the company lags behind in terms of following aspects:\n\n- No call-back facility for some of its businesses\n\n- Average on-call wait-time of ~164 minutes",
  //   "managingRisks":"\nAs a result of the COVID-19 pandemic, remote work and remote access to the company's systems has increased significantly, which also increases its cybersecurity attack surface\n\nIntel has also seen an increase in cyberattack volume, frequency, and sophistication driven by the global enablement of remote workforces and seeks to detect and investigate unauthorized attempts and attacks against the companys network, products, and services, and to prevent their recurrence where practicable through changes to its internal processes and tools and changes or updates to products and services",
  //   "buildAgility":"Intel and AWS have been associated with a partnership. By leveraging Amazon EC2 instances for SAP HANA in-memory databases, deploying a hybrid cloud with AWS Outposts or VMware Cloud on AWS, or running scaled multi-node HPC with AWS ParallelCluster, Intel Xeon Scalable processors power the largest breadth of computing instances offered by AWS\n\nMoreover, Intel and Microsoft also work together to deploy the Azures latest technologies, toolkits, and optimizations to help ensure that cloud infrastructure runs with exceptional efficiency. Customers benefit from fast time to results and low costs to rent high-performance virtual machines",
  //   "pOVScore": 3,
  //   "firmographicsScore": 3.2,
  //   "iCTSpend": 2.80,
  //   "billingRelationship": 2.40,
  //   "intent": 2,
  //   "pastPerformance": 2.80,
  //   "futurePotential": 2.6,
  //   "accountPotentialityScore": 2.80,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Schneider Electric",
  //   "hQ":"Cont. EU",
  //   "industry":"Capital Goods",
  //   "industryGD":"Utilities",
  //   "latestRevenue": 34179,
  //   "americasRevenue": 0.32,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue": 0.37,
  //   "eMEARevenueScore": 2,
  //   "aPACRevenue": 0.31,
  //   "aPACRevenueScore": 2,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 6,
  //   "revenueGeoSplitScore": 4,
  //   "revenueScore": 2,
  //   "finalRevenueScore": 3,
  //   "employeesSize": 166025,
  //   "employeesScore": 3,
  //   "noCountriesPresence": 116,
  //   "countriesScore": 4,
  //   "americaspresenceTotalPresence": 0.07,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.45,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.15,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.30,
  //   "mECAAScore": 2,
  //   "indiaPresenceTotalPresence": 0.01,
  //   "indiaScore": 1, 
  //   "corpObjective":`Siemens strives to secure long term value through accelerated growth and firm profitability with a simplified company structure. Under its Vision 2020+ strategy, the company intends to give more entrepreneurial freedom to individual businesses under its Siemens brand for heightening their focus on their respective markets.
  //   The company's four strategic priorities include: 
  //   -Customer impact to anticipate the needs of customer
  //   -Technology with purpose to develop innovative technology
  //   -Empowerment of its customers; and 
  //   -Growth mindset to continue learning and being adaptable to change.
  //   --Its Mobility’s R&D aims for the development of efficient vehicle platforms with optimized lifecycle cost and maximum customization flexibility; eco-friendly, alternative power supplies for trains (batteries, hydrogen, dual mode) and trucks (eHighway). The company seeks to strengthen its portfolio by investing in growth fields such as IoT integration services, distributed energy management, and infrastructure solutions for electric mobility.`,
  //   "sumGeoSplit": 7,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 4,
  //   "relevantICTSpend2022": 312,
  //   "relevantICTSpend2023": 334.15,
  //   "relevantICTSpend2024": 359.54,
  //   "relevantICTSpend2025": 389.03,
  //   "relevantICTSpend2026": 423.65,
  //   "averageRelevantICTSpend": 376.59,
  //   "americasPortionICTSpend": 0.32,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend": 0.37,
  //   "eMEAPortionICTSpendScore": 2,
  //   "aPACPortionICTSpend": 0.31,
  //   "aPACPortionICTSpendScore": 2,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 6,
  //   "iCTSplitRegionWiseScore": 4,
  //   "cumulativeRelevantICTSpending": 1005.69,
  //   "relevantICTPercentileFY24": 0.36,
  //   "relevantICTPercentileRankingFY25": 0.36,
  //   "relevantICTPercentileRankingFY26": 0.34,
  //   "averageRelevantICTPercentileRanking": 0.36,
  //   "strengthICTSpendScore": 2,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.65,
  //   "referentialWalletShareScore": 2,
  //   "industryCAGR": 0.079,
  //   "industryCAGRScore": 2,
  //   "revenue": 3.22,
  //   "historicRevenueScore": 2,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Cloud, Network, UCC",
  //   "noProductssold": 11,
  //   "productsSoldDetails":"IDC- Hosting,ILL,IZO Private Connect,VPN,Global SIP Connect,Ethernet,International IP,Microsoft Cloud Solution,MMX,IZO WAN,Colo-INTL",
  //   "productsSoldScore": 4,
  //   "ageRelationship": 14,
  //   "ageScore": 3,
  //   "intentScore": 1,
  //   "borderlessGrowth":"Schneider Electrics recent expansion plan includes an investment in new manufacturing capabilities in a revised El Paso facility in order to address domestic supply chain problems (Mar22)\n\n-\tThe new plant is expected to add 160,000 square feet of manufacturing space and 400 new jobs, making it Schneider's largest facility in the United States. This expansion will add a new building to an existing 576,000 square foot, three-building campus in El Paso that houses 1300 employees\n\nBesides this, the year 2022 marked a significant year for Schneider Electric as the company completed ~5 significant acquisitions. The company acquired EV Connect- an Electric Vehicle charging solution provider to accelerate its growth, empower energy companies by improving EV charging infrastructure (Jun22)\n\nCompleted the acquisition of Aurtra Pty Ltd, an Australia based company focused on innovative sensors and software to monitor, analyze and provide actionable insights for oil transformers (Mar22)\n\nThe company acquired controlling stake in EnergySage (Online comparison-shopping marketplace of solar equipment) to accelerate a shared vision of changing the clean energy market (Feb22)\n\nThe company also acquired start-up climate-tech platform Zeigo to enhance the companys digital capabilities in energy, sustainability, and environmental commodity consulting. The acquisition will complement Schneider Electrics portfolio of clean energy services and solutions and advance the companys digital energy transformation ambitions (Jan22)\n",
  //   "enhanceProductivityEfficiency":"Schneider Electric employees who can perform their roles remotely are able to work from home two days a week from January 2021. Hybrid work is part of New Ways of Working  the companys philosophy on the future of work for individuals and teams. Moreover, for newly onboarded employees as well, Schneider Electric is implementing the same policy",
  //   "deliverCustomerExperienceProductInnovation":"Schneider Electrics customer service lags behind in terms of following aspects:\n\n- No call-back facility for some of its businesses\n\n- Average on-call wait-time of ~4 minutes\n\n- Limited Availability: Mon-Fri 9 AM-5 PM EST\n\nMoreover, the company also frequently launches products for customers end use. The company introduced Schneider Home, a home energy management solution that consists of a home battery for energy storage, a high-power solar inverter and light switches which are managed by the Schneider Home app (Jan23)\n\nIt also introduced APC Smart-UPS Ultra, a 3kW and 5kW 1U single-phase Uninterruptible Power Supply (UPS) for IT professionals and solution providers (Nov22) \n\n\tThe product aims to resolve IT infrastructure related challenges in distributed edge computing environments\nWith these launches, the company needs to upgrade its customer reach as the customers can witness challenges with using this system\n",
  //   "managingRisks":null,
  //   "buildAgility":"Government agencies and public sector organizations in energy and utilities rely on smart solutions to detect, locate, and fix utilities outages faster based on input from their customer contact centers and field crews\n\nOne popular outage management solution (OMS) is Schneider Electrics ArcFM Responder (Responder) OMS. With the shift to AWS Cloud in the public sector, there is a growing demand to deploy and host the Responder solution on AWS and Schneider Electrics Responder solution as well works on AWS",
  //   "pOVScore": 3.5,
  //   "firmographicsScore": 3.40,
  //   "iCTSpend": 2.4,
  //   "billingRelationship": 3.2,
  //   "intent": 1,
  //   "pastPerformance": 3.33,
  //   "futurePotential": 2.33,
  //   "accountPotentialityScore": 3,
  //   "businessPotentiality":"Excellent Prospect"
  //   },
  //   {
  //   "accountName":"Cap Gemini",
  //   "hQ":"Cont. EU",
  //   "industry":"IT\/ITeS",
  //   "industryGD":"Communications & IT",
  //   "latestRevenue":21474,
  //   "americasRevenue": 0.31,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue": 0.63,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.06,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 4,
  //   "finalRevenueScore": 3,
  //   "employeesSize": 358400,
  //   "employeesScore": 4,
  //   "noCountriesPresence": 39,
  //   "countriesScore": 2,
  //   "americaspresenceTotalPresence": 0.15,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.65,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.09,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.01,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.08,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 5,
  //   "geoSplitScore": 1,
  //   "totalGeoSpreadScore": 1.5,
  //   "relevantICTSpend2022": 155,
  //   "relevantICTSpend2023": 166.625,
  //   "relevantICTSpend2024": 179.955,
  //   "relevantICTSpend2025": 195.43,
  //   "relevantICTSpend2026": 213.60,
  //   "averageRelevantICTSpend": 188.90,
  //   "americasPortionICTSpend": 0.31,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend": 0.63,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.06,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 501.58,
  //   "relevantICTPercentileFY24": 0.18,
  //   "relevantICTPercentileRankingFY25": 0.18,
  //   "relevantICTPercentileRankingFY26": 0.18,
  //   "averageRelevantICTPercentileRanking": 0.18,
  //   "strengthICTSpendScore": 1,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.81,
  //   "referentialWalletShareScore": 1,
  //   "industryCAGR": 0.083,
  //   "industryCAGRScore": 3,
  //   "revenue": 8.57,
  //   "historicRevenueScore": 3,
  //   "noPortfoliosSold": 2,
  //   "portfolioSoldScore": 2,
  //   "portfolioSoldDetails":"Network, UCC",
  //   "noProductssold": 12,
  //   "productsSoldDetails":"ILL,Ethernet,IZO WAN,NPL Lease,VPN,InstaCC,Global SIP Connect,CISCO Powered Solution,International IP,Microsoft Cloud Solution,SDWAN,Net Foundry",
  //   "productsSoldScore": 4,
  //   "ageRelationship": 0,
  //   "ageScore": 1,
  //   "intentScore": 1,
  //   "borderlessGrowth":"The company has identified new markets to propel business growth into payments ecosystem\n\nThe company announced purchase agreement to acquire Chappuis Halder & Cie (Chappuis Halder), a global strategy and management consulting firm specializing in the financial services industry (May22)\n\n-\tThe transaction is expected to be completed within the coming months. With Chappuis Halders specific industry focus, this acquisition will strengthen the Groups capabilities to advise banking, wealth management, and insurance clients in North America, Europe and South-East Asia\n\n-\tThe acquisition will also add to the Groups in-demand specialist consulting services in environment, social & governance (ESG) and climate risk strategy\n\nCapgemini Invent partnered with LexisNexis Risk Solutions to explore the evolution of corporate payments in the digital economy with new research (May22)\n\nAdditionally, the company planned to hire 60,000 new employees in India in the FY2023 in addition to 143000 existing employees in India (Apr22)\n\n-\tThe focus is to ensure that the India unit is aligned with the global plans of repositioning the company as a hub of engineering R&D, operational technology, and IT",
  //   "enhanceProductivityEfficiency":"Capgemini leverages the new hybrid working model to help its people meet their career expectations and further enhance their experience, by providing them with borderless and more diverse work opportunities. Through a global digital platform, Capgemini team members are empowered to express their aspirations",
  //   "deliverCustomerExperienceProductInnovation":null,
  //   "managingRisks":null,
  //   "buildAgility":"The company is investing into digitization to strengthen the product portfolio and be future ready with focus on digital solutions based on cloud\n\nIn 2022, the company launched Cloud Digital Experience Centre in Bengaluru that demonstrates how emerging cloud technologies, proprietary tools, and AI and automation can help clients create new possibilities for their business\n\nMoreover, the company also has plans to increase the number of centres of excellence in India in 2022 to focus on technologies like IoT, smart factory, and intelligent supply chain\n\nIn Mar 2021, Capgemini strengthened Its strategic partnership with Microsoft in North America\n\nThis expanded initiative will help customers accelerate their critical digital transformation efforts, support their journey to the cloud and build enterprise resilience\n\nCapgemini will also roll-out the North America-focused collaboration a comprehensive portfolio of services in applications, cloud technologies and cloud managed services\n",
  //   "pOVScore": 3.5,
  //   "firmographicsScore": 2.6,
  //   "iCTSpend": 1.6,
  //   "billingRelationship": 2.80,
  //   "intent": 1,
  //   "pastPerformance": 2.7,
  //   "futurePotential": 2.0,
  //   "accountPotentialityScore": 2.50,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Smith&Nephew",
  //   "hQ":"UKI",
  //   "industry":"Health Care Equipment & Services",
  //   "industryGD":"Medical Devices",
  //   "latestRevenue": 5212,
  //   "americasRevenue": 0.17,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.57,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.25,
  //   "aPACRevenueScore": 2,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 1,
  //   "finalRevenueScore": 1.5,
  //   "employeesSize": 18000,
  //   "employeesScore": 1,
  //   "noCountriesPresence": 53,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.17,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.36,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.24,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.20,
  //   "mECAAScore": 2,
  //   "indiaPresenceTotalPresence": 0.014,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 8,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 3.5,
  //   "relevantICTSpend2022": 20.40,
  //   "relevantICTSpend2023": 21.80,
  //   "relevantICTSpend2024": 23.39,
  //   "relevantICTSpend2025": 25.22,
  //   "relevantICTSpend2026": 27.34,
  //   "averageRelevantICTSpend": 24.44,
  //   "americasPortionICTSpend": 0.17,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.57,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.25,
  //   "aPACPortionICTSpendScore": 2,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 65.60,
  //   "relevantICTPercentileFY24": 0.10,
  //   "relevantICTPercentileRankingFY25": 0.10,
  //   "relevantICTPercentileRankingFY26": 0.10,
  //   "averageRelevantICTPercentileRanking": 0.10,
  //   "strengthICTSpendScore": 1,
  //   "referentialWalletShare": 0.07,
  //   "referentialWalletPercentileRanking": 0.91,
  //   "referentialWalletShareScore": 1,
  //   "industryCAGR": 0.076,
  //   "industryCAGRScore": 2,
  //   "revenue": 14.52,
  //   "historicRevenueScore": 4,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Cloud, Network, UCC, Security",
  //   "noProductssold": 10,
  //   "productsSoldDetails":"MSS,ILL,International IP,IZO WAN,VPN,Microsoft Cloud Solution,Global SIP Connect,CISCO Powered Solution, IDC- Hosting,SDWAN",
  //   "productsSoldScore": 4,
  //   "ageRelationship": 7,
  //   "ageScore": 2,
  //   "intentScore": 2,
  //   "borderlessGrowth":"Smith & Nephew established a new high technology-based manufacturing plant in Penang, Malaysia, with an investment of more than USD 100 MM, to primarily support the growth of its Orthopaedics business in the Asia Pacific region (Jun 2022)\n>The establishment is expected to create ~800 local jobs in the areas, such as engineering, manufacturing, and supply chain\nSmith & Nephew plans to establish a new manufacturing and R&D facility in Hull, UK with an investment of more than USD 100 MM, to strengthen its Advanced Wound Management business (Jun 2022)\n>The facility will enable the development of new technologies via advanced laboratories and the production of high-technology products\n>Further, the facility is expected to be operational in 2024\nPlans to establish a new distribution centre in Gothenburg, Sweden, to manage product loans, services, and repair across the Nordic region, to strengthen its operations (Jan 2022)",
  //   "enhanceProductivityEfficiency":"To help secure the companys wealth of data and sensitive intellectual property, Smith+Nephew turned to Microsoft 365 E5 in part because it offered a cost-effective, interoperable suite of services that are easy to manage and highly secure. Smith+Nephew mandated that employees register their mobile devicesapproximately 15,000 of themwith Microsoft Intune. Intune is part of the Microsoft Endpoint Manager platform that also includes Microsoft Configuration Manager. With endpoints registered, managed, and better protected from threats, Smith+Nephew promotes a unified and highly secure mobile environment for remote employees.",
  //   "deliverCustomerExperienceProductInnovation":"Smith & Nephew partnered with Rods&Cones (a Netherlands-based IT services provider) to provide smart surgery glasses and digital remote assistance to its surgeon and other healthcare professional customers, to enhance its ability to offer technical support for the effective use of its products and better serve its customers (Jul 2022)\n>The smart surgery glasses enable Smith & Nephews representatives to see through the eyes of the healthcare professional using them, enabling continuous remote support\nSmith & Nephew launched a clinical support app called WOUND COMPASS, which is a digital tool for healthcare professionals that aids wound assessments and reduces practice variation, as practice variation negatively impacts clinical outcomes in chronic wound patients (Jul 2022)\n>The app categorises wounds by location on the body, wound type, and wound appearance and provides guidance on treatment, products, and when to consult a specialist",
  //   "managingRisks":null,
  //   "buildAgility":"Smith & Nephew partnered with Rods&Cones (a Netherlands-based IT services provider) to provide smart surgery glasses and digital remote assistance to its surgeon and other healthcare professional customers, to enhance its ability to offer technical support for the effective use of its products and better serve its customers (Jul 2022)\n>The smart surgery glasses enable Smith & Nephews representatives to see through the eyes of the healthcare professional using them, enabling continuous remote support\n",
  //   "pOVScore": 2.5,
  //   "firmographicsScore": 2.2,
  //   "iCTSpend": 1.4,
  //   "billingRelationship": 3.4,
  //   "intent": 2,
  //   "pastPerformance": 2.8,
  //   "futurePotential": 1.96,
  //   "accountPotentialityScore": 2.35,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Maersk",
  //   "hQ":"Cont. EU",
  //   "industry":"Transportation & Logistics",
  //   "industryGD":"Travel & Logistics",
  //   "latestRevenue": 81529,
  //   "americasRevenue": 0.31,
  //   "americasRevenueScore": 2,
  //   "eMEARevenue":null,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue":null,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue": 0.69,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2.5,
  //   "employeesSize": 85375,
  //   "employeesScore": 2,
  //   "noCountriesPresence": 155,
  //   "countriesScore": 4,
  //   "americaspresenceTotalPresence": 0.27,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.39,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.15,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.14,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.03,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 6,
  //   "geoSplitScore": 2,
  //   "totalGeoSpreadScore": 3,
  //   "relevantICTSpend2022": 664,
  //   "relevantICTSpend2023": 721.76,
  //   "relevantICTSpend2024": 788.89,
  //   "relevantICTSpend2025": 866.20,
  //   "relevantICTSpend2026": 957.15,
  //   "averageRelevantICTSpend": 833.50,
  //   "americasPortionICTSpend": 0.31,
  //   "americasPortionICTSpendScore": 2,
  //   "eMEAPortionICTSpend":null,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend":null,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend": 0.69,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 2174.66,
  //   "relevantICTPercentileFY24": 0.63,
  //   "relevantICTPercentileRankingFY25": 0.63,
  //   "relevantICTPercentileRankingFY26": 0.6,
  //   "averageRelevantICTPercentileRanking": 0.63,
  //   "strengthICTSpendScore": 3,
  //   "referentialWalletShare": 0.002,
  //   "referentialWalletPercentileRanking": 0.38,
  //   "referentialWalletShareScore": 3,
  //   "industryCAGR": 0.096,
  //   "industryCAGRScore": 4,
  //   "revenue": 10.05,
  //   "historicRevenueScore": 4,
  //   "noPortfoliosSold": 2,
  //   "portfolioSoldScore": 2,
  //   "portfolioSoldDetails":"Network, UCC",
  //   "noProductssold": 7,
  //   "productsSoldDetails":"ILL,VPN,Global SIP Connect,InstaCC,IZO WAN,CISCO Powered Solution,SDWAN",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 14,
  //   "ageScore": 3,
  //   "intentScore": 1,
  //   "borderlessGrowth":"Maersk is exponentially expanding its warehousing capabilities across the world. In 2022, the company commenced ~10 warehouse expansion plans. In December 2022, Maersk opened a new warehouse in Cajamar in the state of Sao Paulo, Brazi. This new facility is part of Maersks transformation journey in Latin America, connecting and simplifying its customers supply chains to help them grow and thrive\n\nThe company launched another 560,000 sq. ft. Integrated Logistics Park at Port Qasim in Pakistan that will cater to storage requirements of cargo from retail & lifestyle, Fast Moving Consumer Goods (FMCG), automotive and technology sectors (Nov22)\n\nThe company opened a specialized warehouse for electric car batteries and expanded its offering as a preferred logistics partner for the Central European automotive industry and original equipment manufacturers (OEMs) (Nov22)\n\nIn addition to this, Maersk expanded warehouse operations in India, Dubai and Latin America in 2022\n\nThe company also completed the acquisition of LF Logistics, a Hong Kong-based contract logistics company, with premium capabilities within omnichannel fulfilment services, e-commerce, and inland transport in the Asia-Pacific region. As consequence, LF Logistics will be rebranded to Maersk (Aug22)\n\nMaersk also acquired Senator International, a well-renowned global company in freight forwarding enabling Maersk to offer an even wider range of products and the ability to provide flexible and integrated logistics solutions to our customers, allowing them to speed up or slow down cargo depending on their changing supply chain needs (Jun22)",
  //   "enhanceProductivityEfficiency":"The company increased its workforce from 95,000 employees in 2021 to 110,000+ employees in 2022 as per the companys latest annual filings\n\nFor selected employees, Maersk if also offering hybrid working model",
  //   "deliverCustomerExperienceProductInnovation":"Maersk has plans to enhance customer experience with brand-new Southeast Asia to Australia network. The company unveiled its new Southeast Asia to Australia network, designed to improve schedule reliability and boost supply chain resilience for the region. Putting customers and their needs first, this new network will improve port coverage and offer greater protection against congestion and disruptions (Jan23)\n\nTherefore, for its apps that are connect customers across various regions need advanced invoicing and interaction features and looks forward to leveraging digitalization to enable smooth CX",
  //   "managingRisks":null,
  //   "buildAgility":"According to global CIO of Maersks APM Terminals business, the company is embracing cutting-edge technologies to accelerate and fortify the global supply chain, working with technology giants to implement edge computing, private 5G networks, and thousands of IoT devices at its terminals to elevate the efficiency, quality, and visibility of the container ships Maersk uses to transport cargo across the oceans\n\nMaersk moved to edge computing following a major cloud migration performed just a few years ago (Dec22)\n\nThe company is working closely with Microsoft on the evolving edge infrastructure, which will be key in many industries requiring fast access to data, such as industrial and manufacturing sectors\n\nMoreover, as supply chain and logistics forms integral and core part of Maersks operations, the companys digital strategies are centred around optimizing supply chain processes. Owing to this, the company chose technology solution from Verity for warehouse inventory management (Jan23)\n\nBesides this, the company also leverages AI\/ML, Analytics, Automation, IoT, Digital Twin, Business Intelligence to optimise workflows for speed and consistency",
  //   "pOVScore": 3,
  //   "firmographicsScore": 2.6,
  //   "iCTSpend": 3,
  //   "billingRelationship": 3.00,
  //   "intent": 1,
  //   "pastPerformance": 2.80,
  //   "futurePotential": 2.33,
  //   "accountPotentialityScore": 2.8,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Avis Budget Group",
  //   "hQ":"Americas",
  //   "industry":"Transportation & Logistics",
  //   "industryGD":"Business and Consumer Services",
  //   "latestRevenue": 9313,
  //   "americasRevenue": 0.81,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.15,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.04,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 3,
  //   "revenueGeoSplitScore": 1,
  //   "revenueScore": 1,
  //   "finalRevenueScore": 1,
  //   "employeesSize": 21000,
  //   "employeesScore": 1,
  //   "noCountriesPresence": 180,
  //   "countriesScore": 4,
  //   "americaspresenceTotalPresence": 0.29,
  //   "americasScore": 2,
  //   "europePresenceTotalPresence": 0.47,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.22,
  //   "aPACScore": 2,
  //   "mECAAPresenceTotalPresence": 0.00,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.00,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 7,
  //   "geoSplitScore": 4,
  //   "totalGeoSpreadScore": 4,
  //   "relevantICTSpend2022": 82,
  //   "relevantICTSpend2023": 88.47,
  //   "relevantICTSpend2024": 95.20,
  //   "relevantICTSpend2025": 102.91,
  //   "relevantICTSpend2026": 111.76,
  //   "averageRelevantICTSpend": 99.58,
  //   "americasPortionICTSpend": 0.81,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.15,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.04,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 3,
  //   "iCTSplitRegionWiseScore": 1,
  //   "cumulativeRelevantICTSpending": 265.68,
  //   "relevantICTPercentileFY24": 0.14 ,
  //   "relevantICTPercentileRankingFY25": 0.14 ,
  //   "relevantICTPercentileRankingFY26": 0.14 ,
  //   "averageRelevantICTPercentileRanking": 0.14 ,
  //   "strengthICTSpendScore": 1,
  //   "referentialWalletShare": 0.01,
  //   "referentialWalletPercentileRanking": 0.87,
  //   "referentialWalletShareScore": 1,
  //   "industryCAGR": 0.084,
  //   "industryCAGRScore": 3,
  //   "revenue": 0,
  //   "historicRevenueScore": 1,
  //   "noPortfoliosSold": 0,
  //   "portfolioSoldScore": 1,
  //   "portfolioSoldDetails":null,
  //   "noProductssold": 0,
  //   "productsSoldDetails":null,
  //   "productsSoldScore": 1,
  //   "ageRelationship": 0,
  //   "ageScore": 1,
  //   "intentScore": 1,
  //   "borderlessGrowth":"Expanded the network of its car rental operations to The Connecticut Airport Authority's newly opened ground transportation center at Bradley International Airport to simplify and enhance the customer's rental car experience. Further, it also extended its services to The Hawaii Department of Transportation's Consolidated Rent-A-Car (Conrac) facility (Jul 2022)\nAvis Budget Group collaborated with Asco Motors, a subsidiary of Toyota Groups Trading arm, to establish a new car rental franchise in Nadi (Fiji), Payless Car Rental, with an aim to establish its market presence in the region for serving the increasing demand for rental (Jun 2022)",
  //   "enhanceProductivityEfficiency":null,
  //   "deliverCustomerExperienceProductInnovation":"Avis Budget Group plans to expand its Avis QuickPass offering, a contactless and free service integrated into its app that allows customers to expedite the vehicle rental experience. The service is available at multiple airports and the company plans to further deploy it at most of its key airports (May 2022)\n>Avis QuickPass enables customers to book rides and access automated gates at facilities by providing a QR code in the app\nExpanded the network of its car rental operations to The Connecticut Airport Authority's newly opened ground transportation center at Bradley International Airport to simplify and enhance the customer's rental car experience. Further, it also extended its services to The Hawaii Department of Transportation's Consolidated Rent-A-Car (Conrac) facility (Jul 2022)\n>Further, the company's connected car technology enables the customers to complete their rentals through an automated way",
  //   "managingRisks":null,
  //   "buildAgility":"Avis Budget Group plans to invest on improving its systems & operations and on its electric vehicle capabilities. Further, it also plans to strengthen its data intelligence and technological capabilities for supporting new lines of business\n",
  //   "pOVScore": 2,
  //   "firmographicsScore": 2.2,
  //   "iCTSpend": 1.41,
  //   "billingRelationship": 1,
  //   "intent": 1,
  //   "pastPerformance": 1.6,
  //   "futurePotential": 1.46,
  //   "accountPotentialityScore": 1.60,
  //   "businessPotentiality":"Fair Prospect"
  //   },
  //   {
  //   "accountName":"SYNNEX Corporation",
  //   "hQ":"Americas",
  //   "industry":"IT\/ITeS",
  //   "industryGD":"IT services",
  //   "latestRevenue": 62344,
  //   "americasRevenue": 0.62,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.33,
  //   "eMEARevenueScore": 2,
  //   "aPACRevenue": 0.05,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 4,
  //   "revenueGeoSplitScore": 2,
  //   "revenueScore": 3,
  //   "finalRevenueScore": 2.5,
  //   "employeesSize": 23500,
  //   "employeesScore": 1,
  //   "noCountriesPresence": 30,
  //   "countriesScore": 2,
  //   "americaspresenceTotalPresence": 1,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 5,
  //   "geoSplitScore": 1,
  //   "totalGeoSpreadScore": 1.5,
  //   "relevantICTSpend2022": 518,
  //   "relevantICTSpend2023": 556.85,
  //   "relevantICTSpend2024": 601.398,
  //   "relevantICTSpend2025": 653.11,
  //   "relevantICTSpend2026": 713.85 ,
  //   "averageRelevantICTSpend": 631.30,
  //   "americasPortionICTSpend": 0.62,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.33,
  //   "eMEAPortionICTSpendScore": 2,
  //   "aPACPortionICTSpend": 0.05,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 4,
  //   "iCTSplitRegionWiseScore": 2,
  //   "cumulativeRelevantICTSpending": 1676.248,
  //   "relevantICTPercentileFY24": 0.51,
  //   "relevantICTPercentileRankingFY25": 0.46,
  //   "relevantICTPercentileRankingFY26": 0.46,
  //   "averageRelevantICTPercentileRanking": 0.48,
  //   "strengthICTSpendScore": 2,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.51,
  //   "referentialWalletShareScore": 2,
  //   "industryCAGR": 0.083,
  //   "industryCAGRScore": 3,
  //   "revenue": 4.07,
  //   "historicRevenueScore": 2,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Cloud, Network, UCC, Security",
  //   "noProductssold": 8,
  //   "productsSoldDetails":"ILL,VPN,Global SIP Connect,Ethernet,Colo - INTL,IDC- Hosting,MSS,CISCO Powered Solution",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 1,
  //   "borderlessGrowth":"The company focuses on expanding by extending solutions aggregation capabilities, launching additional solutions, and expanding its relationships with leading cloud vendors\n\nTD SYNNEX has acquired 16 companies, including 2 in the last 5 years. A total of 3 acquisitions came from private equity firms. TD SYNNEXs largest acquisition to date was in 2021, when it acquired Tech Data for USD 7.2 Bn\n\nTD Synnex recently expanded its enhanced cloud services portfolio in Australia, as part of its regional expansion strategy (Feb23)\n\n-\tFeaturing over 100 types of services across professional and support services, these enhanced cloud services portfolio is aimed at enabling the channel partner community to better capture and capitalise on opportunities related to their cloud business\n\nThe company also expanded its Google Cloud in nearly 60 additional countries throughout Latin America, Europe, and Asia (Dec22)\n\n-\tWith this, TD Synnex plans to build on its global partnership with Google Cloud and expand its relationship to better serve these international markets, some of which did not have access to its solutions as the company has witnessed significant growth opportunities in these markets with its hyperscaler relationships, and expanding its availability to Google Cloud in these countries allow TD Synnex to provide excellent scalability and services to meet existing need\n\nTD SYNNEX also extended its solution distribution capabilities by adding two global Amazon Web Services (AWS) Competencies, making it one of the few AWS Distribution Partners to reach this level of achievement in the AWS Competency program (Nov22)\n\n-\tSpecifically, TD SYNNEX has achieved the AWS Government Competency and AWS Education Competency, as well as important program designations in the AWS Managed Service Provider (MSP) Program, AWS Public Sector Partner (PSP) program, and AWS GovCloud (US) Service Delivery program",
  //   "enhanceProductivityEfficiency":"The companys employee count increased from 22,000 employees in 2021 to 23,500 employees in 2022. Moreover, the company also offers hybrid working model to some of its office employees",
  //   "deliverCustomerExperienceProductInnovation":"TD Synnexs CX lacks presence of LiveChat\/Chatbot feature on its website. The company also leverages digital solutions to enhance its digital offerings to its customers",
  //   "managingRisks":"SYNNEX Corporation witnessed a few instances where outside actors have attempted to gain access, through SYNNEX, to customer applications within the Microsoft cloud environment. These actions could potentially be in connection with the recent cybersecurity attacks of Managed Service Providers, or MSPs (2021)\n\n-\tSYNNEX, in partnership with Microsoft and a leading third-party cybersecurity firm, have been conducting a thorough review of the attack since identified.  SYNNEX internal and external environments remained online throughout the period of attack.  SYNNEX will continue to focus on maintaining secure operations for its customers and their end-user environments",
  //   "buildAgility":"The companys major area of focus for growth in future is to focus on investing in its solutions orchestration platform to further connect and enable IT ecosystem participants. Moreover, as per the company annual filings for year 2022, TD Synnex plans to invest in high-growth technologies such as hybrid cloud, security, analytics\/Internet of Things (IoT), hyperscale infrastructure, and services",
  //   "pOVScore": 2,
  //   "firmographicsScore": 1.8,
  //   "iCTSpend": 2.2,
  //   "billingRelationship": 3,
  //   "intent": 1,
  //   "pastPerformance": 2.4,
  //   "futurePotential": 1.74,
  //   "accountPotentialityScore": 2.2,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Honeywell",
  //   "hQ":"Americas",
  //   "industry":"Capital Goods",
  //   "industryGD":"Manufacturing",
  //   "latestRevenue": 34392,
  //   "americasRevenue": 0.6,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.2,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.2,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 3,
  //   "revenueGeoSplitScore": 1,
  //   "revenueScore": 2,
  //   "finalRevenueScore": 1.5,
  //   "employeesSize": 99000,
  //   "employeesScore": 2,
  //   "noCountriesPresence": 70,
  //   "countriesScore": 3,
  //   "americaspresenceTotalPresence": 0.45,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.25,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.15,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0.07,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.08,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 6,
  //   "geoSplitScore": 2,
  //   "totalGeoSpreadScore": 2.5,
  //   "relevantICTSpend2022": 307,
  //   "relevantICTSpend2023": 325.11,
  //   "relevantICTSpend2024": 345.27,
  //   "relevantICTSpend2025": 368.74,
  //   "relevantICTSpend2026": 396.03,
  //   "averageRelevantICTSpend": 358.79,
  //   "americasPortionICTSpend": 0.6,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.2,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.2,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 3,
  //   "iCTSplitRegionWiseScore": 1,
  //   "cumulativeRelevantICTSpending": 977.38,
  //   "relevantICTPercentileFY24": 0.30,
  //   "relevantICTPercentileRankingFY25": 0.30,
  //   "relevantICTPercentileRankingFY26": 0.30,
  //   "averageRelevantICTPercentileRanking": 0.30,
  //   "strengthICTSpendScore": 2,
  //   "referentialWalletShare": 0.00,
  //   "referentialWalletPercentileRanking": 0.69, 
  //   "referentialWalletShareScore": 2,
  //   "industryCAGR": 0.06,
  //   "industryCAGRScore": 1,
  //   "revenue": 0.37,
  //   "historicRevenueScore": 1,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Security, Network, UCC",
  //   "noProductssold": 10,
  //   "productsSoldDetails":"ILL,Global SIP Connect,CISCO Powered Solution,MSS,Ethernet,International IP,IZO Private Connect,VPN,Microsoft Cloud Solution,IZO WAN",
  //   "productsSoldScore": 4,
  //   "ageRelationship": 15,
  //   "ageScore": 4,
  //   "intentScore": 1,
  //   "borderlessGrowth":"The company announced its plans to invest US$200 million in petrochemicals and the production of green fuels for aircraft in Egypt (Apr'22)\nLaunched a new production facility for oil and gas projects in the Kingdom of Saudi Arabia (KSA). Located in the Royal Commission area of Jubail, the facility includes a 2,000 sq m workshop and more than 1,000 sq m in office space for handling in-kingdom projects, including manufacturing and assembling.\nThe facility will mainly cater to the Saudi Arabian market, GCC countries and in the future it will support other projects across the rest of the world.\nThe facility has been developed as part of a joint venture (JV) partnership (Elster Instromet Saudi Arabia) with Gas Arabian Services to provide a state-of-the-art infrastructure for manufacturing and assembly of natural gas and liquid fuel solutions (Jan'22)\nIn December 2022, the company announced it is expanding its strategic alliance with Nexceris to help make electric vehicles (EVs) safer. In December 2022, the company and RAKBANK entered into a collaboration to improve energy efficiencies and carbon reduction goals.",
  //   "enhanceProductivityEfficiency":null,
  //   "deliverCustomerExperienceProductInnovation":"Honeywell Building Technologies has launched a new catalyst Partner Program (CPP), a customer-centric global framework to better support the growth and success of its system integrator, distributor and original equipment manufacturer (OEM) partners. The new global program streamlines previous channel partner program experiences across the Honeywell Fire, Security and Building Management Systems (BMS) businesses to help improve end customer standard of care and create greater efficiencies through a new digital platform.\nDesigned with the intent to improve customer experience touchpoints and better meet end customers needs, CPP leverages best practices from the previous programs and helps drive business growth for channel partners (Mar'22)",
  //   "managingRisks":"Partnered with Nozomi Networks to deliver more comprehensive, end-to-end cybersecurity for Operational Technology (OT) environment. The partnership aims to offer comprehensive solutions to manage cybersecurity compliance and reduce the risk of downtime due to cyberattacks.\nNozomi Networks' OT & IoT threat and anomaly detection complements the Honeywell Forge Cybersecurity portfolio to help customers identify and respond to cyber threats before they penetrate their OT network. In addition, vulnerability assessment capabilities help customers identify OT devices that can be exploited in cyberattacks. Asset discovery capabilities from Nozomi Networks combine active and passive techniques to safely identify OT and IoT assets.",
  //   "buildAgility":"Partnered with Microsoft to leverage Microsoft Azure cloud platform and connect Microsoft Dynamics 365 to Honeywell Forge, enabling predictive maintenance applications with closed-loop maintenance workflows in the buildings industry. \nPartnered with SAP to create a cloud based solution on Honeywell Forge & SAP cloud platform for improving building performance. Honeywell Forge and the SAP Cloud for Real Estate solution will provide corporate real estate owners and building operators with aggregated financial and operational intelligence for their portfolios\nThe solution will enable customers to benefit from building performance optimization, including reduced carbon footprint and lower energy costs, as well as improved tenant experience\nThe company made a strategic investment in RapidSOS, an emergency response data platform. Through the strategic investment and technology integrations, the Honeywell Connected Life Safety System (CLSS) will link to the RapidSOS emergency response data platform to provide faster, more accurate communications with emergency centers (i.e., 911 agencies). When combined with Honeywell's solutions, RapidSOS technology will securely transmit detailed data about the emergency, such as the type of hazard, severity, and location within the impacted building to emergency response centers (Jan'22)",
  //   "pOVScore": 3.5,
  //   "firmographicsScore": 2,
  //   "iCTSpend": 1.6,
  //   "billingRelationship": 3.2,
  //   "intent": 1,
  //   "pastPerformance": 2.6,
  //   "futurePotential": 2.03,
  //   "accountPotentialityScore": 2.45,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"TJX Europe Limited",
  //   "hQ":"Americas",
  //   "industry":"Retailing",
  //   "industryGD":"Retail",
  //   "latestRevenue": 48500,
  //   "americasRevenue": 0.88,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.11,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.01,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 3,
  //   "revenueGeoSplitScore": 1,
  //   "revenueScore": 2,
  //   "finalRevenueScore": 1.5,
  //   "employeesSize": 340000,
  //   "employeesScore": 4,
  //   "noCountriesPresence": 46,
  //   "countriesScore": 2,
  //   "americaspresenceTotalPresence": 0.47,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.47,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0.05,
  //   "aPACScore": 1,
  //   "mECAAPresenceTotalPresence": 0,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 5,
  //   "geoSplitScore": 1,
  //   "totalGeoSpreadScore": 1.5,
  //   "relevantICTSpend2022": 2.3,
  //   "relevantICTSpend2023": 2.46,
  //   "relevantICTSpend2024": 2.64,
  //   "relevantICTSpend2025": 2.85,
  //   "relevantICTSpend2026": 3.11,
  //   "averageRelevantICTSpend": 2.76,
  //   "americasPortionICTSpend": 0.88,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.11,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.01,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 3,
  //   "iCTSplitRegionWiseScore": 1,
  //   "cumulativeRelevantICTSpending": 7.40,
  //   "relevantICTPercentileFY24": 0.04,
  //   "relevantICTPercentileRankingFY25": 0.04,
  //   "relevantICTPercentileRankingFY26": 0.04,
  //   "averageRelevantICTPercentileRanking": 0.04,
  //   "strengthICTSpendScore": 1,
  //   "referentialWalletShare": 0.67,
  //   "referentialWalletPercentileRanking": 0.97,
  //   "referentialWalletShareScore": 1,
  //   "industryCAGR": 0.078,
  //   "industryCAGRScore": 2,
  //   "revenue": 2.22,
  //   "historicRevenueScore": 1,
  //   "noPortfoliosSold": 1,
  //   "portfolioSoldScore": 1,
  //   "portfolioSoldDetails":"UCC",
  //   "noProductssold": 2,
  //   "productsSoldDetails":"Microsoft Cloud Solution, CISCO Powered Solution",
  //   "productsSoldScore": 1,
  //   "ageRelationship": 3,
  //   "ageScore": 1,
  //   "intentScore": 1,
  //   "borderlessGrowth":"The companys most recent expansion activities include the companys partnership with Synchrony, a premier consumer financial services company. As part of this deal, Synchrony will continue to be the exclusive provider of the TJX Rewards and TJX Rewards MasterCard credit card programs for TJX customers. Qualifying cardholders can continue to access loyalty rewards with a TJX Rewards or TJX Rewards MasterCard credit card for use in T.J. Maxx, Marshalls, HomeGoods, Homesense and Sierra stores, as well as the companys e-commerce sites in the United States",
  //   "enhanceProductivityEfficiency":"As of January, 2022, the company had approximately 340,000 employees an increase of ~7% from 320,000 employees in January, 2021. The company also plans to hire temporary employees in 2023. The company offers positions at a variety of levels in its stores, distribution and fulfilment centres, and offices, as well as many opportunities for Associates to grow and advance\n\nMoreover, the company has implemented flexible\/hybrid\/remote working for a certain portion of its employees and also plans to hire for these roles",
  //   "deliverCustomerExperienceProductInnovation":"Serving multiple regions, TJX has different websites for different regions. Some of these websites lack certain features that could impact its customer base\n\n- Absence of Chatbot\/LiveChat feature\n\n- No call-back facility for certain branches",
  //   "managingRisks":"Nozomi Networks' OT & IoT threat and anomaly detection complements the Honeywell Forge Cybersecurity portfolio to help customers identify and respond to cyber threats before they penetrate their OT network. In addition, vulnerability assessment capabilities help customers identify OT devices that can be exploited in cyberattacks. Asset discovery capabilities from Nozomi Networks combine active and passive techniques to safely identify OT and IoT assets.",
  //   "buildAgility":null,
  //   "pOVScore": 2,
  //   "firmographicsScore": 2,
  //   "iCTSpend": 1.22,
  //   "billingRelationship": 1,
  //   "intent": 1,
  //   "pastPerformance": 1.5,
  //   "futurePotential": 1.41,
  //   "accountPotentialityScore": 1.50,
  //   "businessPotentiality":"Fair Prospect"
  //   },
  //   {
  //   "accountName":"Johnson Controls Inc",
  //   "hQ":"UKI",
  //   "industry":"Capital Goods",
  //   "industryGD":"Manufacturing",
  //   "latestRevenue": 25299,
  //   "americasRevenue": 0.61,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0.18,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0.21,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 3,
  //   "revenueGeoSplitScore": 1,
  //   "revenueScore": 2,
  //   "finalRevenueScore": 1.5,
  //   "employeesSize": 101000,
  //   "employeesScore": 3,
  //   "noCountriesPresence": 150,
  //   "countriesScore": 4,
  //   "americaspresenceTotalPresence": 0.40,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0.42,
  //   "europeScore": 2,
  //   "aPACPresenceTotalPresence": 0.12,
  //   "aPACScore": 0.01,
  //   "mECAAPresenceTotalPresence": 0.01,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0.03,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 5.01,
  //   "geoSplitScore": 2,
  //   "totalGeoSpreadScore": 3,
  //   "relevantICTSpend2022": 149,
  //   "relevantICTSpend2023": 157.79,
  //   "relevantICTSpend2024": 167.57,
  //   "relevantICTSpend2025": 178.96,
  //   "relevantICTSpend2026": 192.21,
  //   "averageRelevantICTSpend": 174.13,
  //   "americasPortionICTSpend": 0.61,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0.18,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0.21,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 3,
  //   "iCTSplitRegionWiseScore": 1,
  //   "cumulativeRelevantICTSpending": 474.36,
  //   "relevantICTPercentileFY24": 0.97,
  //   "relevantICTPercentileRankingFY25": 0.97,
  //   "relevantICTPercentileRankingFY26": 0.97,
  //   "averageRelevantICTPercentileRanking": 0.97,
  //   "strengthICTSpendScore": 1,
  //   "referentialWalletShare": 0.01,
  //   "referentialWalletPercentileRanking": 0.85,
  //   "referentialWalletShareScore": 1,
  //   "industryCAGR": 0.066,
  //   "industryCAGRScore": 1,
  //   "revenue": 4.44,
  //   "historicRevenueScore": 2,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Cloud, Network, UCC",
  //   "noProductssold": 9,
  //   "productsSoldDetails":"ILL,VPN,Microsoft Cloud Solution,Global SIP Connect,Colo - INTL,IZO Internet,International IP,IZO WAN,MMX",
  //   "productsSoldScore": 4,
  //   "ageRelationship": 13,
  //   "ageScore": 3,
  //   "intentScore": 1,
  //   "borderlessGrowth":"Planning diversification of most of the company's business segments\/units, Johnson Controls engages actively in acquisitions to complement its product offerings\/ operational processes\n\nThe company acquired Hybrid Energy AS, a growing provider of high-temperature energy management solutions with a focus on heat pumps for district heating and industrial processes. The unique technology of Hybrid Energy will provide new, cost-effective solutions to customers while addressing decarbonization and sustainability efforts in Europe and beyond (Jan23)\n\nAcquired Rescue Air Systems, a leading provider of firefighter air replenishment systems (FARS) that enable firefighters to refill breathing air bottles within a building during responses (Oct22)\n\nCompleted the acquisition of Vindex Systems, a systems integrator delivering intelligent business protection solutions. The acquisition will further strengthen Johnson Controls range of innovative and interconnected electronic security solutions designed to protect people, property and assets around the clock (Aug22)",
  //   "enhanceProductivityEfficiency":"The company increased its workforce from 101,000 employees in 2020 to 102,000 employees in 2021 as per the company's latest annual filing. In support of the company's workforce growth and increased productivity strategy, Johnson Controls is investing in developing digital leadership with personalized and targeted training programs designed to create digitally capable leaders, salespersons and technicians",
  //   "deliverCustomerExperienceProductInnovation":"Johnson Controls lacks LiveChat feature, call-back facility and has an average on-call wait-time of ~ 2minutes. Moreover, the calling facility is only available on weekdays\n\nBesides, Johnson controls recently acquired zero trust cybersecurity provider Tempered Networks to protect customers buildings with always-on and software-defined security perimeters to protect device-to-device, device-to-cloud and device-to-user interactions (Jun22)",
  //   "managingRisks":null,
  //   "buildAgility":"Post its collaboration with Microsoft in 2021 to use its Azure services including Active Directory Services, Azure Data Lake, Access Control and Time Series Insights., Johnson Controls launched OpenBlue Enterprise Manager (OBEM) on the Alibaba Cloud, deepening the collaboration between the two companies (Nov22)\n\nSimilarly, in collaboration with Accenture, Johnson Controls is planning to operate two new OpenBlue Innovation Centers. The centers will drive Johnson Controls' rollout of building control system products and services using technologies such as artificial intelligence (AI), digital twins, internet of things (IoT), 5G and the cloud. The goal is to accelerate advanced automation in building operations to achieve greater sustainability, safety, security and user experiences (Jun22)",
  //   "pOVScore": 2.5,
  //   "firmographicsScore": 2.40,
  //   "iCTSpend": 1,
  //   "billingRelationship": 3.2,
  //   "intent": 1,
  //   "pastPerformance": 2.80,
  //   "futurePotential": 1.5,
  //   "accountPotentialityScore": 2.2,
  //   "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //   "accountName":"Citadel Investment Group",
  //   "hQ":"Americas",
  //   "industry":"Real Estate",
  //   "industryGD":"Financial Markets",
  //   "latestRevenue": 1400,
  //   "americasRevenue": 1,
  //   "americasRevenueScore": 1,
  //   "eMEARevenue": 0,
  //   "eMEARevenueScore": 1,
  //   "aPACRevenue": 0,
  //   "aPACRevenueScore": 1,
  //   "internationalRevenue":null,
  //   "sumofRevenuesplit": 3,
  //   "revenueGeoSplitScore": 1,
  //   "revenueScore": 1,
  //   "finalRevenueScore": 1,
  //   "employeesSize": 2630,
  //   "employeesScore": 1,
  //   "noCountriesPresence": 5,
  //   "countriesScore": 1,
  //   "americaspresenceTotalPresence": 1,
  //   "americasScore": 1,
  //   "europePresenceTotalPresence": 0,
  //   "europeScore": 1,
  //   "aPACPresenceTotalPresence": 0,
  //   "aPACScore": 0.01,
  //   "mECAAPresenceTotalPresence": 0,
  //   "mECAAScore": 1,
  //   "indiaPresenceTotalPresence": 0,
  //   "indiaScore": 1,
  //   "corpObjective":null,
  //   "sumGeoSplit": 4.01,
  //   "geoSplitScore": 1,
  //   "totalGeoSpreadScore": 1,
  //   "relevantICTSpend2022": 0.06,
  //   "relevantICTSpend2023": 0.07,
  //   "relevantICTSpend2024": 0.07,
  //   "relevantICTSpend2025": 0.08,
  //   "relevantICTSpend2026": 0.09,
  //   "averageRelevantICTSpend": 0.08,
  //   "americasPortionICTSpend": 1,
  //   "americasPortionICTSpendScore": 1,
  //   "eMEAPortionICTSpend": 0,
  //   "eMEAPortionICTSpendScore": 1,
  //   "aPACPortionICTSpend": 0,
  //   "aPACPortionICTSpendScore": 1,
  //   "internationalPortionICTSpend":null,
  //   "sumICTsplit": 3,
  //   "iCTSplitRegionWiseScore": 1,
  //   "cumulativeRelevantICTSpending": 0.21,
  //   "relevantICTPercentileFY24": 0.02,
  //   "relevantICTPercentileRankingFY25": 0.02,
  //   "relevantICTPercentileRankingFY26": 0.02,
  //   "averageRelevantICTPercentileRanking": 0.02,
  //   "strengthICTSpendScore": 1,
  //   "referentialWalletShare": 23.65,
  //   "referentialWalletPercentileRanking": 1,
  //   "referentialWalletShareScore": 1,
  //   "industryCAGR": 0.088,
  //   "industryCAGRScore": 3,
  //   "revenue": 1.49,
  //   "historicRevenueScore": 1,
  //   "noPortfoliosSold": 3,
  //   "portfolioSoldScore": 3,
  //   "portfolioSoldDetails":"Cloud, Network, UCC",
  //   "noProductssold": 7,
  //   "productsSoldDetails":"VPN,CISCO Powered Solution,IDC- Hosting,International IP,Ethernet,ILL,NPL Lease",
  //   "productsSoldScore": 3,
  //   "ageRelationship": 10,
  //   "ageScore": 2,
  //   "intentScore": 2,
  //   "borderlessGrowth":"The company recently relocated from Chicago to Miami, Florida which will be a multi-year process\n\nCitadel Investment Group had opened a new Asia-Pacific office in Singapore as a part of its expansion strategy in Asia. The office is shared by Citadel Hedge Fund Business and Citadel Securities LLC Unit. With this, the Securities arm of the company will expand in Hong Kong, Shanghai and Sydney (2020)",
  //   "enhanceProductivityEfficiency":"The company considers flexible hybrid\/remote working model as a potential option in case of emergencies to avoid any negative impact on productivity",
  //   "deliverCustomerExperienceProductInnovation":"The company does not have a LiveChat\/Chatbot feature on its website. The contact information also appears to be weak",
  //   "managingRisks":null,
  //   "buildAgility":null,
  //   "pOVScore": 2.5,
  //   "firmographicsScore": 1,
  //   "iCTSpend": 1.41,
  //   "billingRelationship": 2.4,
  //   "intent": 2,
  //   "pastPerformance": 1.7,
  //   "futurePotential": 1.96,
  //   "accountPotentialityScore": 1.80,
  //   "businessPotentiality":"Fair Prospect"
  //   },
  //   {
  //     "accountName":"Teleperformance",
  //     "hQ":"Cont. EU",
  //     "industry":"IT/ITeS",
  //     "industryGD":"IT services",
  //     "latestRevenue": 8574,
  //     "americasRevenue": 38,
  //     "americasRevenueScore": 2,
  //     "eMEARevenue": 40,
  //     "eMEARevenueScore": 2,
  //     "aPACRevenue": 22,
  //     "aPACRevenueScore": 2,
  //     "internationalRevenue":null,
  //     "sumofRevenuesplit": 6,
  //     "revenueGeoSplitScore": 4,
  //     "revenueScore": 1,
  //     "finalRevenueScore": 3,
  //     "employeesSize": 418742,
  //     "employeesScore": 4,
  //     "noCountriesPresence": 90,
  //     "countriesScore": 4,
  //     "americaspresenceTotalPresence": 18,
  //     "americasScore": 2,
  //     "europePresenceTotalPresence": 40,
  //     "europeScore": 1,
  //     "aPACPresenceTotalPresence": 26,
  //     "aPACScore": 2,
  //     "mECAAPresenceTotalPresence": 11,
  //     "mECAAScore": 1,
  //     "indiaPresenceTotalPresence": 5,
  //     "indiaScore": 1,
  //     "corpObjective":null,
  //     "sumGeoSplit": 7,
  //     "geoSplitScore": 4,
  //     "totalGeoSpreadScore": 4,
  //     "relevantICTSpend2022": 62,
  //     "relevantICTSpend2023": 67,
  //     "relevantICTSpend2024": 72,
  //     "relevantICTSpend2025": 78,
  //     "relevantICTSpend2026": 85,
  //     "averageRelevantICTSpend": 76,
  //     "americasPortionICTSpend": 38,
  //     "americasPortionICTSpendScore": 2,
  //     "eMEAPortionICTSpend": 40,
  //     "eMEAPortionICTSpendScore": 2,
  //     "aPACPortionICTSpend": 22,
  //     "aPACPortionICTSpendScore": 2,
  //     "internationalPortionICTSpend":null,
  //     "sumICTsplit": 6,
  //     "iCTSplitRegionWiseScore": 4,
  //     "cumulativeRelevantICTSpending": 201,
  //     "relevantICTPercentileFY24": 16,
  //     "relevantICTPercentileRankingFY25": 16,
  //     "relevantICTPercentileRankingFY26": 16,
  //     "averageRelevantICTPercentileRanking": 16,
  //     "strengthICTSpendScore": 1,
  //     "referentialWalletShare": 2.49,
  //     "referentialWalletPercentileRanking": 86,
  //     "referentialWalletShareScore": 1,
  //     "industryCAGR": 8.3,
  //     "industryCAGRScore": 3,
  //     "revenue": 12.4,
  //     "historicRevenueScore": 4,
  //     "noPortfoliosSold": 4,
  //     "portfolioSoldScore": 4,
  //     "portfolioSoldDetails":"Security,Cloud, Network, UCC",
  //     "noProductssold": 10,
  //     "productsSoldDetails":"MSS, NPL Lease, VPN, Ethernet, ILL, IZO Private Connect, Global SIP Connect, Colo-INTL, IDC Hosting, CISCO-Powered Solution",
  //     "productsSoldScore": 4,
  //     "ageRelationship": 6,
  //     "ageScore": 2,
  //     "intentScore": 1,
  //     "borderlessGrowth":"The company established a new Teleperformance headquarters in Decentraland includes a concierge desk, recruitment center where people can apply for a job, meeting rooms for employees and clients, a sports arena which holds the performance stage and space for sports activities hosted by company’s sponsor athletes. The new headquarters in Decentraland also hosts a recruitment center, where visitors can learn about Teleperformance and apply for a job to join our growing family of 410,000 employees across the globe. The new Teleperformance headquarters in Decentraland is part of the company’s ongoing digital transformation to help its clients deliver easier, simpler experiences to their customers. (Mar'23) The company opened a second branch at a newly-constructed office block at Middle and Thomas streets, North Cummings-burg, Georgetown, Guyana. The new space will accommodate some 1,000 Guyanese who will take the country’s talents and competence to many corners of the planet. (Jan'23) Teleperformance opened a new, state-of-the-art workplace in Mohali, Punjab, India, catering to business enlargement to ship distinctive buyer expertise administration and digitally built-in business providers to the world’s main manufacturers. The new campus can accommodate over 2500 workers and is a sports-themed office full with 24×7 cafeteria and a VR-Gaming Zone designed to supply an immersive expertise to its workers. The new Mohali site is considered one of many who Teleperformance has launched in latest years to support its speedy business enlargement. Most lately, the corporate launched new websites in Gurgaon and Hyderabad, forging forward with plans to add an extra 20,000 workers in India in next 18 months (Oct'22)",
  //     "managingRisks":"Teleperformance leveraged PCI Pal’s payment security solutions for voice, chat, social, email and contact center interactions. As a result of the technology integration with PCI Pal, Teleperformance’s clients can access frictionless PCI-compliant payment handling processes that cater to a broad range of payment methods via telephone, web, email, mobile, messaging, social media and chat. Customers benefit from a consistent brand experience and can use their preferred payment methods, regardless of location. (Jun'22) Teleperformance discovered that it had experienced a data breach in which the sensitive personal identifiable information in its systems may have been accessed and obtained. Through its investigation, Teleperformance determined that an unauthorized actor accessed and obtained this sensitive information. Teleperformance began contacting individuals whose information may have been impacted. The type of information exposed includes: Name Social Security number Address The Teleperformance data breach involved sensitive personal identifiable information belonging to over 5,500 individuals (Dec'22) ",
  //     "buildAgility":"Teleperformance leveraged Microsoft by migrating 250,000 user identities from on-premises Active Directory Federation Services authentication to Microsoft Azure Active Directory in six months. The company uses an identity and access management solution to furnish a safe and seamless user experience to both its 425,000 employees and its more than 1,000 clients across 170 countries. When TP needed to shift to remote work, its IT team exemplified the company’s core values of commitment, integrity, respect, professionalism, and innovation. In line with its numerous awards for workplace culture, TP wanted to encourage working from home and increase usability through a simplified IT landscape. (Dec'22)  Robotic process automation (RPA) has vastly improved the job satisfaction and opportunities for humans at Teleperformance. The company initially introduced an RPA project, using software from UIPath, at its operation in the Netherlands, and following its expansion across Europe, the project now has the attention of its global human workforce of about 400,000 people. Of its overall staff of 400,000 worldwide, about 95% are customer services workers, performing customer contact centre and back-office roles. (Mar'22)",
  //     "pOVScore": 3.5,
  //     "firmographicsScore": 3.4,
  //     "iCTSpend": 2.0,
  //     "billingRelationship": 3.6,
  //     "intent": 1,
  //     "pastPerformance": 3.5,
  //     "futurePotential": 2.2,
  //     "accountPotentialityScore": 3.00,
  //     "businessPotentiality":"Excellent Prospect"    
  //   },
  //   {
  //     "accountName":"Concentrix",
  //     "hQ":"Americas",
  //     "industry":"IT/ITeS",
  //     "industryGD":"IT services",
  //     "latestRevenue": 6324,
  //     "americasRevenue": 35,
  //     "americasRevenueScore": 2,
  //     "eMEARevenue": 20,
  //     "eMEARevenueScore": 1,
  //     "aPACRevenue": 45,
  //     "aPACRevenueScore": 1,
  //     "internationalRevenue":null,
  //     "sumofRevenuesplit": 4,
  //     "revenueGeoSplitScore": 2,
  //     "revenueScore": 1,
  //     "finalRevenueScore": 2,
  //     "employeesSize": 315000,
  //     "employeesScore": 4,
  //     "noCountriesPresence": 40,
  //     "countriesScore": 2,
  //     "americaspresenceTotalPresence": 28,
  //     "americasScore": 2,
  //     "europePresenceTotalPresence": 15,
  //     "europeScore": 1,
  //     "aPACPresenceTotalPresence": 37,
  //     "aPACScore": 2,
  //     "mECAAPresenceTotalPresence": 10,
  //     "mECAAScore": 1,
  //     "indiaPresenceTotalPresence": 10,
  //     "indiaScore": 1,
  //     "corpObjective":null,
  //     "sumGeoSplit": 7,
  //     "geoSplitScore": 4,
  //     "totalGeoSpreadScore": 3,
  //     "relevantICTSpend2022": 53,
  //     "relevantICTSpend2023": 57,
  //     "relevantICTSpend2024": 62,
  //     "relevantICTSpend2025": 67,
  //     "relevantICTSpend2026": 73,
  //     "averageRelevantICTSpend": 65,
  //     "americasPortionICTSpend": 35,
  //     "americasPortionICTSpendScore": 2,
  //     "eMEAPortionICTSpend": 20,
  //     "eMEAPortionICTSpendScore": 1,
  //     "aPACPortionICTSpend": 45,
  //     "aPACPortionICTSpendScore": 1,
  //     "internationalPortionICTSpend":null,
  //     "sumICTsplit": 4,
  //     "iCTSplitRegionWiseScore": 2,
  //     "cumulativeRelevantICTSpending": 172,
  //     "relevantICTPercentileFY24": 14,
  //     "relevantICTPercentileRankingFY25": 14,
  //     "relevantICTPercentileRankingFY26": 14,
  //     "averageRelevantICTPercentileRanking": 14,
  //     "strengthICTSpendScore": 1,
  //     "referentialWalletShare": 2.91,
  //     "referentialWalletPercentileRanking": 88,
  //     "referentialWalletShareScore": 1,
  //     "industryCAGR": 8.3,
  //     "industryCAGRScore": 3,
  //     "revenue": 4.1,
  //     "historicRevenueScore": 2,
  //     "noPortfoliosSold": 4,
  //     "portfolioSoldScore": 4,
  //     "portfolioSoldDetails":"Cloud, Network, UCC, Security",
  //     "noProductssold": 8,
  //     "productsSoldDetails":"VPN, ILL, Global SIP Connect, Ethernet, Colo-INTL, IDC Hosting, MSS, CISCO Powered Solution",
  //     "productsSoldScore": 3,
  //     "ageRelationship": 7,
  //     "ageScore": 2,
  //     "intentScore": 1,
  //     "borderlessGrowth":"The company announced its plans to merge with Webhelp to create a diversified global CX leader with the transaction value of $4.8Bn. The combined company, with approximately $9.8 billion in estimated pro forma 2023 annual revenues and a complementary global presence, will be uniquely positioned to grow faster than the market and transform customer experiences with innovative technology for the world’s best brands. Webhelp will add approximately 1,000 clients to Concentrix, including 25+ Fortune Global 500 and 200+ new economy clients. The combined company will have approximately 2,000 clients, including 155 Fortune Global 500 clients and 320 new economy clients. Webhelp’s clients are predominantly based outside of North America, and Webhelp will expand Concentrix’ domestic sales presence into 12 additional countries. (Mar'23) Acquired KeepAppy Limited, a wellness platform that empowers users with tools to help manage their mental health and wellbeing. This step into the future of digital health supports Concentrix’ commitment to provide the highest level of wellness support for its staff across the globe. As Concentrix Reimagines Everything CX, building preventative techniques for a happier and healthier staff base continues to be a top priority.(Jun'22)",
  //     "pOVScore": 2.5,
  //     "firmographicsScore": 2.6,
  //     "iCTSpend": 1.6,
  //     "billingRelationship": 2.8,
  //     "intent": 1,
  //     "pastPerformance": 2.7,
  //     "futurePotential": 1.7,
  //     "accountPotentialityScore": 2.30,
  //     "businessPotentiality":"Good Prospect"
  //   },
  //   {
  //     "accountName":"Corporation Service Company (HK) Limited",
  //     "hQ":"Cont. EU",
  //     "industry":"BFSI",
  //     "industryGD":"Financial Markets",
  //     "latestRevenue": 676,
  //     "americasRevenue": 24,
  //     "americasRevenueScore": 2,
  //     "eMEARevenue": 35,
  //     "eMEARevenueScore": 2,
  //     "aPACRevenue": 41,
  //     "aPACRevenueScore": 1,
  //     "internationalRevenue":null,
  //     "sumofRevenuesplit": 5,
  //     "revenueGeoSplitScore": 3,
  //     "revenueScore": 1,
  //     "finalRevenueScore": 2,
  //     "employeesSize": 7500,
  //     "employeesScore": 1,
  //     "noCountriesPresence": 33,
  //     "countriesScore": 2,
  //     "americaspresenceTotalPresence": 21,
  //     "americasScore": 2,
  //     "europePresenceTotalPresence": 45,
  //     "europeScore": 1,
  //     "aPACPresenceTotalPresence": 27,
  //     "aPACScore": 2,
  //     "mECAAPresenceTotalPresence": 2,
  //     "mECAAScore": 1,
  //     "indiaPresenceTotalPresence": 4,
  //     "indiaScore": 1,
  //     "corpObjective":null,
  //     "sumGeoSplit": 7,
  //     "geoSplitScore": 4,
  //     "totalGeoSpreadScore": 3,
  //     "relevantICTSpend2022": 3,
  //     "relevantICTSpend2023": 3,
  //     "relevantICTSpend2024": 4,
  //     "relevantICTSpend2025": 4,
  //     "relevantICTSpend2026": 5,
  //     "averageRelevantICTSpend": 4,
  //     "americasPortionICTSpend": 24,
  //     "americasPortionICTSpendScore": 2,
  //     "eMEAPortionICTSpend": 35,
  //     "eMEAPortionICTSpendScore": 2,
  //     "aPACPortionICTSpend": 41,
  //     "aPACPortionICTSpendScore": 1,
  //     "internationalPortionICTSpend":null,
  //     "sumICTsplit": 5,
  //     "iCTSplitRegionWiseScore": 3,
  //     "cumulativeRelevantICTSpending": 10,
  //     "relevantICTPercentileFY24": 6,
  //     "relevantICTPercentileRankingFY25": 6,
  //     "relevantICTPercentileRankingFY26": 6,
  //     "averageRelevantICTPercentileRanking": 6,
  //     "strengthICTSpendScore": 1,
  //     "referentialWalletShare": 50.00,
  //     "referentialWalletPercentileRanking": 96,
  //     "referentialWalletShareScore": 1,
  //     "industryCAGR": 8.8,
  //     "industryCAGRScore": 3,
  //     "revenue": 0.0,
  //     "historicRevenueScore": 1,
  //     "noPortfoliosSold": 0,
  //     "portfolioSoldScore": 1,
  //     "portfolioSoldDetails":null,
  //     "noProductssold": 0,
  //     "productsSoldDetails":null,
  //     "productsSoldScore": 1,
  //     "ageRelationship": 0,
  //     "ageScore": 1,
  //     "intentScore": 1,
  //     "borderlessGrowth":"CSC completed the acquisition of Intertrust Group. This acquisition is about bringing together the complementary expertise, capabilities, and geographic scope of CSC and Intertrust Group to allow us to better serve our clients’ global business administration and compliance needs. As one company, CSC and Intertrust Group will have the combined expertise of more than 7,500 dedicated employees with capabilities across more than 140 jurisdictions (Nov'22) The company prepared to move into new carbon-neutral headquarters in Amsterdam in 2022",
  //     "pOVScore": 2,
  //     "firmographicsScore": 2.2,
  //     "iCTSpend": 1.8,
  //     "billingRelationship": 1,
  //     "intent": 1,
  //     "pastPerformance": 1.6,
  //     "futurePotential": 1.6,
  //     "accountPotentialityScore": 1.70,
  //     "businessPotentiality":"Fair Prospect"
  //   }
  //  ];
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
  // newCompaniersData2 = [{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/axa.com.png","account_name":"AXA Group","account_id":"00120000007iJo1AAE"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/accenture.com.png","account_name":"Accenture","account_id":"0012000000BSo2MAAT"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/americanexpress.com.png","account_name":"American Express Company","account_id":"0012000000BSonwAAD"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/apple.com.png","account_name":"Apple Incorporated","account_id":"0012000000E1UqrAAF"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/avisbudgetgroup.com.png","account_name":"Avis Budget Group, Inc.","account_id":"0010X00004g92XcQAI"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/group.bnpparibas.png","account_name":"BNP Paribas Group","account_id":"0012000000BSojCAAT"}, 
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/bankofamerica.com.png","account_name":"Bank of America Group","account_id":"0012000000E2MNyAAN"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/barclays.com.png","account_name":"Barclays Bank PLC","account_id":"0012000000EUpxVAAT"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/bloomberg.com.png","account_name":"Bloomberg","account_id":"0012000000BSoo9AAD"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/bosch.com.png","account_name":"Bosch Group","account_id":"0012000000E1z6GAAR"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/cscglobal.com.png","account_name":"Corporation Service Company (HK) Limited","account_id":"00167000055HyCuAAK"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/capgemini.com.png","account_name":"Cap Gemini","account_id":"0012000001OhoXOAAZ"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/cargill.com.png","account_name":"Cargill, Incorporated","account_id":"0012000000JkmBRAAZ"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/citadel.com.png","account_name":"Citadel Investment Group","account_id":"0012000000h9N9UAAU"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/citigroup.com.png","account_name":"Citigroup Inc","account_id":"0012000000BSooNAAT"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/concentrix.com.png","account_name":"Concentrix","account_id":"0012000000fPfggAAC"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/dell.com.png","account_name":"Dell Inc","account_id":"0012000000E1WMyAAN"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/www2.deloitte.com.png","account_name":"Deloitte","account_id":"0012000000GqmKqAAJ"}, 
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/db.com.png","account_name":"Deutsche Bank","account_id":"0012000000BSoscAAD"}, 
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/ey.com.png","account_name":"Ernst & Young","account_id":"0012000000GrRepAAF"}, 
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/ge.com.png","account_name":"General Electric Company","account_id":"0012000000BSooyAAD"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/goldmansachs.com.png","account_name":"Goldman Sachs","account_id":"0012000000BSop4AAD"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/hsbc.com.png","account_name":"HSBC Group","account_id":"00120000004vwSNAAY"}, 
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/company.jpg","account_name":"Hitachi ABB Power Grids Ltd.","account_id":"0016700005MupYnAAJ"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/hitachi.com.png","account_name":"Hitachi Solutions India Private Limited","account_id":"00120000012UUobAAG"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/honeywell.com.png","account_name":"Honeywell International","account_id":"0012000000E1z39AAB"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/intel.com.png","account_name":"Intel Corporation","account_id":"0012000000GSDyqAAH"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/jpmorganchase.com.png","account_name":"JP Morgan Chase & Co","account_id":"0012000000BSoiIAAT"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/jnj.in.png","account_name":"Johnson & Johnson Services Inc","account_id":"0012000000FtOTtAAN"}, 
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/johnsoncontrols.com.png","account_name":"Johnson Controls Inc","account_id":"0012000000BSojeAAD"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/home.kpmg.png","account_name":"KPMG","account_id":"0012000000G2CSzAAN"}, 
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/maersk.com.png","account_name":"Maersk","account_id":"0012000000EtZPvAAN"}, 
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/mastercard.co.in.png","account_name":"Mastercard Incorporated","account_id":"0012000000LJshXAAT"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/morganstanley.com.png","account_name":"Morgan Stanley","account_id":"0012000000BSophAAD"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/pepsico.com.png","account_name":"PepsiCo Incorporated","account_id":"0012000000CzdAUAAZ"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/se.com.png","account_name":"Schneider Electric","account_id":"0012000000BSoujAAD"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/siemens.com.png","account_name":"Siemens Group","account_id":"0012000000PqOYSAA3"}, 
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/smith-nephew.com.png","account_name":"Smith&Nephew","account_id":"0012000000GSMdpAAH"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/societegenerale.com.png","account_name":"Societe Generale","account_id":"0012000000BSoulAAD"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/stellantis.com.png","account_name":"Stellantis","account_id":"0010O00002ITXvaQAH"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/synnexcorp.com.png","account_name":"Synnex Corporation","account_id":"0012000000WTzx9AAD"}, 
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/boeing.com.png","account_name":"THE BOEING COMPANY","account_id":"0012000000Kdj0bAAB"},  
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/tjx.com.png","account_name":"TJX Europe Limited","account_id":"0010O000021PlHMQA0"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/teleperformance.com.png","account_name":"Teleperformance","account_id":"0012000000o0ISgAAM"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/ubs.com.png","account_name":"UBS","account_id":"0012000000BSoqiAAD"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/hul.co.in.png","account_name":"Unilever PLC","account_id":"0012000000BSonaAAD"},  
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/volkswagenag.com.png","account_name":"VOLKSWAGEN Aktiengesellschaft","account_id":"0012000000G5ChHAAV"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/visa.com.png","account_name":"Visa Inc","account_id":"00120000006rKrnAAE"},
  // {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/wellsfargo.com.png","account_name":"Wells Fargo & Company","account_id":"0012000000H6WOiAAN"}
  // ]

  followLabel = [];
  showDownloadReportAndUpdateAsmiBtn:boolean = false;
  DownloadReportAndUpdateAsmiEmailIds:any = [];
  showUpdateAsmiBtn:boolean = false;
  showwebtrakBtn:boolean = false;
  dates:boolean;
  clickEventSubscription: Subscription;
  dated:string;
  constructor(
    private oppservice:OpportunitiesService,
    private router: Router,
    private common : CommonServiceService,    
    private recommendationService: RecommendationService,
    private toastr: ToastrService,
    public dialog: MatDialog,
    private localStorageService:LocalStorageService,
    private headerService : HeaderService,
    private v3propensityService : V3PropensityService) {  
      // this.common.sharedDataadd$.subscribe(sharedDataadd => this.sharedDataadd = sharedDataadd);
      // alert(this.sharedDataadd)
      this.clickEventSubscription = this.common.getClickEvent().subscribe((data) => {  
         if (data===true) {  
        this.visible = true;
        this.visible1 = false;
        this.readMore = false; 
        this.visible2 = false;
        }else if (data===false){
          this.visible1 = true;
          this.readMore = false; 
          this.visible = false;
          this.visible2 = false;
        }if (data==='matrx') {
          this.visible2 = true;
          this.readMore = false; 
          this.visible = false;
          this.visible1 = false;
        }
      });
    }
    readMore:boolean = true
    visible1:boolean = false
    opSubscription : Subscription;
    //hiding info box
    visible2:boolean = false
    visible:boolean = false  
    //onclick toggling both
    clicked(){
      this.readMore = true; 
        this.visible = false;
        this.visible1 = false;
        this.visible2 = false;

    }

    ngOnDestroy(): void {
      if(this.opSubscription){
        this.opSubscription.unsubscribe();
      }
  
    }
  
  ngOnInit() {  
    //console.log('4527 deep-dive component');
    //if(this.router.url == '/account-deep-dive'){
      this.title = this.headingText;
      //console.log('collectionnum aaouut===>',this.collectionnum);
      // if(this.companies.length !== 0 ){
      //   this.companieDataLoading = false;
      // }
      //const data = [];
      
      this.v3propensityService.getg50details().subscribe(
        (data:any) => { 
          var data = data['data'];
          this.newCompaniersData1 = data.data;
        }
      ); 

      this.v3propensityService.getgUsers().subscribe(
        (data:any) => { 
          var data = data['data'];
          this.users = data.data;
        }
      );
      
      this.companieDataLoading = false;
      this.readMore = false;
      this.visible1 = true;
      this.newCompaniersData.push(1);
      //this.container  = 'container';     

      this.followLabel=[];

      if(this.newCompaniersData.length){
        this.newCompaniersData.forEach(obj => {
          this.followLabel.push("Following");
        })
      }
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
    this.sectionName = 'G50 Account View';
    this.subSectionName = "G50 Deep Dive";
    this.widgetName = "";
    //var filters = [];
    console.log('deep dive tracking');
    this.localData = this.common.getLocalData(0); // get localstorage 
    this.v3propensityService.sendSocialUserActivity('', this.localData.email, this.localData.username, this.sectionName, this.subSectionName, this.widgetName);
    
  }
  showCompetitionAnalysisData1(popup:IPopup){ 
    this.showcompetitionAnalysisTemplate1 = true;
    this.showCompetitionAnalysisDataPopup1 = popup;
    this.showCompetitionAnalysisDataPopup1.open();      
  }
  showCompetitionIntelligenceHubLink(){
    this.collapseSidebar();
    let link = document.createElement("a");
    this.readMore = !this.readMore; //not equal to condition 
    this.visible = !this.visible
    link.click();
  }
  showCompetitorDashboard(){
    console.log('showCompetitorDashboard')
    this.showCompetitionAnalysisDataPopup1.close(); 
    this.visible1 = !this.visible1
  }
  collapseSidebar(){
    this.hamburgerIcon.nativeElement.click();
  }
  resetFilter() {
    return this.users 
  }
  sort(value: any) { 
    // debugger 
    this.resetFilter() ;
    switch (value) {
      case"rLow":
        {
          this.users = this.users.sort((low, high) => low.latestRevenue - high.latestRevenue);
          break;
        }
        case"rHigh":
        {
          this.users = this.users.sort((low, high) => high.latestRevenue - low.latestRevenue);
          break;
        }  
        case"rLow1":
          {
            this.users = this.users.sort((low, high) => low.americasRevenue - high.americasRevenue);
            break;
          }
          case"rHigh1":
          {
            this.users = this.users.sort((low, high) => high.americasRevenue - low.americasRevenue);
            break;
          } 
          case"rLow2":
            {
              this.users = this.users.sort((low, high) => low.americasRevenueScore - high.americasRevenueScore);
              break;
            }
            case"rHigh2":
            {
              this.users = this.users.sort((low, high) => high.americasRevenueScore - low.americasRevenueScore);
              break;
            } 
            case"rLow3":
            {
              this.users = this.users.sort((low, high) => low.eMEARevenue - high.eMEARevenue);
              break;
            }
            case"rHigh3":
            {
              this.users = this.users.sort((low, high) => high.eMEARevenue - low.eMEARevenue);
              break;
            } 
            case"rLow4":
            {
              this.users = this.users.sort((low, high) => low.eMEARevenueScore - high.eMEARevenueScore);
              break;
            }
            case"rHigh4":
            {
              this.users = this.users.sort((low, high) => high.eMEARevenueScore - low.eMEARevenueScore);
              break;
            } 
            case"rLow5":
              {
                this.users = this.users.sort((low, high) => low.aPACRevenue - high.aPACRevenue);
                break;
              }
              case"rHigh5":
              {
                this.users = this.users.sort((low, high) => high.aPACRevenue - low.aPACRevenue);
                break;
              } 
              case"rLow6":
              {
                this.users = this.users.sort((low, high) => low.aPACRevenueScore - high.aPACRevenueScore);
                break;
              }
              case"rHigh6":
              {
                this.users = this.users.sort((low, high) => high.aPACRevenueScore - low.aPACRevenueScore);
                break;
              } 
              case"rLowInter":
              {
                this.users = this.users.sort((low, high) => low.internationalRevenue - high.internationalRevenue);
                break;
              }
              case"rHighInter":
              {
                this.users = this.users.sort((low, high) => high.internationalRevenue - low.internationalRevenue);
                break;
              }
              case"rLow8":
              {
                this.users = this.users.sort((low, high) => low.sumofRevenuesplit - high.sumofRevenuesplit);
                break;
              }
              case"rHigh8":
              {
                this.users = this.users.sort((low, high) => high.sumofRevenuesplit - low.sumofRevenuesplit);
                break;
              } 
              case"rLow9":
              {
                this.users = this.users.sort((low, high) => low.revenueGeoSplitScore - high.revenueGeoSplitScore);
                break;
              }
              case"rHigh9":
              {
                this.users = this.users.sort((low, high) => high.revenueGeoSplitScore - low.revenueGeoSplitScore);
                break;
              }   
              case"rLow10":
                {
                  this.users = this.users.sort((low, high) => low.revenueScore - high.revenueScore);
                  break;
                }
                case"rHigh10":
                {
                  this.users = this.users.sort((low, high) => high.revenueScore - low.revenueScore);
                  break;
                } 
                case"rLow11":
                {
                  this.users = this.users.sort((low, high) => low.finalRevenueScore - high.finalRevenueScore);
                  break;
                }
                case"rHigh11":
                {
                  this.users = this.users.sort((low, high) => high.finalRevenueScore - low.finalRevenueScore);
                  break;
                }  
                case"rLow12":
                {
                  this.users = this.users.sort((low, high) => low.employeesSize - high.employeesSize);
                  break;
                }
                case"rHigh12":
                {
                  this.users = this.users.sort((low, high) => high.employeesSize - low.employeesSize);
                  break;
                }   
                case"rLow13":
                  {
                    this.users = this.users.sort((low, high) => low.employeesScore - high.employeesScore);
                    break;
                  }
                  case"rHigh13":
                  {
                    this.users = this.users.sort((low, high) => high.employeesScore - low.employeesScore);
                    break;
                  } 
                  case"rLow14":
                  {
                    this.users = this.users.sort((low, high) => low.noCountriesPresence - high.noCountriesPresence);
                    break;
                  }
                  case"rHigh14":
                  {
                    this.users = this.users.sort((low, high) => high.noCountriesPresence - low.noCountriesPresence);
                    break;
                  } 
                  case"rLow15":
                  {
                    this.users = this.users.sort((low, high) => low.countriesScore - high.countriesScore);
                    break;
                  }
                  case"rHigh15":
                  {
                    this.users = this.users.sort((low, high) => high.countriesScore - low.countriesScore);
                    break;
                  } 
                  case"rLow16":
                    {
                      this.users = this.users.sort((low, high) => low.americaspresenceTotalPresence - high.americaspresenceTotalPresence);
                      break;
                    }
                    case"rHigh16":
                    {
                      this.users = this.users.sort((low, high) => high.americaspresenceTotalPresence - low.americaspresenceTotalPresence);
                      break;
                    } 
                    case"rLow17":
                      {
                        this.users = this.users.sort((low, high) => low.americasScore - high.americasScore);
                        break;
                      }
                      case"rHigh17":
                      {
                        this.users = this.users.sort((low, high) => high.americasScore - low.americasScore);
                        break;
                      } 
                      case"rLow18":
                      {
                        this.users = this.users.sort((low, high) => low.europePresenceTotalPresence - high.europePresenceTotalPresence);
                        break;
                      }
                      case"rHigh18":
                      {
                        this.users = this.users.sort((low, high) => high.europePresenceTotalPresence - low.europePresenceTotalPresence);
                        break;
                      } 
                      case"rLow19":
                        {
                          this.users = this.users.sort((low, high) => low.europeScore - high.europeScore);
                          break;
                        }
                        case"rHigh19":
                        {
                          this.users = this.users.sort((low, high) => high.europeScore - low.europeScore);
                          break;
                        } 
                        case"rLow20":
                        {
                          this.users = this.users.sort((low, high) => low.aPACPresenceTotalPresence - high.aPACPresenceTotalPresence);
                          break;
                        }
                        case"rHigh20":
                        {
                          this.users = this.users.sort((low, high) => high.aPACPresenceTotalPresence - low.aPACPresenceTotalPresence);
                          break;
                        } 
                        case"rLow21":
                        {
                          this.users = this.users.sort((low, high) => low.aPACScore - high.aPACScore);
                          break;
                        }
                        case"rHigh21":
                        {
                          this.users = this.users.sort((low, high) => high.aPACScore - low.aPACScore);
                          break;
                        } 
                        case"rLow22":
                        {
                          this.users = this.users.sort((low, high) => low.mECAAPresenceTotalPresence - high.mECAAPresenceTotalPresence);
                          break;
                        }
                        case"rHigh22":
                        {
                          this.users = this.users.sort((low, high) => high.mECAAPresenceTotalPresence - low.mECAAPresenceTotalPresence);
                          break;
                        } 
                        case"rLow23":
                        {
                          this.users = this.users.sort((low, high) => low.mECAAScore - high.mECAAScore);
                          break;
                        }
                        case"rHigh23":
                        {
                          this.users = this.users.sort((low, high) => high.mECAAScore - low.mECAAScore);
                          break;
                        } 
                        case"rLow24":
                        {
                          this.users = this.users.sort((low, high) => low.indiaPresenceTotalPresence - high.indiaPresenceTotalPresence);
                          break;
                        }
                        case"rHigh24":
                        {
                          this.users = this.users.sort((low, high) => high.indiaPresenceTotalPresence - low.indiaPresenceTotalPresence);
                          break;
                        } 
                        case"rLow25":
                        {
                          this.users = this.users.sort((low, high) => low.indiaScore - high.indiaScore);
                          break;
                        }
                        case"rHigh25":
                        {
                          this.users = this.users.sort((low, high) => high.indiaScore - low.indiaScore);
                          break;
                        } 
                        case"rLow26":
                        {
                          this.users = this.users.sort((low, high) => low.sumGeoSplit - high.sumGeoSplit);
                          break;
                        }
                        case"rHigh26":
                        {
                          this.users = this.users.sort((low, high) => high.sumGeoSplit - low.sumGeoSplit);
                          break;
                        } 
                        case"rLow27":
                        {
                          this.users = this.users.sort((low, high) => low.geoSplitScore - high.geoSplitScore);
                          break;
                        }
                        case"rHigh27":
                        {
                          this.users = this.users.sort((low, high) => high.geoSplitScore - low.geoSplitScore);
                          break;
                        }
                        case"rLow28":
                        {
                          this.users = this.users.sort((low, high) => low.totalGeoSpreadScore - high.totalGeoSpreadScore);
                          break;
                        }
                        case"rHigh28":
                        {
                          this.users = this.users.sort((low, high) => high.totalGeoSpreadScore - low.totalGeoSpreadScore);
                          break;
                        } 
                        case"rLow29":
                        {
                          this.users = this.users.sort((low, high) => low.relevantICTSpend2022 - high.relevantICTSpend2022);
                          break;
                        }
                        case"rHigh29":
                        {
                          this.users = this.users.sort((low, high) => high.relevantICTSpend2022 - low.relevantICTSpend2022);
                          break;
                        } 
                        case"rLow30":
                        {
                          this.users = this.users.sort((low, high) => low.relevantICTSpend2023 - high.relevantICTSpend2023);
                          break;
                        }
                        case"rHigh30":
                        {
                          this.users = this.users.sort((low, high) => high.relevantICTSpend2023 - low.relevantICTSpend2023);
                          break;
                        } 
                        case"rLow31":
                        {
                          this.users = this.users.sort((low, high) => low.relevantICTSpend2024 - high.relevantICTSpend2024);
                          break;
                        }
                        case"rHigh31":
                        {
                          this.users = this.users.sort((low, high) => high.relevantICTSpend2024 - low.relevantICTSpend2024);
                          break;
                        } 
                        case"rLow32":
                        {
                          this.users = this.users.sort((low, high) => low.relevantICTSpend2025 - high.relevantICTSpend2025);
                          break;
                        }
                        case"rHigh32":
                        {
                          this.users = this.users.sort((low, high) => high.relevantICTSpend2025 - low.relevantICTSpend2025);
                          break;
                        } 
                        case"rLow33":
                        {
                          this.users = this.users.sort((low, high) => low.relevantICTSpend2026 - high.relevantICTSpend2026);
                          break;
                        }
                        case"rHigh33":
                        {
                          this.users = this.users.sort((low, high) => high.relevantICTSpend2026 - low.relevantICTSpend2026);
                          break;
                        } 
                        case"rLow34":
                        {
                          this.users = this.users.sort((low, high) => low.averageRelevantICTSpend - high.averageRelevantICTSpend);
                          break;
                        }
                        case"rHigh34":
                        {
                          this.users = this.users.sort((low, high) => high.averageRelevantICTSpend - low.averageRelevantICTSpend);
                          break;
                        } 
                        case"rLow35":
                        {
                          this.users = this.users.sort((low, high) => low.americasPortionICTSpend - high.americasPortionICTSpend);
                          break;
                        }
                        case"rHigh35":
                        {
                          this.users = this.users.sort((low, high) => high.americasPortionICTSpend - low.americasPortionICTSpend);
                          break;
                        } 
                        case"rLow36":
                        {
                          this.users = this.users.sort((low, high) => low.americasPortionICTSpendScore - high.americasPortionICTSpendScore);
                          break;
                        }
                        case"rHigh36":
                        {
                          this.users = this.users.sort((low, high) => high.americasPortionICTSpendScore - low.americasPortionICTSpendScore);
                          break;
                        } 
                        case"rLow37":
                        {
                          this.users = this.users.sort((low, high) => low.eMEAPortionICTSpend - high.eMEAPortionICTSpend);
                          break;
                        }
                        case"rHigh37":
                        {
                          this.users = this.users.sort((low, high) => high.eMEAPortionICTSpend - low.eMEAPortionICTSpend);
                          break;
                        } 
                        case"rLow38":
                        {
                          this.users = this.users.sort((low, high) => low.eMEAPortionICTSpendScore - high.eMEAPortionICTSpendScore);
                          break;
                        }
                        case"rHigh38":
                        {
                          this.users = this.users.sort((low, high) => high.eMEAPortionICTSpendScore - low.eMEAPortionICTSpendScore);
                          break;
                        } 
                        case"rLow39":
                        {
                          this.users = this.users.sort((low, high) => low.aPACPortionICTSpend - high.aPACPortionICTSpend);
                          break;
                        }
                        case"rHigh39":
                        {
                          this.users = this.users.sort((low, high) => high.aPACPortionICTSpend - low.aPACPortionICTSpend);
                          break;
                        } 
                        case"rLow40":
                        {
                          this.users = this.users.sort((low, high) => low.aPACPortionICTSpendScore - high.aPACPortionICTSpendScore);
                          break;
                        }
                        case"rHigh40":
                        {
                          this.users = this.users.sort((low, high) => high.aPACPortionICTSpendScore - low.aPACPortionICTSpendScore);
                          break;
                        } 
                        case"rLow41":
                        {
                          this.users = this.users.sort((low, high) => low.internationalPortionICTSpend - high.internationalPortionICTSpend);
                          break;
                        }
                        case"rHigh41":
                        {
                          this.users = this.users.sort((low, high) => high.internationalPortionICTSpend - low.internationalPortionICTSpend);
                          break;
                        } 
                        case"rLow42":
                        {
                          this.users = this.users.sort((low, high) => low.sumICTsplit - high.sumICTsplit);
                          break;
                        }
                        case"rHigh42":
                        {
                          this.users = this.users.sort((low, high) => high.sumICTsplit - low.sumICTsplit);
                          break;
                        } 
                        case"rLow43":
                        {
                          this.users = this.users.sort((low, high) => low.iCTSplitRegionWiseScore - high.iCTSplitRegionWiseScore);
                          break;
                        }
                        case"rHigh43":
                        {
                          this.users = this.users.sort((low, high) => high.iCTSplitRegionWiseScore - low.iCTSplitRegionWiseScore);
                          break;
                        } 
                        case"rLow44":
                        {
                          this.users = this.users.sort((low, high) => low.cumulativeRelevantICTSpending - high.cumulativeRelevantICTSpending);
                          break;
                        }
                        case"rHigh44":
                        {
                          this.users = this.users.sort((low, high) => high.cumulativeRelevantICTSpending - low.cumulativeRelevantICTSpending);
                          break;
                        } 
                        case"rLow45":
                        {
                          this.users = this.users.sort((low, high) => low.relevantICTPercentileFY24 - high.relevantICTPercentileFY24);
                          break;
                        }
                        case"rHigh45":
                        {
                          this.users = this.users.sort((low, high) => high.relevantICTPercentileFY24 - low.relevantICTPercentileFY24);
                          break;
                        } 
                        case"rLow46":
                        {
                          this.users = this.users.sort((low, high) => low.relevantICTPercentileRankingFY25 - high.relevantICTPercentileRankingFY25);
                          break;
                        }
                        case"rHigh46":
                        {
                          this.users = this.users.sort((low, high) => high.relevantICTPercentileRankingFY25 - low.relevantICTPercentileRankingFY25);
                          break;
                        } 
                        case"rLow47":
                        {
                          this.users = this.users.sort((low, high) => low.relevantICTPercentileRankingFY26 - high.relevantICTPercentileRankingFY26);
                          break;
                        }
                        case"rHigh47":
                        {
                          this.users = this.users.sort((low, high) => high.relevantICTPercentileRankingFY26 - low.relevantICTPercentileRankingFY26);
                          break;
                        } 
                        case"rLow48":
                        {
                          this.users = this.users.sort((low, high) => low.averageRelevantICTPercentileRanking - high.averageRelevantICTPercentileRanking);
                          break;
                        }
                        case"rHigh48":
                        {
                          this.users = this.users.sort((low, high) => high.averageRelevantICTPercentileRanking - low.averageRelevantICTPercentileRanking);
                          break;
                        } 
                        case"rLow49":
                        {
                          this.users = this.users.sort((low, high) => low.strengthICTSpendScore - high.strengthICTSpendScore);
                          break;
                        }
                        case"rHigh49":
                        {
                          this.users = this.users.sort((low, high) => high.strengthICTSpendScore - low.strengthICTSpendScore);
                          break;
                        } 
                        case"rLow50":
                        {
                          this.users = this.users.sort((low, high) => low.referentialWalletShare - high.referentialWalletShare);
                          break;
                        }
                        case"rHigh50":
                        {
                          this.users = this.users.sort((low, high) => high.referentialWalletShare - low.referentialWalletShare);
                          break;
                        } 
                        case"rLow51":
                        {
                          this.users = this.users.sort((low, high) => low.referentialWalletPercentileRanking - high.referentialWalletPercentileRanking);
                          break;
                        }
                        case"rHigh51":
                        {
                          this.users = this.users.sort((low, high) => high.referentialWalletPercentileRanking - low.referentialWalletPercentileRanking);
                          break;
                        }
                        case"rLow52":
                        {
                          this.users = this.users.sort((low, high) => low.referentialWalletShareScore - high.referentialWalletShareScore);
                          break;
                        }
                        case"rHigh52":
                        {
                          this.users = this.users.sort((low, high) => high.referentialWalletShareScore - low.referentialWalletShareScore);
                          break;
                        }
                        case"rLow53":
                        {
                          this.users = this.users.sort((low, high) => low.industryCAGR - high.industryCAGR);
                          break;
                        }
                        case"rHigh53":
                        {
                          this.users = this.users.sort((low, high) => high.industryCAGR - low.industryCAGR);
                          break;
                        }
                        case"rLow54":
                        {
                          this.users = this.users.sort((low, high) => low.industryCAGRScore - high.industryCAGRScore);
                          break;
                        }
                        case"rHigh54":
                        {
                          this.users = this.users.sort((low, high) => high.industryCAGRScore - low.industryCAGRScore);
                          break;
                        }
                        case"rLow55":
                        {
                          this.users = this.users.sort((low, high) => low.revenue - high.revenue);
                          break;
                        }
                        case"rHigh55":
                        {
                          this.users = this.users.sort((low, high) => high.revenue - low.revenue);
                          break;
                        }
                        case"rLow56":
                        {
                          this.users = this.users.sort((low, high) => low.historicRevenueScore - high.historicRevenueScore);
                          break;
                        }
                        case"rHigh56":
                        {
                          this.users = this.users.sort((low, high) => high.historicRevenueScore - low.historicRevenueScore);
                          break;
                        }
                        case"rLow57":
                        {
                          this.users = this.users.sort((low, high) => low.noPortfoliosSold - high.noPortfoliosSold);
                          break;
                        }
                        case"rHigh57":
                        {
                          this.users = this.users.sort((low, high) => high.noPortfoliosSold - low.noPortfoliosSold);
                          break;
                        }
                        case"rLow58":
                        {
                          this.users = this.users.sort((low, high) => low.portfolioSoldScore - high.portfolioSoldScore);
                          break;
                        }
                        case"rHigh58":
                        {
                          this.users = this.users.sort((low, high) => high.portfolioSoldScore - low.portfolioSoldScore);
                          break;
                        }
                        case"rLow60":
                        {
                          this.users = this.users.sort((low, high) => low.noProductssold - high.noProductssold);
                          break;
                        }
                        case"rHigh60":
                        {
                          this.users = this.users.sort((low, high) => high.noProductssold - low.noProductssold);
                          break;
                        }
                        case"rLow72":
                        {
                          this.users = this.users.sort((low, high) => low.productsSoldScore - high.productsSoldScore);
                          break;
                        }
                        case"rHigh72":
                        {
                          this.users = this.users.sort((low, high) => high.productsSoldScore - low.productsSoldScore);
                          break;
                        }
                        case"rLow73":
                        {
                          this.users = this.users.sort((low, high) => low.ageRelationship - high.ageRelationship);
                          break;
                        }
                        case"rHigh73":
                        {
                          this.users = this.users.sort((low, high) => high.ageRelationship - low.ageRelationship);
                          break;
                        }
                        case"rLow74":
                        {
                          this.users = this.users.sort((low, high) => low.ageScore - high.ageScore);
                          break;
                        }
                        case"rHigh74":
                        {
                          this.users = this.users.sort((low, high) => high.ageScore - low.ageScore);
                          break;
                        }
                        case"rLow75":
                        {
                          this.users = this.users.sort((low, high) => low.intentScore - high.intentScore);
                          break;
                        }
                        case"rHigh75":
                        {
                          this.users = this.users.sort((low, high) => high.intentScore - low.intentScore);
                          break;
                        }
                        case"rLow76":
                        {
                          this.users = this.users.sort((low, high) => low.pOVScore - high.pOVScore);
                          break;
                        }
                        case"rHigh76":
                        {
                          this.users = this.users.sort((low, high) => high.pOVScore - low.pOVScore);
                          break;
                        }
                        case"rLow77":
                        {
                          this.users = this.users.sort((low, high) => low.firmographicsScore - high.firmographicsScore);
                          break;
                        }
                        case"rHigh77":
                        {
                          this.users = this.users.sort((low, high) => high.firmographicsScore - low.firmographicsScore);
                          break;
                        }
                        case"rLow78":
                        {
                          this.users = this.users.sort((low, high) => low.iCTSpend - high.iCTSpend);
                          break;
                        }
                        case"rHigh78":
                        {
                          this.users = this.users.sort((low, high) => high.iCTSpend - low.iCTSpend);
                          break;
                        }
                        case"rLow79":
                        {
                          this.users = this.users.sort((low, high) => low.billingRelationship - high.billingRelationship);
                          break;
                        }
                        case"rHigh79":
                        {
                          this.users = this.users.sort((low, high) => high.billingRelationship - low.billingRelationship);
                          break;
                        }
                        case"rLow80":
                        {
                          this.users = this.users.sort((low, high) => low.intent - high.intent);
                          break;
                        }
                        case"rHigh80":
                        {
                          this.users = this.users.sort((low, high) => high.intent - low.intent);
                          break;
                        }
                        case"rLow81":
                        {
                          this.users = this.users.sort((low, high) => low.pastPerformance - high.pastPerformance);
                          break;
                        }
                        case"rHigh81":
                        {
                          this.users = this.users.sort((low, high) => high.pastPerformance - low.pastPerformance);
                          break;
                        }
                        case"rLow82":
                        {
                          this.users = this.users.sort((low, high) => low.futurePotential - high.futurePotential);
                          break;
                        }
                        case"rHigh82":
                        {
                          this.users = this.users.sort((low, high) => high.futurePotential - low.futurePotential);
                          break;
                        }
                        case"rLow83":
                        {
                          this.users = this.users.sort((low, high) => low.accountPotentialityScore - high.accountPotentialityScore);
                          break;
                        }
                        case"rHigh83":
                        {
                          this.users = this.users.sort((low, high) => high.accountPotentialityScore - low.accountPotentialityScore);
                          break;
                        }


      

    }
    return this.users

  } 
  ngOnChanges(changes: SimpleChanges) {
    this.title = this.headingText;
    // console.log('collectionnum aaouut===>',this.collectionnum);
    if(this.companies.length !== 0 ){
      this.companieDataLoading = false;
    }
    if(!this.common.isEmpty(this.companies)){
      //console.log("pooooooo")

      this.newCompaniersData = [];
      this.companies.forEach(obj => {
        let account_access = true;
        let request_sent = false;
        let request_denied = false;
        let clickable = true;
        let following = false;
        let isV3 = false;

        if(obj.hasOwnProperty('following')){
          following = obj.following;
        }

        if(obj.hasOwnProperty('account_access')){
          account_access =  obj.account_access;
          clickable = false;
        }
        if(obj.hasOwnProperty('request_sent')){
          request_sent = obj.request_sent;
          clickable = false;
        }
        if(obj.hasOwnProperty('request_denied')){
          request_denied = obj.request_denied;
          clickable = false;
        }
        if (obj.hasOwnProperty('v3')){
          isV3 = obj.v3;
        }
        let newObjectData = {
          account_access,
          account_id: obj.account_id,
          account_name:obj.account_name,
          logo_path: obj.logo_path,
          request_sent,
          request_denied,
          clickable,
          following: following,
          isV3: isV3
        }
        this.newCompaniersData.push(newObjectData);
        // console.log('newCompaniersData',this.newCompaniersData);
      });
    }

    this.followLabel=[];

    if(this.newCompaniersData.length){
      this.newCompaniersData.forEach(obj => {
        this.followLabel.push("Following");
      })
    }

  }

  ngDoCheck(): void {
    if((this.currentPage !== this.selectedPage) && (this.collectionnum !== 0)){
      let pagenum = this.selectedPage;
      this.pageUpdate(pagenum);
      this.currentPage = this.selectedPage;
    }

  }

  pageUpdate(pagenum){
   let query = {
      filters:{
        offset: (pagenum - 1) * 16,
        limit: this.limit
      },
      page: 'propensity_page'
    }
  //  console.log('sendPageDta send emit',query);
   this.companieDataLoading = true;
   this.oppservice.sendInit(query);
  }

  noAccessClick(tag){
    tag.classList.add('ShowPopUP');
    // console.dir(tag.classList);
     //introJs().clear();
  }
  
  sendReq(e,data,i){
    e.stopPropagation();
    // console.log('data',{"account_request": true,"account_id": data.account_id, 'page': 'propensity' });
    this.newCompaniersData[i] = {
      account_access:data.account_access,
      account_id: data.account_id,
      account_name:data.account_name,
      logo_path: data.logo_path,
      request_sent:true,
      clickable:data.clickable
    }
    this.recommendationService.sendInit({"account_request": true,"account_id": data.account_id, 'page': 'propensity' });
  }


  /* When a card is clicked */
  public onCardClick(e, card, accountData) {
    // debugger
    e.preventDefault();
    if(e.target.className.indexOf("followCustomButton") == -1){
      this.currentCard = card;
      this.animateOutCard()
      setTimeout (() => {
        this.animateCoverUp(this.currentCard)
      }, 200)

      setTimeout (() => {
        this.common.intro.exit();
        if (accountData.isV3){
          this.common.accountId = accountData.account_id;
          this.router.navigate(['/v3-propensity', accountData.account_id]);
        }  
        else
          this.router.navigate(['/company-info/'+accountData.account_id]);
        this.common.setAccountId(accountData.account_id);
      }, 500);
    }

  }

  public opportunitieClick(card,accountData) {
    this.currentCard = card;
    this.animateOutCard()
    setTimeout (() => {
      this.animateCoverUp(this.currentCard)
    }, 200)

    setTimeout (() => {
      this.router.navigate(['/show-opportunities/'+accountData.account_id+'/'+accountData.opportunity_id]);
    }, 500);

  }
  setIndex(ii){
    this.aa=ii;
    console.log
  }
  public animateCoverUp(card) {
    var cardPosition = card.getBoundingClientRect();
    var cardStyle = getComputedStyle(card);
    this.setCoverPosition(cardPosition);
    this.setCoverColor(cardStyle);
    this.scaleCoverToFillWindow(cardPosition);

    setTimeout (() => {
      window.scroll(0, 0);
      this.pageIsOpen = true;
    }, 300)

  }

  public setCoverPosition(cardPosition) {
    this.cover.style.left = cardPosition.left + 'px';
    this.cover.style.top = cardPosition.top + 'px';
    this.cover.style.width = cardPosition.width + 'px';
    this.cover.style.height = cardPosition.height + 'px';
  }

  public setCoverColor(cardStyle) {
    this.cover.style.backgroundColor = cardStyle.backgroundColor;
  }

  public scaleCoverToFillWindow(cardPosition) {
    var scaleX = this.windowWidth / cardPosition.width;
    var scaleY = this.windowHeight / cardPosition.height;
    var offsetX = (this.windowWidth / 2 - cardPosition.width / 2 - cardPosition.left) / scaleX;
    var offsetY = (this.windowHeight / 2 - cardPosition.height / 2 - cardPosition.top) / scaleY;
    this.cover.style.transform = 'scaleX('+scaleX+') scaleY('+scaleY+') translate3d('+(offsetX)+'px, '+(offsetY)+'px, 0px)';
  }

  public resize() {
    if (this.pageIsOpen) {
      var cardPosition = this.cover.getBoundingClientRect();
      this.setCoverPosition(cardPosition);
      this.scaleCoverToFillWindow(cardPosition);
    }
    this.windowWidth = window.innerWidth;
    this.windowHeight = window.innerHeight;
  }


  animateOutCard() {
    var animCards = document.getElementsByClassName('card-anm');
    for (var i = 0; i < animCards.length; i++) {
       this.addClass(animCards[i])
    }
  }

  addClass(el) {
    setTimeout (() => {
      el.classList.add('out');
    }, 100)
  }

  //function for follow/unfollow
  sendFollowStatus(e, accountData, index){
    e.preventDefault();
    let filters = {};
    filters['offset'] = (this.newCompaniersData.length == 1) ? ((this.selectedPage - 2) * 16) : (this.selectedPage - 1) * 16;
    filters['limit'] = this.limit;

    // console.log("dfdfdf", e)
    if(e.target.className.indexOf("followCustomButton") != -1){
      let action = (this.followLabel[index] =="Following") ?"follow" : 'unfollow';
      this.oppservice.sendFollowRequest({"follow_request":true,"account_id":accountData.account_id,"action":action,"call_from":"landing_page","filters": filters});
      this.companieDataLoading = true;
    }
  }

  //function to change follow button label
  changeFollowLabel(index){
    this.followLabel[index] = (this.followLabel[index] =="Following") ?"Unfollow":"Following";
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
  // ask for database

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
  


}

function chart(arg0: string, options: any) {
  throw new Error('Function not implemented.');
}

