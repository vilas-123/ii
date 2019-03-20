import { Injectable } from '@angular/core';
import { Observable, Observer, of } from 'rxjs';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})
export class CompanyDetailsService {

  constructor(private socket: Socket) { }

  //get company overview
  getOverview() {
       return this.socket
           .fromEvent("tata_overview_to_ui")
           .pipe(map( data => { return data; } ));
   }

   //get intent data
   getIntentData(){
     return this.socket
         .fromEvent("salesforce_intent_data_to_ui")
         .pipe(map( data => { return data; } ));
   }

   //get company logo
   getLogo() {
        return this.socket
            .fromEvent("logo_and_opp_to_ui")
            .pipe(map( data => { return data; } ));
    }

  //get company ICT data
   getIctData(){
     return this.socket
         .fromEvent("tata_ict_to_ui")
         .pipe(map( data => { return data; } ));
   }

   //get company finance data
    getFinanceData(){
      return this.socket
          .fromEvent("tata_finance_to_ui")
          .pipe(map( data => { return data; } ));
    }

   //get company recent development data
   getRecentDevelopmentData(){
    return this.socket
        .fromEvent("tata_recent_development_data_to_ui")
        .pipe(map( data => { return data; } ));
  }

  //get company swot data
  getSwotData(){
   return this.socket
       .fromEvent("tata_swot_to_ui")
       .pipe(map( data => { return data; } ));
  }

  // get company tata_strategy data
  getStrategyData(){
    return this.socket
        .fromEvent("tata_strategy_to_ui")
        .pipe(map( data => { return data; } ));
  }

  //get company sharepoint data
  getSharepointData(){
    return this.socket
      .fromEvent("tata_sharepoint_to_platform")
      .pipe(map( data => { return data; } ));
  }

  //get company heatmap data
  getHeatmapData(){
    return this.socket
      .fromEvent("tata_heatmap_data_to_ui")
      .pipe(map( data => { return data; } ));
    }

    //get opportunities
    getOpportunities(){
      return this.socket
        .fromEvent("opportunity_page_data_to_ui")
        .pipe(map( data => { return data; } ));
    }

    getHomeInitData() {
      return this.socket
        .fromEvent("initial_data")
        .pipe(map( data => { return data; } ));
    }

    //get company location map details
    getLocationMap() {
      return this.socket
        .fromEvent("tata_geographic_presence_to_ui")
        .pipe(map( data => { return data; } ));
    }

   sendInit(query){
     this.socket.emit("send_query_salesforce", query);
   }

   sendFeedBackFromData(data){
    this.socket.emit("save_user_inputs", data);
    console.log('query=>',data)
  }

}
