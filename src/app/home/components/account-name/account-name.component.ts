import { Component, OnInit,SimpleChanges } from '@angular/core';
import { Router } from '@angular/router';
import { Input } from '@angular/core';
import { ViewChild, ElementRef } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { OpportunitiesService } from 'src/app/shared/services/opportunities-service/opportunities.service';
import { RecommendationService } from 'src/app/shared/services/recommendation/recommendation.service';
import * as introJs from 'intro.js/intro.js';
import { ToastrService } from 'ngx-toastr';
import { MatDialog } from '@angular/material';
import { IPopup, SuiPopupConfig } from 'ng2-semantic-ui';
import { V3PropensityService } from 'src/app/v3-propensity/services/v3-propensity.service';
import { NewRequestFormComponent } from 'src/app/shared/components/new-request-form/new-request-form.component';
import { LocalStorageService } from 'src/app/v3-propensity/services/local-storage.service';
import { DownloadUsageReportFormComponent } from 'src/app/shared/components/download-usage-report-form/download-usage-report-form.component';
import { UploadAsmiDataComponent } from 'src/app/shared/components/upload-asmi-data/upload-asmi-data.component';
import { UploadglobaldataComponent } from 'src/app/shared/components/uploadglobaldata/uploadglobaldata.component';
import { WebTrackingComponent } from 'src/app/competition-market-positioning/components/web-tracking/web-tracking.component';
@Component({
  selector: 'app-account-name',
  templateUrl: './account-name.component.html',
  styleUrls: ['./account-name.component.css'],
})
export class AccountNameComponent implements OnInit {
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
  users = [
    {
      accountName: 'JP Morgan',
      revenueSplit_Score: 1,
      revenueScore: 3,
      finalRevenueScore: 2,
      employeesScore: 4,
      countriesScore: 3,
      geoSplitScore: 1,
      totalgeoSplitScore: 2,
      ictSpend: 4,
      referentialScore: 4,
      industryScore: 3,
      historic: 4,
      portfolioScore: 3,
      productsScore: 3,
      age: null,
      intentScore: 2,
      povScore: 3.5,
    },
    {
      accountName: 'Wells Fargo & Company',
      revenueSplit_Score: 4,
      revenueScore: 3,
      finalRevenueScore: 3.5,
      employeesScore: 3,
      countriesScore: 1,
      geoSplitScore: 4,
      totalgeoSplitScore: 2.5,
      ictSpend: 2,
      referentialScore: 2,
      industryScore: 4,
      historic: 4,
      portfolioScore: 2,
      productsScore: 3,
      age: null,
      intentScore: 3,
      povScore: null,
    },
    {
      accountName: 'APPLE',
      revenueSplit_Score: 4,
      revenueScore: 4,
      finalRevenueScore: 4,
      employeesScore: 3,
      countriesScore: 1,
      geoSplitScore: 4,
      totalgeoSplitScore: 2.5,
      ictSpend: 4,
      referentialScore: 4,
      industryScore: 3,
      historic: 4,
      portfolioScore: 2,
      productsScore: 3,
      age: null,
      intentScore: 3,
      povScore: 3.5,
    },
    {
      accountName: 'Morgan Stanley',
      revenueSplit_Score: 2,
      revenueScore: 3,
      finalRevenueScore: 2.5,
      employeesScore: 2,
      countriesScore: 2,
      geoSplitScore: 4,
      totalgeoSplitScore: 3,
      ictSpend: 3,
      referentialScore: 3,
      industryScore: 3,
      historic: 4,
      portfolioScore: 2,
      productsScore: 3,
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'Boeing Company',
      revenueSplit_Score: 1,
      revenueScore: 3,
      finalRevenueScore: 2,
      employeesScore: 3,
      countriesScore: 2,
      geoSplitScore: 2,
      totalgeoSplitScore: 2,
      ictSpend: 4,
      referentialScore: 4,
      industryScore: 1,
      historic: 4,
      portfolioScore: 3,
      productsScore: 2,
      age: null,
      intentScore: 2,
      povScore: 3,
    },
    {
      accountName: 'VISA INTERNATIONAL SERVICE ASSOCIATION',
      revenueSplit_Score: 1,
      revenueScore: 2,
      finalRevenueScore: 1.5,
      employeesScore: 1,
      countriesScore: 2,
      geoSplitScore: 4,
      totalgeoSplitScore: 3,
      ictSpend: 2,
      referentialScore: 2,
      industryScore: 4,
      historic: 4,
      portfolioScore: 3,
      productsScore: 4,
      age: null,
      intentScore: 2,
      povScore: null,
    },
    {
      accountName: 'BARCLAYS',
      revenueSplit_Score: 1,
      revenueScore: 2,
      finalRevenueScore: 1.5,
      employeesScore: 2,
      countriesScore: 3,
      geoSplitScore: 2,
      totalgeoSplitScore: 2.5,
      ictSpend: 2,
      referentialScore: 2,
      industryScore: 3,
      historic: 4,
      portfolioScore: 1,
      productsScore: 3,
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'STANDARD CHARTERED',
      revenueSplit_Score: 2,
      revenueScore: 1,
      finalRevenueScore: 1.5,
      employeesScore: 2,
      countriesScore: 3,
      geoSplitScore: 2,
      totalgeoSplitScore: 2.5,
      ictSpend: 2,
      referentialScore: 2,
      industryScore: 4,
      historic: 3,
      portfolioScore: 3,
      productsScore: 4,
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'Accenture',
      revenueSplit_Score: 2,
      revenueScore: 3,
      finalRevenueScore: 2.5,
      employeesScore: 4,
      countriesScore: 3,
      geoSplitScore: 4,
      totalgeoSplitScore: 3.5,
      ictSpend: 2,
      referentialScore: 2,
      industryScore: 3,
      historic: 4,
      portfolioScore: 4,
      productsScore: 3,
      age: null,
      intentScore: 3,
      povScore: null,
    },
    {
      accountName: 'BANK OF AMERICA',
      revenueSplit_Score: 2,
      revenueScore: 4,
      finalRevenueScore: 3,
      employeesScore: 3,
      countriesScore: 2,
      geoSplitScore: 4,
      totalgeoSplitScore: 3,
      ictSpend: 4,
      referentialScore: 4,
      industryScore: 4,
      historic: 3,
      portfolioScore: 2,
      productsScore: 2,
      age: null,
      intentScore: 1,
      povScore: 3.5,
    },
    {
      accountName: 'DELL - EMC',
      revenueSplit_Score: 1,
      revenueScore: 4,
      finalRevenueScore: 2.5,
      employeesScore: 3,
      countriesScore: 4,
      geoSplitScore: 4,
      totalgeoSplitScore: 4,
      ictSpend: 3,
      referentialScore: 3,
      industryScore: 3,
      historic: 3,
      portfolioScore: 2,
      productsScore: 4,
      age: null,
      intentScore: 1,
      povScore: 2.5,
    },
    {
      accountName: 'MasterCard India Services Pvt Ltd',
      revenueSplit_Score: 3,
      revenueScore: 1,
      finalRevenueScore: 2,
      employeesScore: 1,
      countriesScore: 3,
      geoSplitScore: 4,
      totalgeoSplitScore: 3.5,
      ictSpend: 2,
      referentialScore: 2,
      industryScore: 4,
      historic: 3,
      portfolioScore: 2,
      productsScore: 4,
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'Goldman Sachs',
      revenueSplit_Score: 2,
      revenueScore: 3,
      finalRevenueScore: 2.5,
      employeesScore: 1,
      countriesScore: 2,
      geoSplitScore: 4,
      totalgeoSplitScore: 3,
      ictSpend: 2,
      referentialScore: 1,
      industryScore: 3,
      historic: 3,
      portfolioScore: 3,
      productsScore: 3,
      age: null,
      intentScore: 2,
      povScore: 3.5,
    },
    {
      accountName: 'PepsiCo Incorporated',
      revenueSplit_Score: 2,
      revenueScore: 3,
      finalRevenueScore: 2.5,
      employeesScore: 4,
      countriesScore: 2,
      geoSplitScore: 1,
      totalgeoSplitScore: 1.5,
      ictSpend: 1,
      referentialScore: 1,
      industryScore: 1,
      historic: 3,
      portfolioScore: 2,
      productsScore: 4,
      age: null,
      intentScore: 3,
      povScore: 3.5,
    },
    {
      accountName: 'Deloitte Consulting',
      revenueSplit_Score: 2,
      revenueScore: 2,
      finalRevenueScore: 2,
      employeesScore: 4,
      countriesScore: 4,
      geoSplitScore: 4,
      totalgeoSplitScore: 4,
      ictSpend: 1,
      referentialScore: 1,
      industryScore: 3,
      historic: 3,
      portfolioScore: 1,
      productsScore: 2,
      age: null,
      intentScore: 1,
      povScore: 2.5,
    },
    {
      accountName: 'Bosch Group',
      revenueSplit_Score: 2,
      revenueScore: 3,
      finalRevenueScore: 2.5,
      employeesScore: 4,
      countriesScore: 4,
      geoSplitScore: 4,
      totalgeoSplitScore: 4,
      ictSpend: 3,
      referentialScore: 3,
      industryScore: 1,
      historic: 3,
      portfolioScore: 4,
      productsScore: 3,
      age: null,
      intentScore: 3,
      povScore: null,
    },
    {
      accountName: 'BNP PARIBAS',
      revenueSplit_Score: 1,
      revenueScore: 3,
      finalRevenueScore: 2,
      employeesScore: 3,
      countriesScore: 3,
      geoSplitScore: 1,
      totalgeoSplitScore: 2,
      ictSpend: 4,
      referentialScore: 4,
      industryScore: 4,
      historic: 3,
      portfolioScore: 3,
      productsScore: 4,
      age: null,
      intentScore: 3,
      povScore: 3.5,
    },
    {
      accountName: 'CITI BANK',
      revenueSplit_Score: 2,
      revenueScore: 3,
      finalRevenueScore: 2.5,
      employeesScore: 3,
      countriesScore: 3,
      geoSplitScore: 4,
      totalgeoSplitScore: 3.5,
      ictSpend: 4,
      referentialScore: 4,
      industryScore: 4,
      historic: 3,
      portfolioScore: 3,
      productsScore: 3,
      age: null,
      intentScore: 1,
      povScore: 4,
    },
    {
      accountName: 'HSBC',
      revenueSplit_Score: 1,
      revenueScore: 2,
      finalRevenueScore: 1.5,
      employeesScore: 3,
      countriesScore: 3,
      geoSplitScore: 4,
      totalgeoSplitScore: 3.5,
      ictSpend: 4,
      referentialScore: 4,
      industryScore: 4,
      historic: 2,
      portfolioScore: 2,
      productsScore: 2,
      age: null,
      intentScore: 2,
      povScore: null,
    },
    {
      accountName: 'Johnson & Johnson Limited',
      revenueSplit_Score: 2,
      revenueScore: 3,
      finalRevenueScore: 2.5,
      employeesScore: 3,
      countriesScore: 3,
      geoSplitScore: 2,
      totalgeoSplitScore: 2.5,
      ictSpend: 2,
      referentialScore: 2,
      industryScore: 2,
      historic: 2,
      portfolioScore: 3,
      productsScore: 3, 
      age: null,
      intentScore: 1,
      povScore: 4,
    },
    {
      accountName: 'KPMG',
      revenueSplit_Score: 2,
      revenueScore: 2,
      finalRevenueScore: 2,
      employeesScore: 4,
      countriesScore: 4,
      geoSplitScore: 4,
      totalgeoSplitScore: 4,
      ictSpend: 2,
      referentialScore: 2,
      industryScore: 3,
      historic: 2,
      portfolioScore: 2,
      productsScore: 3, 
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'CARGILL INDIA PVT LTD',
      revenueSplit_Score: 3,
      revenueScore: 4,
      finalRevenueScore: 3.5,
      employeesScore: 3,
      countriesScore: 3,
      geoSplitScore: 4,
      totalgeoSplitScore: 3.5,
      ictSpend: 3,
      referentialScore: 3,
      industryScore: 3,
      historic: 2,
      portfolioScore: 2,
      productsScore: 2, 
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'Samsung',
      revenueSplit_Score: 1,
      revenueScore: 4,
      finalRevenueScore: 2.5,
      employeesScore: 2,
      countriesScore: 3,
      geoSplitScore: 4,
      totalgeoSplitScore: 3.5,
      ictSpend: 4,
      referentialScore: 4,
      industryScore: 3,
      historic: 2,
      portfolioScore: 2,
      productsScore: 4,
      age: null, 
      intentScore: 3,
      povScore:null,
    },
    {
      accountName: 'DEUTSCHE BANK',
      revenueSplit_Score: 2,
      revenueScore: 2,
      finalRevenueScore: 2,
      employeesScore: 2,
      countriesScore: 3,
      geoSplitScore: 2,
      totalgeoSplitScore: 2.5,
      ictSpend: 4,
      referentialScore: 3,
      industryScore: 4,
      historic: 2,
      portfolioScore: 2,
      productsScore: 3,
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'Hitachi Group',
      revenueSplit_Score: 1,
      revenueScore: 3,
      finalRevenueScore: 2,
      employeesScore: 4,
      countriesScore: 2,
      geoSplitScore: 4,
      totalgeoSplitScore: 3,
      ictSpend: 3,
      referentialScore: 3,
      industryScore: 3,
      historic: 1,
      portfolioScore: 3,
      productsScore: 4,
      age: null,
      intentScore: 1,
      povScore: 3,
    },
    {
      accountName: 'UBS',
      revenueSplit_Score: 3,
      revenueScore: 2,
      finalRevenueScore: 2.5,
      employeesScore: 2,
      countriesScore: 2,
      geoSplitScore: 2,
      totalgeoSplitScore: 2,
      ictSpend: 3,
      referentialScore: 3,
      industryScore: 3,
      historic: 1,
      portfolioScore: 1,
      productsScore: 2,
      age: null,
      intentScore: 3,
      povScore: null,
    },
    {
      accountName: 'Stellantis',
      revenueSplit_Score: 2,
      revenueScore: 4,
      finalRevenueScore: 3,
      employeesScore: 4,
      countriesScore: 1,
      geoSplitScore: 2,
      totalgeoSplitScore: 1.5,
      ictSpend: 4,
      referentialScore: 4,
      industryScore: 1,
      historic: 1,
      portfolioScore: 3,
      productsScore: 2,
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'General Electric Company',
      revenueSplit_Score: 2,
      revenueScore: 3,
      finalRevenueScore: 2.5,
      employeesScore: 3,
      countriesScore: 4,
      geoSplitScore: 4,
      totalgeoSplitScore: 4,
      ictSpend: 3,
      referentialScore: 3,
      industryScore: 1,
      historic: 1,
      portfolioScore: 2,
      productsScore: 3,
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'Unilever',
      revenueSplit_Score: 2,
      revenueScore: 3,
      finalRevenueScore: 2.5,
      employeesScore: 3,
      countriesScore: 3,
      geoSplitScore: 2,
      totalgeoSplitScore: 2.5,
      ictSpend: 1,
      referentialScore: 1,
      industryScore: 1,
      historic: 1,
      portfolioScore: 2,
      productsScore: 3,
      age: null,
      intentScore: 3,
      povScore: 3,
    },
    {
      accountName: 'AXA',
      revenueSplit_Score: 2,
      revenueScore: 4,
      finalRevenueScore: 3,
      employeesScore: 2,
      countriesScore: 3,
      geoSplitScore: 2,
      totalgeoSplitScore: 2.5,
      ictSpend: 4,
      referentialScore: 3,
      industryScore: 1,
      historic: 1,
      portfolioScore: 3,
      productsScore: 4,
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'Ernst & Young Pvt.Ltd.',
      revenueSplit_Score: 2,
      revenueScore: 4,
      finalRevenueScore: 3,
      employeesScore: 4,
      countriesScore: 4,
      geoSplitScore: 4,
      totalgeoSplitScore: 4,
      ictSpend: 2,
      referentialScore: 2,
      industryScore: 3,
      historic: 1,
      portfolioScore: 2,
      productsScore: 2,
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'American Express',
      revenueSplit_Score: 1,
      revenueScore: 2,
      finalRevenueScore: 1.5,
      employeesScore: 4,
      countriesScore: 2,
      geoSplitScore: 4,
      totalgeoSplitScore: 3,
      ictSpend: 4,
      referentialScore: 4,
      industryScore: 4,
      historic: 1,
      portfolioScore: 1,
      productsScore: 2,
      age: null,
      intentScore: 2,
      povScore: null,
    },
    {
      accountName: 'Toyota',
      revenueSplit_Score: 2,
      revenueScore: 4,
      finalRevenueScore: 3,
      employeesScore: 4,
      countriesScore: 2,
      geoSplitScore: 2,
      totalgeoSplitScore: 2,
      ictSpend: 4,
      referentialScore: 4,
      industryScore: 1,
      historic: 1,
      portfolioScore: 1,
      productsScore: 2,
      age: null,
      intentScore: 1,
      povScore: 3.5,
    },
    {
      accountName: 'SOCIETE GENERALE',
      revenueSplit_Score: 1,
      revenueScore: 3,
      finalRevenueScore: 2,
      employeesScore: 3,
      countriesScore: 3,
      geoSplitScore: 2,
      totalgeoSplitScore: 2.5,
      ictSpend: 3,
      referentialScore: 3,
      industryScore: 4,
      historic: 1,
      portfolioScore: 1,
      productsScore: 2,
      age: null,
      intentScore: 2,
      povScore: 3,
    },
    {
      accountName: 'VOLKSWAGEN Aktiengesellschaft',
      revenueSplit_Score: 2,
      revenueScore: 4,
      finalRevenueScore: 3,
      employeesScore: 4,
      countriesScore: 4,
      geoSplitScore: 2,
      totalgeoSplitScore: 3,
      ictSpend: 4,
      referentialScore: 4,
      industryScore: 1,
      historic: 1,
      portfolioScore: 1,
      productsScore: 2,
      age: null,
      intentScore: 1,
      povScore: 4,
    },
    {
      accountName: 'Siemens',
      revenueSplit_Score: 3,
      revenueScore: 3,
      finalRevenueScore: 3,
      employeesScore: 4,
      countriesScore: 3,
      geoSplitScore: 4,
      totalgeoSplitScore: 3.5,
      ictSpend: 3,
      referentialScore: 3,
      industryScore: 2,
      historic: 1,
      portfolioScore: 4,
      productsScore: 4,
      age: null,
      intentScore: 1,
      povScore: 3,
    },
    {
      accountName: 'Trafigura Global Services Pvt Ltd',
      revenueSplit_Score: 4,
      revenueScore: 4,
      finalRevenueScore: 4,
      employeesScore: 1,
      countriesScore: 2,
      geoSplitScore: 4,
      totalgeoSplitScore: 3,
      ictSpend: 3,
      referentialScore: 3,
      industryScore: 3,
      historic: 1,
      portfolioScore: 1,
      productsScore: 1,
      age: null,
      intentScore: 1,
      povScore: 2.5,
    },
    {
      accountName: 'BLOOMBERG',
      revenueSplit_Score: 2,
      revenueScore: 1,
      finalRevenueScore: 1.5,
      employeesScore: 1,
      countriesScore: 1,
      geoSplitScore: 2,
      totalgeoSplitScore: 1.5,
      ictSpend: 1,
      referentialScore: 1,
      industryScore: 2,
      historic: 3,
      portfolioScore: 2,
      productsScore: 2,
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'Intel Corporation',
      revenueSplit_Score: 2,
      revenueScore: 3,
      finalRevenueScore: 2.5,
      employeesScore: 4,
      countriesScore: 3,
      geoSplitScore: 4,
      totalgeoSplitScore: 3.5,
      ictSpend: 2,
      referentialScore: 2,
      industryScore: 3,
      historic: 2,
      portfolioScore: 1,
      productsScore: 2,
      age: null,
      intentScore: 2,
      povScore: null,
    },
    {
      accountName: 'Schneider Electric',
      revenueSplit_Score: 4,
      revenueScore: 2,
      finalRevenueScore: 3,
      employeesScore: 3,
      countriesScore: 4,
      geoSplitScore: 4,
      totalgeoSplitScore: 4,
      ictSpend: 2,
      referentialScore: 2,
      industryScore: 2,
      historic: 2,
      portfolioScore: 2,
      productsScore: 4,
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'Capgemini',
      revenueSplit_Score: 2,
      revenueScore: 2,
      finalRevenueScore: 2,
      employeesScore: 4,
      countriesScore: 2,
      geoSplitScore: 1,
      totalgeoSplitScore: 1.5,
      ictSpend: 1,
      referentialScore: 1,
      industryScore: 3,
      historic: 3,
      portfolioScore: 2,
      productsScore: 4,
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'Smith&Nephew',
      revenueSplit_Score: 2,
      revenueScore: 1,
      finalRevenueScore: 1.5,
      employeesScore: 1,
      countriesScore: 3,
      geoSplitScore: 4,
      totalgeoSplitScore: 3.5,
      ictSpend: 1,
      referentialScore: 1,
      industryScore: 2,
      historic: 4,
      portfolioScore: 3,
      productsScore: 4,
      age: null,
      intentScore: 2,
      povScore: null,
    },
    {
      accountName: 'Maersk',
      revenueSplit_Score: 2,
      revenueScore: 3,
      finalRevenueScore: 2.5,
      employeesScore: 2,
      countriesScore: 4,
      geoSplitScore: 2,
      totalgeoSplitScore: 3,
      ictSpend: 3,
      referentialScore: 3,
      industryScore: 4,
      historic: 4,
      portfolioScore: 2,
      productsScore: 3,
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'Avis Budget Group',
      revenueSplit_Score: 1,
      revenueScore: 1,
      finalRevenueScore: 1,
      employeesScore: 1,
      countriesScore: 4,
      geoSplitScore: 4,
      totalgeoSplitScore: 4,
      ictSpend: 1,
      referentialScore: 1,
      industryScore: 3,
      historic: 1,
      portfolioScore: 1,
      productsScore: 1,
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'SYNNEX Corporation',
      revenueSplit_Score: 2,
      revenueScore: 3,
      finalRevenueScore: 2.5,
      employeesScore: 1,
      countriesScore: 2,
      geoSplitScore: 1,
      totalgeoSplitScore: 1.5,
      ictSpend: 2,
      referentialScore: 2,
      industryScore: 3,
      historic: 2,
      portfolioScore: 3,
      productsScore: 3,
      age: null,
      intentScore: 1,
      povScore: 2,
    },
    {
      accountName: 'Lafarge Holcim',
      revenueSplit_Score: 4,
      revenueScore: 2,
      finalRevenueScore: 3,
      employeesScore: 2,
      countriesScore: 4,
      geoSplitScore: 2,
      totalgeoSplitScore: 3,
      ictSpend: 1,
      referentialScore: 1,
      industryScore: 3,
      historic: 1,
      portfolioScore: 3,
      productsScore: 4,
      age: null,
      intentScore: 2,
      povScore: 2.5,
    },
    {
      accountName: 'HC & EComm. Olx India Private Limited',
      revenueSplit_Score: 1,
      revenueScore: 1,
      finalRevenueScore: 1,
      employeesScore: 1,
      countriesScore: 1,
      geoSplitScore: 2,
      totalgeoSplitScore: 1.5,
      ictSpend: 1,
      referentialScore: 1,
      industryScore: 1,
      historic: 1,
      portfolioScore: 1,
      productsScore: 1,
      age: null,
      intentScore: 1,
      povScore: 2,
    },
    {
      accountName: 'TJX Europe Limited',
      revenueSplit_Score: 1,
      revenueScore: 2,
      finalRevenueScore: 1.5,
      employeesScore: 4,
      countriesScore: 2,
      geoSplitScore: 1,
      totalgeoSplitScore: 1.5,
      ictSpend: 1,
      referentialScore: 1,
      industryScore: 2,
      historic: 1,
      portfolioScore: 1,
      productsScore: 1,
      age: null,
      intentScore: 1,
      povScore: null,
    },
    {
      accountName: 'Johnson Controls Inc',
      revenueSplit_Score: 1,
      revenueScore: 2,
      finalRevenueScore: 1.5,
      employeesScore: 3,
      countriesScore: 4,
      geoSplitScore: 2,
      totalgeoSplitScore: 3,
      ictSpend: 1,
      referentialScore: 1,
      industryScore: 1,
      historic: 2,
      portfolioScore: 2,
      productsScore: 4,
      age: null,
      intentScore: 1,
      povScore: 2.5,
    },
    {
      accountName: 'Citadel Investment Group',
      revenueSplit_Score: 1,
      revenueScore: 1,
      finalRevenueScore: 1,
      employeesScore: 1,
      countriesScore: 1,
      geoSplitScore: 1,
      totalgeoSplitScore: 1,
      ictSpend: 1,
      referentialScore: 1,
      industryScore: 3,
      historic: 1,
      portfolioScore: 2,
      productsScore: 3,
      age: null,
      intentScore: 2,
      povScore: 2.5,
    },
  ];
  pageIsOpen = false;
  windowWidth;
  windowHeight;
  currentCard;
  nCards;
  cards;
  cover:any;
  companyIcon:string;

