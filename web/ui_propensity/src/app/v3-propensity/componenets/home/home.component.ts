import { Component, OnInit } from '@angular/core';

@Component({
  selector: 'app-home',
  templateUrl: './home.component.html',
  styleUrls: ['./home.component.css']
})
export class HomeComponent implements OnInit {    
  myCarouselOptions={items: 1, dots: true, nav: true};
  myCarouselData =["ss1","ss2","ss3","sdf4","sdfdf5","ffff6"];
  loadProductFitment: boolean;
  productFitmentInfo = ["NLP", "Global VPN", "Global VPN2", "Global VPN3" ,"Global VPN4"];
  intentSummaryInfo = ["IntentSummary", "Intent Sumary VPN", "Intent Sumary VPN 2", "Intent Sumary VPN 3" ,"Intent Sumary VPN4"];
  researchReportTxt = "Lorem Ipsum is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry's standard dummy text ever since the 1500s, when an unknown printer took a galley of type and scrambled it to make a type specimen book. It has survived not only five centuries, but also the leap into electronic typesetting, remaining essentially unchanged. It was popularised in the 1960s with the release of Letraset sheets containing Lorem Ipsum passages, and more recently with desktop publishing software like Aldus PageMaker including versions of Lorem Ipsum.";  
  newInsightPlaceholderTxt = "Lorem Ipsum Place Holder txt";
  newInsightTxt = " Lorem Ipsum text";
  sitemapContentInfo = { "sitemapheadtitle": "Sitemap - Where to Find What",
    sitemapInfoList: [{
    "sitemaptitle": "Potential Opurtunities1",
    "sitemapsubtitle": "What can Tata Communication Do for Customers1",
    "sitemapdesc": "What is the next proposition we could pitch to the account and why1"
  },
  {
    "sitemaptitle": "Potential Opurtunities2",
    "sitemapsubtitle": "What can Tata Communication Do for Customers2",
    "sitemapdesc": "What is the next proposition we could pitch to the account and why2"
  },
  {
    "sitemaptitle": "Potential Opurtunities3",
    "sitemapsubtitle": "What can Tata Communication Do for Customers3",
    "sitemapdesc": "What is the next proposition we could pitch to the account and why3"
  },
  {
    "sitemaptitle": "Potential Opurtunities4",
    "sitemapsubtitle": "What can Tata Communication Do for Customers4",
    "sitemapdesc": "What is the next proposition we could pitch to the account and why4"
  },
  {
    "sitemaptitle": "Potential Opurtunities5",
    "sitemapsubtitle": "What can Tata Communication Do for Customers5",
    "sitemapdesc": "What is the next proposition we could pitch to the account and why5"
  },
  {
    "sitemaptitle": "Potential Opurtunities6",
    "sitemapsubtitle": "What can Tata Communication Do for Customers6",
    "sitemapdesc": "What is the next proposition we could pitch to the account and why5"
  }]
};

  constructor() { }
  ngOnInit() {
    console.log("inside home component");
  }

}
