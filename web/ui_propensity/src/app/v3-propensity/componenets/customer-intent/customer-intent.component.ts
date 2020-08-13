import { Component, OnInit } from '@angular/core';
import {FormControl, ReactiveFormsModule } from '@angular/forms';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { Subscription } from 'rxjs';
import { V3PropensityService } from '../../services/v3-propensity.service';

@Component({
  selector: 'app-customer-intent',
  templateUrl: './customer-intent.component.html',
  styleUrls: ['./customer-intent.component.css']
})
export class CustomerIntentComponent implements OnInit {
    subSectionsName:any;
    /*marketingData: any = {
    "campaign_data": [
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Sarah Cowell",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Jolie DeVilbiss",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Mike Neal",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Brian Day",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Ron White",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Venkatesh Bagepally",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Tom Daly",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Annette Lafrance",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Derek Bray",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "An-Tzu Chin",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Susan Villalon",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Ed Barquero",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Shreekanth Kulkarni",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },    
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Benjamin Diggles",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Travis Russell",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Mary Ann Davidson",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Venkatesh Hiware",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "John Routh",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Industry Event",
        "name": "Paul Gray",
        "Campaign ID": "7010X000000axWK",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-09-IE-All Portfolios-GartnerInvite",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "ABM",
        "name": "Seemant Mathur",
        "Campaign ID": "7010X000000PD2h",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-04-ABM-MMX-A2P",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q1, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "ABM",
        "name": "Martin May",
        "Campaign ID": "7010X000000PD2h",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-04-ABM-MMX-A2P",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q1, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "ABM",
        "name": "Kirk Elliott",
        "Campaign ID": "7010X000000PD2h",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-04-ABM-MMX-A2P",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q1, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "ABM",
        "name": "Alin Craciun",
        "Campaign ID": "7010X000000PD2h",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-04-ABM-MMX-A2P",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q1, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "ABM",
        "name": "Susan Duncan",
        "Campaign ID": "7010X000000PD2h",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-04-ABM-MMX-A2P",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q1, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "ABM",
        "name": "Saurabh Shrivastava",
        "Campaign ID": "7010X000000PD2h",
        "Reached/Touched": "Reached",
        "Campaign Name": "NA-FY20-04-ABM-MMX-A2P",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q1, 2019"
      },
      {
        "Status": "Member",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Digital Campaign",
        "name": "Antonio Dusi Filho",
        "Campaign ID": "7010X000000aUJp",
        "Reached/Touched": "Reached",
        "Campaign Name": "Global-FY20-05-DC-Mobility-eSIM Q1 and Q2 Acquisition",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q1, 2019"
      },
      {
        "Status": "Attended",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Email Campaign",
        "name": "Trond Renshuslokken",
        "Campaign ID": "7010O000000iZKV",
        "Reached/Touched": "Touched",
        "Campaign Name": "EU_FY19_Gartner_Thankyou_email",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q3, 2018"
      },
      {
        "Status": "Responded",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Inbound",
        "name": "Yusuf Rangwalla",
        "Campaign ID": "7010O000001WDrs",
        "Reached/Touched": "Touched",
        "Campaign Name": "IND_FY19_Inbound Leads",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q2, 2018"
      },
      {
        "Status": "Attended",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Webinar",
        "name": "Sattwik Gavli",
        "Campaign ID": "7010O000001WQ4u",
        "Reached/Touched": "Touched",
        "Campaign Name": "NA_FY19_H-WAN-Webinar-July17",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q2, 2018"
      },
      {
        "Status": "Registered",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Webinar",
        "name": "Sattwik Gavli",
        "Campaign ID": "7010O000001WQ4u",
        "Reached/Touched": "Touched",
        "Campaign Name": "NA_FY19_H-WAN-Webinar-July17",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q2, 2018"
      },
      {
        "Status": "Accepted",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Tata Communications Event",
        "name": "Shahreen Fredrich",
        "Campaign ID": "Tata054",
        "Reached/Touched": "Touched",
        "Campaign Name": "TATA COMMUNICATIONS' NETWORKING COCKTAIL",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q1, 2018"
      },
      {
        "Status": "Attended",
        "Account ID": "0012000000BSqMp",
        "Tactic Type": "Tata Communications Event",
        "name": "Warren Jones",
        "Campaign ID": "Tata038",
        "Reached/Touched": "Touched",
        "Campaign Name": "Canada Champions Club",
        "Account Name": "Oracle",
        "sfdc_id": "0012000000BSqMpAAL",
        "quarter": "Q1, 2018"
      }
    ],
    "filters": {
      "Status": [
        "Attended",
        "Invited",
        "Registered",
        "Member",
        "Touched",
        "Reached",
        "Visited",
        "Accepted",
        "Responded"
      ],
      "quarter": [
        "Q3, 2019",
        "Q2, 2019",
        "Q1, 2019",
        "Q4, 2018",
        "Q3, 2018",
        "Q2, 2018",
        "Q1, 2018"
      ],
      "Tactic Type": [
        "Tata Communications Event",
        "Inbound",
        "Webinar",
        "Digital Campaign",
        "ABM",
        "Email Campaign",
        "Industry Event"
      ]
    }
  };

*/
/*
  intentChart: any = {
    "intent_data" : {
        "Mobility" : {
            "IoT" : [
                {
                    "Domain" : "oracle.com|micros.com",
                    "ID" : "0012000000BSqMp",
                    "Website Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : "",
                        "Month" : 7,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : 2,
                        "28-Jun-2020 to 04-Jul-2020" : 5
                    },
                    "Region Owner" : "Americas",
                    "file_name" : "Tata Agent3 - Intent 360 Report - 11July 2020.xlsx",
                    "Intent_Category" : "Mobility",
                    "Final_Category" : "Researching (High)",
                    "sorted_dates" : [
                        "13-Jun-20",
                        "20-Jun-20",
                        "27-Jun-20",
                        "04-Jul-20",
                        "11-Jul-20"
                    ],
                    "start_date" : "14-Jun-2020",
                    "B2B Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : 82,
                        "Month" : 270,
                        "21-Jun-2020 to 27-Jun-2020" : 60,
                        "14-Jun-2020 to 20-Jun-2020" : 57,
                        "28-Jun-2020 to 04-Jul-2020" : 71
                    },
                    "HQ Region" : "Americas",
                    "Project_ID" : "Top 300, West Coast US, SoSell",
                    "B2B_Intent_Locations" : "San Francisco / Oakland / San Jose, CA|Denver, CO|Houston, TX|West Palm Beach / Fort Pierce, FL|Palm Springs, CA|Phoenix / Prescott, AZ|Raleigh / Durham / Fayetteville, NC|Chicago, IL|Wilkes Barre / Scranton / Hazleton, PA",
                    "Website_Intent_Locations" : "",
                    "Weekly_Status" : {
                        "week4" : "R",
                        "week2" : "R",
                        "week3" : "R",
                        "week1" : "R"
                    },
                    "HQ Country" : "USA",
                    "end_date" : "11-Jul-2020",
                    "Intent_Topic" : "IoT",
                    "Account RTM" : "Direct",
                    "Response" : {
                        "supporting_action" : "Trace and target IP addresses.",
                        "primary_action" : "Target with IP-based advertising  / general digital campaigns.",
                        "description" : "Customer is currently researching solutions but not looking at you (with high levels of interest on B2B websites)."
                    },
                    "Account_Name" : "Oracle"
                }
            ]
        },
        "Digital" : {
            "Machine-to-Machine (M2M)" : [
                {
                    "Domain" : "oracle.com|micros.com",
                    "ID" : "0012000000BSqMp",
                    "Website Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : "",
                        "Month" : 0,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : "",
                        "28-Jun-2020 to 04-Jul-2020" : ""
                    },
                    "Region Owner" : "Americas",
                    "file_name" : "Tata Agent3 - Intent 360 Report - 11July 2020.xlsx",
                    "Intent_Category" : "Digital",
                    "Final_Category" : "Researching (High)",
                    "sorted_dates" : [
                        "13-Jun-20",
                        "20-Jun-20",
                        "27-Jun-20",
                        "04-Jul-20",
                        "11-Jul-20"
                    ],
                    "start_date" : "14-Jun-2020",
                    "B2B Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : 92,
                        "Month" : 320,
                        "21-Jun-2020 to 27-Jun-2020" : 88,
                        "14-Jun-2020 to 20-Jun-2020" : 51,
                        "28-Jun-2020 to 04-Jul-2020" : 89
                    },
                    "HQ Region" : "Americas",
                    "Project_ID" : "Top 300, West Coast US, SoSell",
                    "B2B_Intent_Locations" : "Charlotte, SC|Boston, MA / Manchester, NH|Phoenix / Prescott, AZ|New York Metropolitan Area, NY",
                    "Website_Intent_Locations" : "",
                    "Weekly_Status" : {
                        "week4" : "R",
                        "week2" : "R",
                        "week3" : "R",
                        "week1" : "R"
                    },
                    "HQ Country" : "USA",
                    "end_date" : "11-Jul-2020",
                    "Intent_Topic" : "Machine-to-Machine (M2M)",
                    "Account RTM" : "Direct",
                    "Response" : {
                        "supporting_action" : "Trace and target IP addresses.",
                        "primary_action" : "Target with IP-based advertising  / general digital campaigns.",
                        "description" : "Customer is currently researching solutions but not looking at you (with high levels of interest on B2B websites)."
                    },
                    "Account_Name" : "Oracle"
                }
            ],
            "Artificial Intelligence" : [
                {
                    "Domain" : "oracle.com|micros.com",
                    "ID" : "0012000000BSqMp",
                    "Website Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : "",
                        "Month" : 8,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : 3,
                        "28-Jun-2020 to 04-Jul-2020" : 5
                    },
                    "Region Owner" : "Americas",
                    "file_name" : "Tata Agent3 - Intent 360 Report - 11July 2020.xlsx",
                    "Intent_Category" : "Digital",
                    "Final_Category" : "Unestablished",
                    "sorted_dates" : [
                        "13-Jun-20",
                        "20-Jun-20",
                        "27-Jun-20",
                        "04-Jul-20",
                        "11-Jul-20"
                    ],
                    "start_date" : "14-Jun-2020",
                    "B2B Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : "",
                        "Month" : 0,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : "",
                        "28-Jun-2020 to 04-Jul-2020" : ""
                    },
                    "HQ Region" : "Americas",
                    "Project_ID" : "Top 300, West Coast US, SoSell",
                    "B2B_Intent_Locations" : "",
                    "Website_Intent_Locations" : "",
                    "Weekly_Status" : {
                        "week4" : "-",
                        "week2" : "-",
                        "week3" : "-",
                        "week1" : "-"
                    },
                    "HQ Country" : "USA",
                    "end_date" : "11-Jul-2020",
                    "Intent_Topic" : "Artificial Intelligence",
                    "Account RTM" : "Direct",
                    "Response" : {
                        "supporting_action" : ".",
                        "primary_action" : "No action.",
                        "description" : "Customer is showing inconsistent / low interest (not able to establish a behaviour)."
                    },
                    "Account_Name" : "Oracle"
                }
            ]
        },
        "Security" : {
            "Network Security" : [
                {
                    "Domain" : "oracle.com|micros.com",
                    "ID" : "0012000000BSqMp",
                    "Website Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : "",
                        "Month" : 52,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : "",
                        "28-Jun-2020 to 04-Jul-2020" : 52
                    },
                    "Region Owner" : "Americas",
                    "file_name" : "Tata Agent3 - Intent 360 Report - 11July 2020.xlsx",
                    "Intent_Category" : "Security",
                    "Final_Category" : "Unestablished",
                    "sorted_dates" : [
                        "13-Jun-20",
                        "20-Jun-20",
                        "27-Jun-20",
                        "04-Jul-20",
                        "11-Jul-20"
                    ],
                    "start_date" : "14-Jun-2020",
                    "B2B Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : "",
                        "Month" : 0,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : "",
                        "28-Jun-2020 to 04-Jul-2020" : ""
                    },
                    "HQ Region" : "Americas",
                    "Project_ID" : "Top 300, West Coast US, SoSell",
                    "B2B_Intent_Locations" : "",
                    "Website_Intent_Locations" : "",
                    "Weekly_Status" : {
                        "week4" : "-",
                        "week2" : "-",
                        "week3" : "-",
                        "week1" : "-"
                    },
                    "HQ Country" : "USA",
                    "end_date" : "11-Jul-2020",
                    "Intent_Topic" : "Network Security",
                    "Account RTM" : "Direct",
                    "Response" : {
                        "supporting_action" : ".",
                        "primary_action" : "No action.",
                        "description" : "Customer is showing inconsistent / low interest (not able to establish a behaviour)."
                    },
                    "Account_Name" : "Oracle"
                }
            ]
        },
        "Competitors" : {
            "Bharti Airtel" : [
                {
                    "Domain" : "oracle.com|micros.com",
                    "ID" : "0012000000BSqMp",
                    "Website Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : "",
                        "Month" : 0,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : "",
                        "28-Jun-2020 to 04-Jul-2020" : ""
                    },
                    "Region Owner" : "Americas",
                    "file_name" : "Tata Agent3 - Intent 360 Report - 11July 2020.xlsx",
                    "Intent_Category" : "Competitors",
                    "Final_Category" : "Researching (High)",
                    "sorted_dates" : [
                        "13-Jun-20",
                        "20-Jun-20",
                        "27-Jun-20",
                        "04-Jul-20",
                        "11-Jul-20"
                    ],
                    "start_date" : "14-Jun-2020",
                    "B2B Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : 82,
                        "Month" : 327,
                        "21-Jun-2020 to 27-Jun-2020" : 82,
                        "14-Jun-2020 to 20-Jun-2020" : 80,
                        "28-Jun-2020 to 04-Jul-2020" : 83
                    },
                    "HQ Region" : "Americas",
                    "Project_ID" : "Top 300, West Coast US, SoSell",
                    "B2B_Intent_Locations" : "Atlanta, GA|Minneapolis / St. Paul, MN|Sacramento / Stockton / Modesto, CA|Chicago, IL|Washington, DC|Austin, TX|Detroit, MI|Dallas / Fort Worth, TX|Los Angeles, CA|Philadelphia, PA|Seattle / Tacoma, WA|Boston, MA / Manchester, NH|New York Metropolitan Area, NY|Salt Lake City, UT|San Francisco / Oakland / San Jose, CA|Albany / Schenectady / Troy, NY|Las Vegas, NV|Rapid City, SD|South, ScCT|Little Rock / Pine Bluff, AR|San Antonio, TX|Fort Wayne, IN|Boise, ID|Chattanooga, TN|Wilkes Barre / Scranton / Hazleton, PA|Miami / Fort Lauderdale, FL|Phoenix / Prescott, AZ|Denver, CO",
                    "Website_Intent_Locations" : "",
                    "Weekly_Status" : {
                        "week4" : "R",
                        "week2" : "R",
                        "week3" : "R",
                        "week1" : "R"
                    },
                    "HQ Country" : "USA",
                    "end_date" : "11-Jul-2020",
                    "Intent_Topic" : "Bharti Airtel",
                    "Account RTM" : "Direct",
                    "Response" : {
                        "supporting_action" : "Trace and target IP addresses.",
                        "primary_action" : "Target with IP-based advertising  / general digital campaigns.",
                        "description" : "Customer is currently researching solutions but not looking at you (with high levels of interest on B2B websites)."
                    },
                    "Account_Name" : "Oracle"
                }
            ],
            "Wipro" : [
                {
                    "Domain" : "oracle.com|micros.com",
                    "ID" : "0012000000BSqMp",
                    "Website Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : "",
                        "Month" : 0,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : "",
                        "28-Jun-2020 to 04-Jul-2020" : ""
                    },
                    "Region Owner" : "Americas",
                    "file_name" : "Tata Agent3 - Intent 360 Report - 11July 2020.xlsx",
                    "Intent_Category" : "Competitors",
                    "Final_Category" : "Researching (High)",
                    "sorted_dates" : [
                        "13-Jun-20",
                        "20-Jun-20",
                        "27-Jun-20",
                        "04-Jul-20",
                        "11-Jul-20"
                    ],
                    "start_date" : "14-Jun-2020",
                    "B2B Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : 82,
                        "Month" : 306,
                        "21-Jun-2020 to 27-Jun-2020" : 79,
                        "14-Jun-2020 to 20-Jun-2020" : 59,
                        "28-Jun-2020 to 04-Jul-2020" : 86
                    },
                    "HQ Region" : "Americas",
                    "Project_ID" : "Top 300, West Coast US, SoSell",
                    "B2B_Intent_Locations" : "Baltimore, MD|Chicago, IL|San Francisco / Oakland / San Jose, CA|Huntsville / Florence, AL / Decatur, GA|Memphis, TN|Sydney (North Sydney / Hornsby), NSW",
                    "Website_Intent_Locations" : "",
                    "Weekly_Status" : {
                        "week4" : "R",
                        "week2" : "R",
                        "week3" : "R",
                        "week1" : "R"
                    },
                    "HQ Country" : "USA",
                    "end_date" : "11-Jul-2020",
                    "Intent_Topic" : "Wipro",
                    "Account RTM" : "Direct",
                    "Response" : {
                        "supporting_action" : "Trace and target IP addresses.",
                        "primary_action" : "Target with IP-based advertising  / general digital campaigns.",
                        "description" : "Customer is currently researching solutions but not looking at you (with high levels of interest on B2B websites)."
                    },
                    "Account_Name" : "Oracle"
                }
            ],
            "Fortinet" : [
                {
                    "Domain" : "oracle.com|micros.com",
                    "ID" : "0012000000BSqMp",
                    "Website Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : "",
                        "Month" : 0,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : "",
                        "28-Jun-2020 to 04-Jul-2020" : ""
                    },
                    "Region Owner" : "Americas",
                    "file_name" : "Tata Agent3 - Intent 360 Report - 11July 2020.xlsx",
                    "Intent_Category" : "Competitors",
                    "Final_Category" : "Researching (High)",
                    "sorted_dates" : [
                        "13-Jun-20",
                        "20-Jun-20",
                        "27-Jun-20",
                        "04-Jul-20",
                        "11-Jul-20"
                    ],
                    "start_date" : "14-Jun-2020",
                    "B2B Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : 83,
                        "Month" : 336,
                        "21-Jun-2020 to 27-Jun-2020" : 86,
                        "14-Jun-2020 to 20-Jun-2020" : 81,
                        "28-Jun-2020 to 04-Jul-2020" : 86
                    },
                    "HQ Region" : "Americas",
                    "Project_ID" : "Top 300, West Coast US, SoSell",
                    "B2B_Intent_Locations" : "Denver, CO|New York Metropolitan Area, NY|Boston, MA / Manchester, NH|San Francisco / Oakland / San Jose, CA|Chicago, IL|Los Angeles, CA|Greensboro / High Point / West Salem, NC|Harrisburg / Lancaster / Lebanon / York, PA|Philadelphia, PA|Phoenix / Prescott, AZ|Austin, TX|West Palm Beach / Fort Pierce, FL|Charlotte, SC|Washington, DC|Portland, OR|Baltimore, MD|Dallas / Fort Worth, TX|Detroit, MI|Orlando / Daytona Beach / Melbourne, FL|Miami / Fort Lauderdale, FL|Minneapolis / St. Paul, MN|New Orleans, LA|Savannah, GA|Chattanooga, TN|Cincinnati, OH|Colorado Springs / Pueblo, CO|Dothan, AL|Fresno / Visalia, CA|Houston, TX|Idaho Falls / Pocatello, ID / Jackson, WY|Little Rock / Pine Bluff, AR|Omaha, NE|Portland, ME / Auburn, NH|Sacramento / Stockton / Modesto, CA|Seattle / Tacoma, WA|Tampa / St. Pete / Sarasota, FL|Traverse City / Cadillac, MI|Tri-Cities, TN/VA|Boise, ID|Dayton, OH|Fort Myers / Naples, FL|Hartford / New Haven, CT|Hattiesburg / Laurel, MS|Jacksonville, FL|Palm Springs, CA|Roanoke / Lynchburg, VA|Tyler / Longview, TX|Waco / Temple / Bryan, TX|Columbus, OH|Des Moines / Ames, IA|Grand Rapids / Kalamazoo / Battle Creek, MI|Greenville / New Bern / Washington, NC|Kansas City, MO|Las Vegas, NV|Macon, GA|Reno, NV|Richmond / Petersburg, VA|St. Louis, MO|Albuquerque / Santa Fe, NM|Atlanta, GA|Cleveland / Akron / Canton, OH|Fort Smith / Fayetteville / Springdale / Rogers, AR|Ottumwa, IA / Kirksville, MO|Salt Lake City, UT",
                    "Website_Intent_Locations" : "",
                    "Weekly_Status" : {
                        "week4" : "R",
                        "week2" : "R",
                        "week3" : "R",
                        "week1" : "R"
                    },
                    "HQ Country" : "USA",
                    "end_date" : "11-Jul-2020",
                    "Intent_Topic" : "Fortinet",
                    "Account RTM" : "Direct",
                    "Response" : {
                        "supporting_action" : "Trace and target IP addresses.",
                        "primary_action" : "Target with IP-based advertising  / general digital campaigns.",
                        "description" : "Customer is currently researching solutions but not looking at you (with high levels of interest on B2B websites)."
                    },
                    "Account_Name" : "Oracle"
                }
            ],
            "Reliance Communications" : [
                {
                    "Domain" : "oracle.com|micros.com",
                    "ID" : "0012000000BSqMp",
                    "Website Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : "",
                        "Month" : 0,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : "",
                        "28-Jun-2020 to 04-Jul-2020" : ""
                    },
                    "Region Owner" : "Americas",
                    "file_name" : "Tata Agent3 - Intent 360 Report - 11July 2020.xlsx",
                    "Intent_Category" : "Competitors",
                    "Final_Category" : "Researching (High)",
                    "sorted_dates" : [
                        "13-Jun-20",
                        "20-Jun-20",
                        "27-Jun-20",
                        "04-Jul-20",
                        "11-Jul-20"
                    ],
                    "start_date" : "14-Jun-2020",
                    "B2B Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : 80,
                        "Month" : 331,
                        "21-Jun-2020 to 27-Jun-2020" : 83,
                        "14-Jun-2020 to 20-Jun-2020" : 81,
                        "28-Jun-2020 to 04-Jul-2020" : 87
                    },
                    "HQ Region" : "Americas",
                    "Project_ID" : "Top 300, West Coast US, SoSell",
                    "B2B_Intent_Locations" : "Chicago, IL|Boston, MA / Manchester, NH|Detroit, MI|San Francisco / Oakland / San Jose, CA|Sacramento / Stockton / Modesto, CA|Victoria, BC|Atlanta, GA|Indianapolis, IN|San Diego, CA|Anchorage, AK|Fresno / Visalia, CA|New York Metropolitan Area, NY|Seocho-Gu|Tucson / Sierra Vista, AZ|Orlando / Daytona Beach / Melbourne, FL|Chattanooga, TN|Toronto, ON|Lexington, KY|Portland, OR|Milwaukee, WI",
                    "Website_Intent_Locations" : "",
                    "Weekly_Status" : {
                        "week4" : "R",
                        "week2" : "R",
                        "week3" : "R",
                        "week1" : "R"
                    },
                    "HQ Country" : "USA",
                    "end_date" : "11-Jul-2020",
                    "Intent_Topic" : "Reliance Communications",
                    "Account RTM" : "Direct",
                    "Response" : {
                        "supporting_action" : "Trace and target IP addresses.",
                        "primary_action" : "Target with IP-based advertising  / general digital campaigns.",
                        "description" : "Customer is currently researching solutions but not looking at you (with high levels of interest on B2B websites)."
                    },
                    "Account_Name" : "Oracle"
                }
            ],
            "RingCentral" : [
                {
                    "Domain" : "oracle.com|micros.com",
                    "ID" : "0012000000BSqMp",
                    "Website Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : "",
                        "Month" : 0,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : "",
                        "28-Jun-2020 to 04-Jul-2020" : ""
                    },
                    "Region Owner" : "Americas",
                    "file_name" : "Tata Agent3 - Intent 360 Report - 11July 2020.xlsx",
                    "Intent_Category" : "Competitors",
                    "Final_Category" : "Researching (Low)",
                    "sorted_dates" : [
                        "13-Jun-20",
                        "20-Jun-20",
                        "27-Jun-20",
                        "04-Jul-20",
                        "11-Jul-20"
                    ],
                    "start_date" : "14-Jun-2020",
                    "B2B Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : 59,
                        "Month" : 301,
                        "21-Jun-2020 to 27-Jun-2020" : 80,
                        "14-Jun-2020 to 20-Jun-2020" : 83,
                        "28-Jun-2020 to 04-Jul-2020" : 79
                    },
                    "HQ Region" : "Americas",
                    "Project_ID" : "Top 300, West Coast US, SoSell",
                    "B2B_Intent_Locations" : "Seattle / Tacoma, WA|Sacramento / Stockton / Modesto, CA|Austin, TX|Springfield / Holyoke, MA|Chicago, IL|Los Angeles, CA|Philadelphia, PA|Tampa / St. Pete / Sarasota, FL|Grand Rapids / Kalamazoo / Battle Creek, MI|Atlanta, GA|Boston, MA / Manchester, NH|Nashville, TN|Dallas / Fort Worth, TX|Hartford / New Haven, CT|San Francisco / Oakland / San Jose, CA|Denver, CO|Omaha, NE|Phoenix / Prescott, AZ|Wausau / Rhinelander, WI|New York Metropolitan Area, NY|Pittsburgh, PA|Raleigh / Durham / Fayetteville, NC|Harrisburg / Lancaster / Lebanon / York, PA|Greensboro / High Point / West Salem, NC|Jacksonville, FL|Portland, OR|Washington, DC",
                    "Website_Intent_Locations" : "",
                    "Weekly_Status" : {
                        "week4" : "R",
                        "week2" : "R",
                        "week3" : "R",
                        "week1" : "R"
                    },
                    "HQ Country" : "USA",
                    "end_date" : "11-Jul-2020",
                    "Intent_Topic" : "RingCentral",
                    "Account RTM" : "Direct",
                    "Response" : {
                        "supporting_action" : "Target locations.",
                        "primary_action" : "Include in general digital marketing campaigns.",
                        "description" : "Customer is currently researching solutions but not looking at you (with moderate levels of interest on B2B websites)."
                    },
                    "Account_Name" : "Oracle"
                }
            ]
        },
        "Network" : {
            "Networking Solutions" : [
                {
                    "Domain" : "oracle.com|micros.com",
                    "ID" : "0012000000BSqMp",
                    "Website Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : "",
                        "Month" : 7,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : "",
                        "28-Jun-2020 to 04-Jul-2020" : 7
                    },
                    "Region Owner" : "Americas",
                    "file_name" : "Tata Agent3 - Intent 360 Report - 11July 2020.xlsx",
                    "Intent_Category" : "Network",
                    "Final_Category" : "Unestablished",
                    "sorted_dates" : [
                        "13-Jun-20",
                        "20-Jun-20",
                        "27-Jun-20",
                        "04-Jul-20",
                        "11-Jul-20"
                    ],
                    "start_date" : "14-Jun-2020",
                    "B2B Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : "",
                        "Month" : 0,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : "",
                        "28-Jun-2020 to 04-Jul-2020" : ""
                    },
                    "HQ Region" : "Americas",
                    "Project_ID" : "Top 300, West Coast US, SoSell",
                    "B2B_Intent_Locations" : "",
                    "Website_Intent_Locations" : "",
                    "Weekly_Status" : {
                        "week4" : "-",
                        "week2" : "-",
                        "week3" : "-",
                        "week1" : "-"
                    },
                    "HQ Country" : "USA",
                    "end_date" : "11-Jul-2020",
                    "Intent_Topic" : "Networking Solutions",
                    "Account RTM" : "Direct",
                    "Response" : {
                        "supporting_action" : ".",
                        "primary_action" : "No action.",
                        "description" : "Customer is showing inconsistent / low interest (not able to establish a behaviour)."
                    },
                    "Account_Name" : "Oracle"
                }
            ],
            "Managed Service Providers (MSP)" : [
                {
                    "Domain" : "oracle.com|micros.com",
                    "ID" : "0012000000BSqMp",
                    "Website Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : "",
                        "Month" : 0,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : "",
                        "28-Jun-2020 to 04-Jul-2020" : ""
                    },
                    "Region Owner" : "Americas",
                    "file_name" : "Tata Agent3 - Intent 360 Report - 11July 2020.xlsx",
                    "Intent_Category" : "Network",
                    "Final_Category" : "Researching (High)",
                    "sorted_dates" : [
                        "13-Jun-20",
                        "20-Jun-20",
                        "27-Jun-20",
                        "04-Jul-20",
                        "11-Jul-20"
                    ],
                    "start_date" : "14-Jun-2020",
                    "B2B Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : 83,
                        "Month" : 332,
                        "21-Jun-2020 to 27-Jun-2020" : 83,
                        "14-Jun-2020 to 20-Jun-2020" : 80,
                        "28-Jun-2020 to 04-Jul-2020" : 86
                    },
                    "HQ Region" : "Americas",
                    "Project_ID" : "Top 300, West Coast US, SoSell",
                    "B2B_Intent_Locations" : "Los Angeles, CA|Dallas / Fort Worth, TX|San Francisco / Oakland / San Jose, CA|Sacramento / Stockton / Modesto, CA|Boston, MA / Manchester, NH|Milwaukee, WI|Austin, TX|Chicago, IL|Atlanta, GA|Des Moines / Ames, IA|Detroit, MI|Orlando / Daytona Beach / Melbourne, FL|Terre Haute, IN|Denver, CO|Peoria / Bloomington, IL|Portland, OR|Spokane, WA|Charleston / Huntington, WV|St. Louis, MO|Flint / Saginaw / Bay City, MI|Myrtle Beach / Florence, SC|Washington, DC|Wheeling, WV / Steubenville, OH|Mobile, AL / Pensacola / Fort Walton, FL|Phoenix / Prescott, AZ|Greensboro / High Point / West Salem, NC|Houston, TX",
                    "Website_Intent_Locations" : "",
                    "Weekly_Status" : {
                        "week4" : "R",
                        "week2" : "R",
                        "week3" : "R",
                        "week1" : "R"
                    },
                    "HQ Country" : "USA",
                    "end_date" : "11-Jul-2020",
                    "Intent_Topic" : "Managed Service Providers (MSP)",
                    "Account RTM" : "Direct",
                    "Response" : {
                        "supporting_action" : "Trace and target IP addresses.",
                        "primary_action" : "Target with IP-based advertising  / general digital campaigns.",
                        "description" : "Customer is currently researching solutions but not looking at you (with high levels of interest on B2B websites)."
                    },
                    "Account_Name" : "Oracle"
                }
            ]
        },
        "Cloud & Hosting" : {
            "Disaster Recovery as a Service (DRaaS)" : [
                {
                    "Domain" : "oracle.com|micros.com",
                    "ID" : "0012000000BSqMp",
                    "Website Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : "",
                        "Month" : 0,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : "",
                        "28-Jun-2020 to 04-Jul-2020" : ""
                    },
                    "Region Owner" : "Americas",
                    "file_name" : "Tata Agent3 - Intent 360 Report - 11July 2020.xlsx",
                    "Intent_Category" : "Cloud & Hosting",
                    "Final_Category" : "Researching (Low)",
                    "sorted_dates" : [
                        "13-Jun-20",
                        "20-Jun-20",
                        "27-Jun-20",
                        "04-Jul-20",
                        "11-Jul-20"
                    ],
                    "start_date" : "14-Jun-2020",
                    "B2B Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : 79,
                        "Month" : 316,
                        "21-Jun-2020 to 27-Jun-2020" : 89,
                        "14-Jun-2020 to 20-Jun-2020" : 89,
                        "28-Jun-2020 to 04-Jul-2020" : 59
                    },
                    "HQ Region" : "Americas",
                    "Project_ID" : "Top 300, West Coast US, SoSell",
                    "B2B_Intent_Locations" : "Austin, TX|Tampa / St. Pete / Sarasota, FL|Montgomery / Selma, AL|San Francisco / Oakland / San Jose, CA|Providence, RI / New Bedford, MA|Detroit, MI",
                    "Website_Intent_Locations" : "",
                    "Weekly_Status" : {
                        "week4" : "R",
                        "week2" : "R",
                        "week3" : "R",
                        "week1" : "R"
                    },
                    "HQ Country" : "USA",
                    "end_date" : "11-Jul-2020",
                    "Intent_Topic" : "Disaster Recovery as a Service (DRaaS)",
                    "Account RTM" : "Direct",
                    "Response" : {
                        "supporting_action" : "Target locations.",
                        "primary_action" : "Include in general digital marketing campaigns.",
                        "description" : "Customer is currently researching solutions but not looking at you (with moderate levels of interest on B2B websites)."
                    },
                    "Account_Name" : "Oracle"
                }
            ],
            "Cloud Computing" : [
                {
                    "Domain" : "oracle.com|micros.com",
                    "ID" : "0012000000BSqMp",
                    "Website Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : "",
                        "Month" : 11,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : "",
                        "28-Jun-2020 to 04-Jul-2020" : 11
                    },
                    "Region Owner" : "Americas",
                    "file_name" : "Tata Agent3 - Intent 360 Report - 11July 2020.xlsx",
                    "Intent_Category" : "Cloud & Hosting",
                    "Final_Category" : "Unestablished",
                    "sorted_dates" : [
                        "13-Jun-20",
                        "20-Jun-20",
                        "27-Jun-20",
                        "04-Jul-20",
                        "11-Jul-20"
                    ],
                    "start_date" : "14-Jun-2020",
                    "B2B Intent" : {
                        "05-Jul-2020 to 11-Jul-2020" : 51,
                        "Month" : 101,
                        "21-Jun-2020 to 27-Jun-2020" : "",
                        "14-Jun-2020 to 20-Jun-2020" : 50,
                        "28-Jun-2020 to 04-Jul-2020" : ""
                    },
                    "HQ Region" : "Americas",
                    "Project_ID" : "Top 300, West Coast US, SoSell",
                    "B2B_Intent_Locations" : "Portland, OR|Philadelphia, PA|Denver, CO|Phoenix / Prescott, AZ|San Francisco / Oakland / San Jose, CA|Orlando / Daytona Beach / Melbourne, FL|Perth (Inner), WA|Sacramento / Stockton / Modesto, CA|Milwaukee, WI|Albuquerque / Santa Fe, NM|Detroit, MI|Boston, MA / Manchester, NH",
                    "Website_Intent_Locations" : "",
                    "Weekly_Status" : {
                        "week4" : "R",
                        "week2" : "-",
                        "week3" : "-",
                        "week1" : "-"
                    },
                    "HQ Country" : "USA",
                    "end_date" : "11-Jul-2020",
                    "Intent_Topic" : "Cloud Computing",
                    "Account RTM" : "Direct",
                    "Response" : {
                        "supporting_action" : ".",
                        "primary_action" : "No action.",
                        "description" : "Customer is showing inconsistent / low interest (not able to establish a behaviour)."
                    },
                    "Account_Name" : "Oracle"
                }
            ]
        }
    }
};
*/
subSectionList = ["Intent Report","Marketing Campaign"];
intentChart:any;
marketingData:any;
subSectionData: any;  
opSubscription: Subscription;
customerIntentView: any;
filterData:any;
datatosend:any;
selectedTab:any;
constructor(private route: ActivatedRoute,  private router: Router,
    private v3propensityService : V3PropensityService ) { }
  
