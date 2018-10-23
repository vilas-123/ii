import { Component, OnInit } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';

@Component({
  selector: 'app-analyst-page',
  templateUrl: './analyst-page.component.html',
  styleUrls: ['./analyst-page.component.css']
})
export class AnalystPageComponent implements OnInit {

  winHT: number;
  winWT: number;
  headerHt: number;
  resultHT: number;
  headSpace: number;
 
  analystData = {};
  filterList: any = [];
  filterValueList: any = [];
  fitersObj: any = {};
  keysArr: any = [];
  valuesArr: any = [];
  activeIndex = -1;
  activeCategoryClass = "analyst-list-section active";
  categoryClass = "analyst-list-section";
  storeIcon = "./assets/images/stor-icon.png"


  constructor(private common : CommonServiceService) { }

  ngOnInit() {

    this.analystData = {
        "new_owners": {
          "count": 32.0,
          "filters": {
            "opportunity_owner_names": [
              "Prateek Jain",
              "Vineeth Radhakrishnan",
              "Renu Tiwari",
              "Anshuman Kaushik",
              "Neeraj Saraswat",
              "Jeng Yashing",
              "Chirag Pankaj",
              "Dayanand Madje",
              "Shailendra Kumar Pandey",
              "Chetan Wadkar",
              "Anurag Ummat",
              "Sanjeeb Nayak",
              "Vikas Somani",
              "Bhaskar Joshi",
              "Matthieu Kaci"
            ],
            "opportunity_owner_regions": [
              "Europe",
              "APAC",
              "MECAA",
              "India"
            ],
            "account_names": [
              "Zensar",
              "ZTE Corporation",
              "Tata Housing Development Company Limited",
              "Barque Hotels Private Limited",
              "ESDS Software Solution Private Limited",
              "Samsonite South Asia Private Limited",
              "Chunghwa Telecom Co Limited",
              "ICICI Group",
              "Tata Consultancy Services",
              "KPIT Cummins Infosystems Limited",
              "ISC Software Private Limited",
              "Molex (India) Private Limited",
              "Incedo Inc",
              "Lumax Industries Limited",
              "Greenlam Industries Limited",
              "Interaptus Limited",
              "Etisalat"
            ]
          },
          "opportunities_list": [
            {
              "opportunity_name": "695120-GautamRanjan Tiwari",
              "opportunity_id": "0060O00000nwU3yQAE",
              "account_id": "0012000000nEpiUAAS",
              "account_name": "ISC Software Private Limited",
              "modified_date": "2018-09-29T17:30:52.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 7
            },
            {
              "opportunity_name": "645344-Harshwardhan Kajve",
              "opportunity_id": "0060O00000nG9g5QAC",
              "account_id": "0012000000nEpiUAAS",
              "account_name": "ISC Software Private Limited",
              "modified_date": "2018-09-29T17:30:52.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 3
            },
            {
              "opportunity_name": "MACD - ICICI MANAGED VC RON+WEST PHASE_ON00016419",
              "opportunity_id": "0060O00000sfphRQAQ",
              "account_id": "0012000000BSopIAAT",
              "account_name": "ICICI Group",
              "modified_date": "2018-09-30T11:01:45.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "Upgrade_001FRAN623030115967",
              "opportunity_id": "0060O00000t4klJQAQ",
              "account_id": "0012000001ZoYBAAA3",
              "account_name": "Incedo Inc",
              "modified_date": "2018-09-29T14:20:34.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "[外部郵件] RE: 群創 I6060-727675-2018-05-01 inquiry for VPN service (Innolux) TATA",
              "opportunity_id": "0060O00000sfCFwQAM",
              "account_id": "0012000000E1zuXAAR",
              "account_name": "Chunghwa Telecom Co Limited",
              "modified_date": "2018-09-30T09:00:00.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "15 to 300 M PTP upgrade",
              "opportunity_id": "0060O00000ti4NiQAI",
              "account_id": "0012000001KfWeFAAV",
              "account_name": "Greenlam Industries Limited",
              "modified_date": "2018-09-30T12:05:04.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "TCS_Q3 Renewal_CITI_eServe",
              "opportunity_id": "0060O00000tjIs4QAE",
              "account_id": "0012000000BSqpCAAT",
              "account_name": "Tata Consultancy Services",
              "modified_date": "2018-09-29T14:10:37.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "TCS_Q3 Renewal_EMAP",
              "opportunity_id": "0060O00000tjIsJQAU",
              "account_id": "0012000000BSqpCAAT",
              "account_name": "Tata Consultancy Services",
              "modified_date": "2018-09-29T13:53:43.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "Gurgaon 2 M Mpls",
              "opportunity_id": "0060O00000tjIn4QAE",
              "account_id": "0012000000BSq6pAAD",
              "account_name": "Lumax Industries Limited",
              "modified_date": "2018-09-29T14:13:57.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "TCS_Q3 Renewal_World Bank",
              "opportunity_id": "0060O00000tjaGDQAY",
              "account_id": "0012000000BSqpCAAT",
              "account_name": "Tata Consultancy Services",
              "modified_date": "2018-09-29T12:57:46.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "PR_18-19_KPIT info_5 GVPN link",
              "opportunity_id": "0060O00000rpsEPQAY",
              "account_id": "0012000000BSq3LAAT",
              "account_name": "KPIT Cummins Infosystems Limited",
              "modified_date": "2018-09-30T04:11:41.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "PR_18-19_KPIT Tech_10 GVPN link",
              "opportunity_id": "0060O00000tk2u1QAA",
              "account_id": "0012000000BSq3LAAT",
              "account_name": "KPIT Cummins Infosystems Limited",
              "modified_date": "2018-09-30T16:25:30.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "KPIT GmbH_Up_1 GVPN_33000132275066",
              "opportunity_id": "0060O00000tk32yQAA",
              "account_id": "0012000000BSq3LAAT",
              "account_name": "KPIT Cummins Infosystems Limited",
              "modified_date": "2018-09-30T04:12:17.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "KPIT IMpact_Up+Shift_091PUNE1143006099720",
              "opportunity_id": "0060O00000tk35EQAQ",
              "account_id": "0012000000BSq3LAAT",
              "account_name": "KPIT Cummins Infosystems Limited",
              "modified_date": "2018-09-30T11:43:35.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "KPIT tech_Down_081TOKY623030165828",
              "opportunity_id": "0060O00000tk30dQAA",
              "account_id": "0012000000BSq3LAAT",
              "account_name": "KPIT Cummins Infosystems Limited",
              "modified_date": "2018-09-30T04:09:56.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "PR_18-19_KPIT Tech_9 ILL link",
              "opportunity_id": "0060O00000tk2wgQAA",
              "account_id": "0012000000BSq3LAAT",
              "account_name": "KPIT Cummins Infosystems Limited",
              "modified_date": "2018-09-30T16:27:02.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "Interaptus_52G_IPT_2018",
              "opportunity_id": "0060O00000sfou6QAA",
              "account_id": "00120000013X86EAAS",
              "account_name": "Interaptus Limited",
              "modified_date": "2018-09-29T13:54:54.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "MACD - MACD - Emirates Airline Outstation Project MILTO2 VNO_Viznet",
              "opportunity_id": "0060O00000tjEGDQA2",
              "account_id": "0012000000D07SzAAJ",
              "account_name": "Etisalat",
              "modified_date": "2018-09-29T14:56:44.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "Samsonite South Asia Private Limited - Cloud & MHS",
              "opportunity_id": "0060O00000thNMOQA2",
              "account_id": "0012000000Pn0NVAAZ",
              "account_name": "Samsonite South Asia Private Limited",
              "modified_date": "2018-09-30T14:30:44.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "TCS_Q3 Renewal_Malaysian Airlines",
              "opportunity_id": "0060O00000tkAgdQAE",
              "account_id": "0012000000BSqpCAAT",
              "account_name": "Tata Consultancy Services",
              "modified_date": "2018-09-29T12:47:42.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "TCS_Q3 Renewal_RBC",
              "opportunity_id": "0060O00000tkB0uQAE",
              "account_id": "0012000000BSqpCAAT",
              "account_name": "Tata Consultancy Services",
              "modified_date": "2018-09-30T06:22:00.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "Manual ILL-1951048",
              "opportunity_id": "0060O00000tk8KkQAI",
              "account_id": "0012000000Pn0NVAAZ",
              "account_name": "Samsonite South Asia Private Limited",
              "modified_date": "2018-09-30T07:35:02.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "shifting-091AHME030030708621",
              "opportunity_id": "0060O00000tk9zbQAA",
              "account_id": "0012000000ufoqvAAA",
              "account_name": "Barque Hotels Private Limited",
              "modified_date": "2018-09-29T15:04:37.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "Shifting-HYD-091HYDE623030207938",
              "opportunity_id": "0060O00000tjY6FQAU",
              "account_id": "0012000000ufoqvAAA",
              "account_name": "Barque Hotels Private Limited",
              "modified_date": "2018-09-29T14:45:59.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "UC - VNOC",
              "opportunity_id": "0060O00000uHqo8QAC",
              "account_id": "0012000000qDbmgAAC",
              "account_name": "Tata Housing Development Company Limited",
              "modified_date": "2018-09-29T14:34:11.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "ESDS--New-MPLS-FY18-19",
              "opportunity_id": "0060O00000t7XeuQAE",
              "account_id": "0012000000Hr2P8AAJ",
              "account_name": "ESDS Software Solution Private Limited",
              "modified_date": "2018-09-30T12:10:59.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "zte _ 100 Mbps _ 2 Links ggn",
              "opportunity_id": "0060O00000uHupFQAS",
              "account_id": "001200000119DkOAAU",
              "account_name": "ZTE Corporation",
              "modified_date": "2018-09-30T12:20:05.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "NewILL_40Mbps_Bnglr_Molex",
              "opportunity_id": "0060O00000tjDxLQAU",
              "account_id": "0012000000BSqDyAAL",
              "account_name": "Molex (India) Private Limited",
              "modified_date": "2018-09-29T13:37:29.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "UC - VCaaS",
              "opportunity_id": "0060O00000t87nOQAQ",
              "account_id": "0012000000qDbmgAAC",
              "account_name": "Tata Housing Development Company Limited",
              "modified_date": "2018-09-29T15:56:29.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "PR_18-19_KPIT info_1040835333580",
              "opportunity_id": "0060O00000uI4VMQA0",
              "account_id": "0012000000BSq3LAAT",
              "account_name": "KPIT Cummins Infosystems Limited",
              "modified_date": "2018-09-30T16:27:59.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            },
            {
              "opportunity_name": "PR_18-19_KPIT Tech_44002032275075",
              "opportunity_id": "0060O00000uI4NXQA0",
              "account_id": "0012000000BSq3LAAT",
              "account_name": "KPIT Cummins Infosystems Limited",
              "modified_date": "2018-09-30T04:13:41.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 4
            },
            {
              "opportunity_name": "PR_18-19_GVPN_7 link",
              "opportunity_id": "0060O00000uIMElQAO",
              "account_id": "00120000005nalmAAA",
              "account_name": "Zensar",
              "modified_date": "2018-09-29T13:14:50.000+0000",
              "total_mrc": 0.0,
              "product_names": [

              ],
              "data_requests": 0.0
            }
          ]
        },
        "new_stage_names": {
          "count": 23
        },
        "new_opportunities": {
          "count": 12
        },
        "new_products": {
          "count": 67
        }
      };
    //if data present then create filters
    let i=0;
    let activeCat = "";
    if(!this.common.isEmpty(this.analystData)) {
      for(let key in this.analystData){
        let addClass = "";
        if(!this.common.isEmpty(this.analystData[key].opportunities_list) && this.activeIndex == -1){
          this.createFilters(this.analystData[key].filters);
          activeCat = key;
          this.activeIndex = i;
          addClass = this.activeCategoryClass;
        } else {
          addClass = this.categoryClass;
        }
        let count = (!this.common.isEmpty(this.analystData[key].count)) ? this.analystData[key].count : 0;
        this.keysArr[i] = { "name" : key, "count": count, "class": addClass};
        if(!this.common.isEmpty(this.analystData[key]['opportunities_list'])){
          this.valuesArr = this.analystData[key]['opportunities_list'];
        }
        i++;
      }
    }

    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }
    this.classAddRemovefun('segment', 'add');
  }

