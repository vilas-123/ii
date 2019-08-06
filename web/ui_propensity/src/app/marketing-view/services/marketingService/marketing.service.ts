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
}
