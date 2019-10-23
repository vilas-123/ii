import { Injectable } from '@angular/core';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})
export class CompetitorDashboardService {

  constructor(private socket: Socket) { }

  sendRequest(query){
    this.socket.emit("get_competition_view_dashboard_data", query);
  }

  sendTwitterRequest(query){
    this.socket.emit("get_twitter_view_dashboard_data", query);
  }

  getTwitterData(){
    return this.socket
        .fromEvent("twitter_view_dashboard_data_to_ui")
        .pipe(map( data => { return data; } ));
  }

  getDashboardData(){
    return this.socket
        .fromEvent("competition_view_dashboard_data_to_ui")
        .pipe(map( data => { return data; } ));
  }
}
