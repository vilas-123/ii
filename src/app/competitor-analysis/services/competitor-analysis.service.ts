import { Injectable } from '@angular/core';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})
export class CompetitorAnalysisService {

  constructor(private socket: Socket) { }

  sendTextRequest(query){
    this.socket.emit("classify_competition_data", query);
  }

  getData(){
    return this.socket
        .fromEvent("classify_competition_data_to_ui")
        .pipe(map( data => { return data; } ));
  }
}
