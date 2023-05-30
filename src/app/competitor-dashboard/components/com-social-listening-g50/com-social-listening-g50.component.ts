import { Component, OnInit, Renderer2, ViewChild, ElementRef, OnDestroy, AfterViewInit, AfterContentChecked, HostListener } from '@angular/core';
import { Chart } from 'chart.js';
import { CompetitorDashboardService } from '../../services/competitor-dashboard.service';
import { Subscription } from 'rxjs';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { reduce } from 'rxjs/operators';
import { Options, LabelType } from 'ng5-slider';
import { ChartsModule } from 'ng2-charts';
import * as d3 from 'd3';
import * as d3Cloud from "d3-cloud";
import 'chartjs-plugin-labels';
import * as moment from 'moment';
import 'chartjs-plugin-piechart-outlabels';
import 'chartjs-plugin-doughnutlabel';
import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';

@Component({
  selector: 'app-com-social-listening-g50',
  templateUrl: './com-social-listening-g50.component.html',
  styleUrls: ['./com-social-listening-g50.component.css']
})

export class ComSocialListeningG50Component implements OnInit, OnDestroy {

 
  constructor(private competitorDashboardService: CompetitorDashboardService, public common : CommonServiceService, public renderer: Renderer2, public breakpointObserver: BreakpointObserver) { }
  visible1:boolean = true;
  newCompaniersData1 = 
  [{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/jpmorganchase.com.png","account_name":"JP Morgan Chase & Co","account_id":"0012000000BSoiIAAT"},
   {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/wellsfargo.com.png","account_name":"Wells Fargo & Company","account_id":"0012000000H6WOiAAN"}, 
   {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/apple.com.png","account_name":"Apple Incorporated","account_id":"0012000000E1UqrAAF"}, 
   {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/morganstanley.com.png","account_name":"Morgan Stanley","account_id":"0012000000BSophAAD"}, 
   {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/boeing.com.png","account_name":"THE BOEING COMPANY","account_id":"0012000000Kdj0bAAB"}, 
   {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/visa.com.png","account_name":"Visa Inc","account_id":"00120000006rKrnAAE"},
   {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/barclays.com.png","account_name":"Barclays Bank PLC","account_id":"0012000000EUpxVAAT"}, 
   {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/teleperformance.com.png","account_name":"Teleperformance","account_id":"0012000000o0ISgAAM"},
   {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/concentrix.com.png","account_name":"Concentrix","account_id":"0012000000fPfggAAC"},
   {"isV3": true,"clickable":true,"logo_path":"../../../logo_images/intertrustgroup.com.png","account_name":"CSC (Intertrust Group)","account_id":"0012000000QuwAfAAJ"},
   
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/accenture.com.png","account_name":"Accenture","account_id":"0012000000BSo2MAAT"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/bankofamerica.com.png","account_name":"Bank of America Group","account_id":"0012000000E2MNyAAN"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/dell.com.png","account_name":"Dell Inc","account_id":"0012000000E1WMyAAN"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/mastercard.co.in.png","account_name":"Mastercard Incorporated","account_id":"0012000000LJshXAAT"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/goldmansachs.com.png","account_name":"Goldman Sachs","account_id":"0012000000BSop4AAD"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/pepsico.com.png","account_name":"PepsiCo Incorporated","account_id":"0012000000CzdAUAAZ"}, 
{"isV3": false,"clickable":true,"logo_path":"../../../logo_images/company.jpg","account_name":"Deloitte Consulting","account_id":"0012000001HC6BpAAL"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/bosch.com.png","account_name":"Bosch Group","account_id":"0012000000E1z6GAAR"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/group.bnpparibas.png","account_name":"BNP Paribas Group","account_id":"0012000000BSojCAAT"}, 
/*{"isV3": false,"clickable":true,"logo_path":"../../../logo_images/company.jpg","account_name":"Citi Bank","account_id":"00120000014CMuKAAW"}, */
{"isV3": false,"clickable":true,"logo_path":"../../../logo_images/citigroup.com.png","account_name":"Citi Bank","account_id":"00120000014CMuKAAW"},
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/hsbc.com.png","account_name":"HSBC Group","account_id":"00120000004vwSNAAY"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/jnj.in.png","account_name":"Johnson & Johnson Services Inc","account_id":"0012000000FtOTtAAN"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/home.kpmg.png","account_name":"KPMG","account_id":"0012000000G2CSzAAN"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/cargill.com.png","account_name":"Cargill, Incorporated","account_id":"0012000000JkmBRAAZ"}, 

{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/db.com.png","account_name":"Deutsche Bank","account_id":"0012000000BSoscAAD"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/hitachi.com.png","account_name":"Hitachi Solutions India Private Limited","account_id":"00120000012UUobAAG"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/ubs.com.png","account_name":"UBS","account_id":"0012000000BSoqiAAD"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/ge.com.png","account_name":"General Electric Company","account_id":"0012000000BSooyAAD"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/hul.co.in.png","account_name":"Unilever PLC","account_id":"0012000000BSonaAAD"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/axa.com.png","account_name":"AXA Group","account_id":"00120000007iJo1AAE"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/ey.com.png","account_name":"Ernst & Young","account_id":"0012000000GrRepAAF"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/americanexpress.com.png","account_name":"American Express Company","account_id":"0012000000BSonwAAD"}, 
/*{"isV3": false,"clickable":true,"logo_path":"../../../logo_images/toyota.com.png","account_name":"Toyota Group","account_id":"0016700005DHN7uAAH"}, */
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/societegenerale.com.png","account_name":"Societe Generale","account_id":"0012000000BSoulAAD"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/volkswagenag.com.png","account_name":"VOLKSWAGEN Aktiengesellschaft","account_id":"0012000000G5ChHAAV"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/siemens.com.png","account_name":"Siemens Group","account_id":"0012000000PqOYSAA3"}, 
/*{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/trafigura.com.png","account_name":"Trafigura","account_id":"0012000000OQrbEAAT"}, */
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/bloomberg.com.png","account_name":"Bloomberg","account_id":"0012000000BSoo9AAD"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/intel.com.png","account_name":"Intel Corporation","account_id":"0012000000GSDyqAAH"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/se.com.png","account_name":"Schneider Electric","account_id":"0012000000BSoujAAD"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/capgemini.com.png","account_name":"Capgemini","account_id":"00120000014ux8BAAQ"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/smith-nephew.com.png","account_name":"Smith&Nephew","account_id":"0012000000GSMdpAAH"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/maersk.com.png","account_name":"Maersk","account_id":"0012000000EtZPvAAN"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/avisbudgetgroup.com.png","account_name":"Avis Budget Group, Inc.","account_id":"0010X00004g92XcQAI"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/synnexcorp.com.png","account_name":"Synnex Corporation","account_id":"0012000000WTzx9AAD"}, 
/*{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/lafargeholcim.com.png","account_name":"LafargeHolcim Ltd","account_id":"0010X00004yicJtQAI"},*/ 
/*{"isV3": false,"clickable":true,"logo_path":"../../../logo_images/company.jpg","account_name":"HC & EComm. Olx India Private Limited","account_id":"0012000001QLkWjAAL"}, */
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/tjx.com.png","account_name":"TJX Europe Limited","account_id":"0010O000021PlHMQA0"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/johnsoncontrols.com.png","account_name":"Johnson Controls Inc","account_id":"0012000000BSojeAAD"}, 
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/citadel.com.png","account_name":"Citadel Investment Group","account_id":"0012000000h9N9UAAU"},
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/honeywell.com.png","account_name":"Honeywell International","account_id":"0012000000E1z39AAB"},
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/company.jpg","account_name":"Hitachi ABB Power Grids Ltd.","account_id":"0016700005MupYnAAJ"},
{"isV3": true,"clickable":true,"logo_path":"../../../logo_images/fcagroup.com.png","account_name":"FCA FIAT CHRYSLER AUTOMÓVEIS BRASIL LTDA","account_id":"0010O00002ITXvaQAH"}]

    ngOnInit() { 
      //console.log(' Data new dinesh == ',this.common.sendClickEvent(false));  
      this.common.sendClickEvent(false); 
    }

    ngOnDestroy() {
      
    }
  
}