  ngOnInit() {    
    this.datatosend = {
        "section_name" : "customer_intent",
        "sub_section_name" : "",
        "widget_name": "",
        "filters" : []        
    };


    
    // this.route.params.subscribe((params: Params) => {
    //     console.log("Route Params: ",params);
    // });

      //To send Requsett
      this.v3propensityService.requestForCustomerIntent(this.datatosend);
      //Response of customer intent
      this.opSubscription = this.v3propensityService.responseForCustomerIntent().subscribe(
        (msg: any)  => {
             this.customerIntentView = msg;
            if(msg.hasOwnProperty('section_data')){
                this.subSectionsName = msg.section_data.sub_sections_name;
                console.log("SUBSECTION NAMES LIST",this.subSectionsName);
                if(msg.section_data.hasOwnProperty('sub_section_data'))
                this.subSectionData = msg.section_data.sub_section_data;
                console.log("Subsection Data:",this.subSectionData);
                this.intentChart = msg.section_data.sub_section_data.widgets_data[0].widget_data;
                console.log("intentChart Data:",this.intentChart);
                //this.filterData = msg.section_data.sub_section_data.widgets_data[0].widget_filter;
                //this.marketingData = push(this.intentChart,this.filterData)
              //  console.log("filterData Data:",this.filterData);

            }
             console.log('customerIntentView:  ',msg);
       });

    }

}
