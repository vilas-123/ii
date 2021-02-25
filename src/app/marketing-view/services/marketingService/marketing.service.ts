import { Injectable } from '@angular/core';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})
export class MarketingService {

  constructor(private socket: Socket) { }

  sendInit(query){
    query['flow_key'] = "campaign_builder";
    this.socket.emit("get_marketing_view_data", query);
  }

  getMarketingViewData(){
    return this.socket
        .fromEvent("marketing_view_data_to_ui")
        .pipe(map( data => { return data; } ));
  }

  sendAnalyzerRequest(query, sendFlowKey = true){
    if(sendFlowKey){
      query['flow_key'] = "campaign_analyzer";
    }

    this.socket.emit("get_marketing_view_data", query);
  }

  getAnalyzerData(){
    return this.socket
        .fromEvent("campaign_analyzer_data_to_ui")
        .pipe(map( data => { return data; } ));
  }

  getTableData(){
    return this.socket
        .fromEvent("campaign_analyzer_pagination_data_to_ui")
        .pipe(map( data => { return data; } ));
  }
}
