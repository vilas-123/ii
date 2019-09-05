import { Injectable } from '@angular/core';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})
export class MarketingDependencyService {

  constructor(private socket: Socket) { }

  getOptions(){
    return this.socket
        .fromEvent("marketing_dependency_data_to_ui")
        .pipe(map( data => { return data; } ));
  }

  getPlayData(){
    return this.socket
        .fromEvent("marketing_dependency_data_to_play")
        .pipe(map( data => { return data; } ));
  }

  sendDataRequest(query){
    this.socket.emit("marketing_dependency_call", query);
  }
}