  maxpage:number = 4;
  selectedPage:any;
  currentPage:any = 1;
  limit:any = 16;
  companieDataLoading = true;
  newCompaniersData = [];
  newCompaniersData1 = 
  [{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/jpmorganchase.com.png", "account_name": "JP Morgan Chase & Co", "account_id": "0012000000BSoiIAAT"},
   {"isV3": true, "clickable":true, "logo_path": "../../../logo_images/wellsfargo.com.png", "account_name": "Wells Fargo & Company", "account_id": "0012000000H6WOiAAN"}, 
   {"isV3": true, "clickable":true, "logo_path": "../../../logo_images/apple.com.png", "account_name": "Apple Incorporated", "account_id": "0012000000E1UqrAAF"}, 
   {"isV3": true, "clickable":true, "logo_path": "../../../logo_images/morganstanley.com.png", "account_name": "Morgan Stanley", "account_id": "0012000000BSophAAD"}, 
   {"isV3": false, "clickable":true, "logo_path": "../../../logo_images/boeing.com.png", "account_name": "THE BOEING COMPANY", "account_id": "0012000000Kdj0bAAB"}, 
   {"isV3": true, "clickable":true, "logo_path": "../../../logo_images/visa.com.png", "account_name": "Visa Inc", "account_id": "00120000006rKrnAAE"},
   {"isV3": true, "clickable":true, "logo_path": "../../../logo_images/barclays.com.png", "account_name": "Barclays Bank PLC", "account_id": "0012000000EUpxVAAT"}, 

   {"isV3": true, "clickable":true, "logo_path": "../../../logo_images/sc.com.png", "account_name": "Standard Chartered Bank", "account_id": "0012000000EUqpZAAT"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/accenture.com.png", "account_name": "Accenture", "account_id": "0012000000BSo2MAAT"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/bankofamerica.com.png", "account_name": "Bank of America Group", "account_id": "0012000000E2MNyAAN"}, 
{"isV3": false, "clickable":true, "logo_path": "../../../logo_images/dell.com.png", "account_name": "Dell Inc", "account_id": "0012000000E1WMyAAN"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/mastercard.co.in.png", "account_name": "Mastercard Incorporated", "account_id": "0012000000LJshXAAT"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/goldmansachs.com.png", "account_name": "Goldman Sachs", "account_id": "0012000000BSop4AAD"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/pepsico.com.png", "account_name": "PepsiCo Incorporated", "account_id": "0012000000CzdAUAAZ"}, 
{"isV3": false, "clickable":true, "logo_path": "../../../logo_images/company.jpg", "account_name": "Deloitte Consulting", "account_id": "0012000001HC6BpAAL"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/bosch.com.png", "account_name": "Bosch Group", "account_id": "0012000000E1z6GAAR"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/group.bnpparibas.png", "account_name": "BNP Paribas Group", "account_id": "0012000000BSojCAAT"}, 
{"isV3": false, "clickable":true, "logo_path": "../../../logo_images/company.jpg", "account_name": "Citi Bank", "account_id": "00120000014CMuKAAW"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/hsbc.com.png", "account_name": "HSBC Group", "account_id": "00120000004vwSNAAY"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/jnj.in.png", "account_name": "Johnson & Johnson Services Inc", "account_id": "0012000000FtOTtAAN"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/home.kpmg.png", "account_name": "KPMG", "account_id": "0012000000G2CSzAAN"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/cargill.com.png", "account_name": "Cargill, Incorporated", "account_id": "0012000000JkmBRAAZ"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/samsung.com.png", "account_name": "Samsung Group", "account_id": "0012000000BSomqAAD"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/db.com.png", "account_name": "Deutsche Bank", "account_id": "0012000000BSoscAAD"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/hitachi.com.png", "account_name": "Hitachi Solutions India Private Limited", "account_id": "00120000012UUobAAG"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/ubs.com.png", "account_name": "UBS", "account_id": "0012000000BSoqiAAD"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/ge.com.png", "account_name": "General Electric Company", "account_id": "0012000000BSooyAAD"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/hul.co.in.png", "account_name": "Unilever PLC", "account_id": "0012000000BSonaAAD"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/axa.com.png", "account_name": "AXA Group", "account_id": "00120000007iJo1AAE"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/ey.com.png", "account_name": "Ernst & Young", "account_id": "0012000000GrRepAAF"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/americanexpress.com.png", "account_name": "American Express Company", "account_id": "0012000000BSonwAAD"}, 
{"isV3": false, "clickable":true, "logo_path": "../../../logo_images/toyota.com.png", "account_name": "Toyota Group", "account_id": "0016700005DHN7uAAH"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/societegenerale.com.png", "account_name": "Societe Generale", "account_id": "0012000000BSoulAAD"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/volkswagenag.com.png", "account_name": "VOLKSWAGEN Aktiengesellschaft", "account_id": "0012000000G5ChHAAV"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/siemens.com.png", "account_name": "Siemens Group", "account_id": "0012000000PqOYSAA3"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/trafigura.com.png", "account_name": "Trafigura", "account_id": "0012000000OQrbEAAT"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/bloomberg.com.png", "account_name": "Bloomberg", "account_id": "0012000000BSoo9AAD"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/intel.com.png", "account_name": "Intel Corporation", "account_id": "0012000000GSDyqAAH"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/se.com.png", "account_name": "Schneider Electric", "account_id": "0012000000BSoujAAD"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/capgemini.com.png", "account_name": "Capgemini", "account_id": "00120000014ux8BAAQ"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/smith-nephew.com.png", "account_name": "Smith&Nephew", "account_id": "0012000000GSMdpAAH"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/maersk.com.png", "account_name": "Maersk", "account_id": "0012000000EtZPvAAN"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/avisbudgetgroup.com.png", "account_name": "Avis Budget Group, Inc.", "account_id": "0010X00004g92XcQAI"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/synnexcorp.com.png", "account_name": "Synnex Corporation", "account_id": "0012000000WTzx9AAD"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/lafargeholcim.com.png", "account_name": "LafargeHolcim Ltd", "account_id": "0010X00004yicJtQAI"}, 
{"isV3": false, "clickable":true, "logo_path": "../../../logo_images/company.jpg", "account_name": "HC & EComm. Olx India Private Limited", "account_id": "0012000001QLkWjAAL"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/tjx.com.png", "account_name": "TJX Europe Limited", "account_id": "0010O000021PlHMQA0"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/johnsoncontrols.com.png", "account_name": "Johnson Controls Inc", "account_id": "0012000000BSojeAAD"}, 
{"isV3": true, "clickable":true, "logo_path": "../../../logo_images/citadel.com.png", "account_name": "Citadel Investment Group", "account_id": "0012000000h9N9UAAU"}]

  followLabel = [];
  showDownloadReportAndUpdateAsmiBtn:boolean = false;
  DownloadReportAndUpdateAsmiEmailIds:any = [];
  showUpdateAsmiBtn:boolean = false;
  showwebtrakBtn:boolean = false;
  constructor(private router: Router,
    private common : CommonServiceService,
    private oppservice:OpportunitiesService,
    private recommendationService: RecommendationService,
    private toastr: ToastrService,
    public dialog: MatDialog,
    private localStorageService:LocalStorageService,
    private v3propensityService : V3PropensityService) { }
    readMore:boolean = true
    visible1:boolean = false
    //hiding info box
    visible:boolean = false  
    //onclick toggling both
    onclick()
    {
      this.readMore = !this.readMore; //not equal to condition
      this.visible = !this.visible
    }
  ngOnInit() {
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
  }
  showCompetitionAnalysisData1(popup:IPopup){
    this.onclick()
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
    debugger
    switch (value) {
      case "rLow":
        {
          this.users = this.users.sort((low, high) => low.revenueSplit_Score - high.revenueSplit_Score);
          break;
        }
        case "rHigh":
        {
          this.users = this.users.sort((low, high) => high.revenueSplit_Score - low.revenueSplit_Score);
          break;
        }  
        case "rLow1":
          {
            this.users = this.users.sort((low, high) => low.revenueScore - high.revenueScore);
            break;
          }
          case "rHigh1":
          {
            this.users = this.users.sort((low, high) => high.revenueScore - low.revenueScore);
            break;
          } 
          case "rLow3":
            {
              this.users = this.users.sort((low, high) => low.finalRevenueScore - high.finalRevenueScore);
              break;
            }
            case "rHigh3":
            {
              this.users = this.users.sort((low, high) => high.finalRevenueScore - low.finalRevenueScore);
              break;
            } 
            case "rLow4":
            {
              this.users = this.users.sort((low, high) => low.employeesScore - high.employeesScore);
              break;
            }
            case "rHigh4":
            {
              this.users = this.users.sort((low, high) => high.employeesScore - low.employeesScore);
              break;
            } 
            case "rLow5":
              {
                this.users = this.users.sort((low, high) => low.countriesScore - high.countriesScore);
                break;
              }
              case "rHigh5":
              {
                this.users = this.users.sort((low, high) => high.countriesScore - low.countriesScore);
                break;
              } 
              case "rLow6":
              {
                this.users = this.users.sort((low, high) => low.geoSplitScore - high.geoSplitScore);
                break;
              }
              case "rHigh6":
              {
                this.users = this.users.sort((low, high) => high.geoSplitScore - low.geoSplitScore);
                break;
              } 
              case "rLow7":
              {
                this.users = this.users.sort((low, high) => low.totalgeoSplitScore - high.totalgeoSplitScore);
                break;
              }
              case "rHigh7":
              {
                this.users = this.users.sort((low, high) => high.totalgeoSplitScore - low.totalgeoSplitScore);
                break;
              } 
              case "rLow8":
              {
                this.users = this.users.sort((low, high) => low.ictSpend - high.ictSpend);
                break;
              }
              case "rHigh8":
              {
                this.users = this.users.sort((low, high) => high.ictSpend - low.ictSpend);
                break;
              }   
              case "rLow9":
                {
                  this.users = this.users.sort((low, high) => low.referentialScore - high.referentialScore);
                  break;
                }
                case "rHigh9":
                {
                  this.users = this.users.sort((low, high) => high.referentialScore - low.referentialScore);
                  break;
                } 
                case "rLow10":
                {
                  this.users = this.users.sort((low, high) => low.industryScore - high.industryScore);
                  break;
                }
                case "rHigh10":
                {
                  this.users = this.users.sort((low, high) => high.industryScore - low.industryScore);
                  break;
                }  
                case "rLow11":
                {
                  this.users = this.users.sort((low, high) => low.historic - high.historic);
                  break;
                }
                case "rHigh11":
                {
                  this.users = this.users.sort((low, high) => high.historic - low.historic);
                  break;
                }   
                case "rLow12":
                  {
                    this.users = this.users.sort((low, high) => low.portfolioScore - high.portfolioScore);
                    break;
                  }
                  case "rHigh12":
                  {
                    this.users = this.users.sort((low, high) => high.portfolioScore - low.portfolioScore);
                    break;
                  } 
                  case "rLow13":
                  {
                    this.users = this.users.sort((low, high) => low.productsScore - high.productsScore);
                    break;
                  }
                  case "rHigh13":
                  {
                    this.users = this.users.sort((low, high) => high.productsScore - low.productsScore);
                    break;
                  } 
                  // case "rLow14":
                  // {
                  //   this.users = this.users.sort((low, high) => low.productsScore - high.productsScore);
                  //   break;
                  // }
                  // case "rHigh14":
                  // {
                  //   this.users = this.users.sort((low, high) => high.productsScore - low.productsScore);
                  //   break;
                  // } 
                  case "rLow15":
                    {
                      this.users = this.users.sort((low, high) => low.age - high.age);
                      break;
                    }
                    case "rHigh15":
                    {
                      this.users = this.users.sort((low, high) => high.age - low.age);
                      break;
                    } 
                    case "rLow16":
                      {
                        this.users = this.users.sort((low, high) => low.intentScore - high.intentScore);
                        break;
                      }
                      case "rHigh16":
                      {
                        this.users = this.users.sort((low, high) => high.intentScore - low.intentScore);
                        break;
                      } 
                      case "rLow17":
                        {
                          this.users = this.users.sort((low, high) => low.povScore - high.povScore);
                          break;
                        }
                        case "rHigh17":
                        {
                          this.users = this.users.sort((low, high) => high.povScore - low.povScore);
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
    // console.log('data',{ "account_request": true, "account_id": data.account_id, 'page': 'propensity' });
    this.newCompaniersData[i] = {
      account_access:data.account_access,
      account_id: data.account_id,
      account_name:data.account_name,
      logo_path: data.logo_path,
      request_sent:true,
      clickable:data.clickable
    }
    this.recommendationService.sendInit({ "account_request": true, "account_id": data.account_id, 'page': 'propensity' });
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
      let action = (this.followLabel[index] == "Following") ? "follow" : 'unfollow';
      this.oppservice.sendFollowRequest({"follow_request":true,"account_id":accountData.account_id,"action":action, "call_from": "landing_page", "filters": filters});
      this.companieDataLoading = true;
    }
  }

  //function to change follow button label
  changeFollowLabel(index){
    this.followLabel[index] = (this.followLabel[index] == "Following") ? "Unfollow": "Following";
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
        section: "Home",
        subsection: "Home",
        widget: "Home",
        showAccountFlag: true,
        zone: "landing page"
      }
    });
  }
  sendTrackData(widget = ""){
    let localData = this.common.getLocalData(0);
    //added call for user activity Prerana 30-10-2020
    this.v3propensityService.sendUserActivity(this.common.accountId, localData['email'], localData['username'], "Home", "", widget, [], "", "", "", "landing page");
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
        section: "Home",
        subsection: "Home",
        widget: "Home",
        zone: "landing page",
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
        section: "Home",
        subsection: "Home",
        widget: "Home",
        zone: "landing page",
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
        section: "Home",
        subsection: "Home",
        widget: "Home",
        zone: "landing page",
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
        section: "Home",
        subsection: "Home",
        widget: "Home",
        zone: "landing page",
        DownloadReportAndUpdateAsmiEmailIds: this.DownloadReportAndUpdateAsmiEmailIds,
        showUpdateAsmiBtn: this.showUpdateAsmiBtn
      }
    });
  }
}
