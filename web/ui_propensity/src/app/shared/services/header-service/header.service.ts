import { Injectable } from '@angular/core';

import { Observable, Observer, of, Subscription } from 'rxjs';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})

export class HeaderService {

  constructor(private socket: Socket) { }
  initType:string;
  // emit query to server
  sendQuery(query: any){
    this.socket.emit("send_query", query);
  }

  sendInit(query){    
    console.log('search call form init');
    this.socket.emit("initial_call", query);
  }

  setSendInit(type) {
    this.initType = type;
  }

  getSendInit() {
    return this.initType;
  }

}
