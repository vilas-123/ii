import { Injectable } from '@angular/core';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})
export class TwitterService {

  constructor(private socket: Socket) { }

  sendOptionRequest(query){
    this.socket.emit("competition_view_correction", query);
  }

  getOptions(){
    return this.socket
        .fromEvent("competition_view_correction_to_ui")
        .pipe(map( data => { return data; } ));
  }
}