  //set active category
  setActiveCategory(item, index){
    this.keysArr[this.activeIndex]['class'] = this.categoryClass;
    this.keysArr[index]['class'] = this.activeCategoryClass;
    this.activeIndex = index;

    this.createFilters(this.analystData[item['name']].filters);
    this.valuesArr = [];
    this.valuesArr = this.analystData[item['name']]['opportunities_list'];

  }

  //create filters
  createFilters(data){
    let filters = [];

    if(!this.common.isEmpty(data)){
      for(let subrow in data) {
              filters.push(subrow);
      }
    }

    this.filterList = Object.assign([], filters);
    this.filterValueList = Object.assign([], filters);
    this.fitersObj = data;

    //set first filter
    // if(!this.common.isEmpty(data)){
    //   this.filterValueList[0] = data[this.filterList[0]][0];
    // }

  }

  //when filter value changed
  changedMainValue(value, filterValue) {
    let activeCat = this.keysArr[this.activeIndex].name;
    if(!this.common.isEmpty(this.analystData[activeCat].filters) && !this.common.isEmpty(this.analystData[activeCat].filters.filterValue)) {
    //   let loc = [];
    //   this.lastData = [];
    //
    //   // console.log("sadasdasdasdasdasd asddasdasd asasddsa",loc);
    //   this.lastData = this.getFilteredData(this.locationData.data[this.locationData.key].locations);
    //   // this.geograph(this.lastData);
    //   this.changeAdditionalData()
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
