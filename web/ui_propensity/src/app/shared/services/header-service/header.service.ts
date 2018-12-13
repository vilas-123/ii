import { Injectable } from '@angular/core';

import { Observable, Observer, of } from 'rxjs';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})

export class HeaderService {

  constructor(private socket: Socket) { }

  // emit query to server
  sendQuery(query: any){
        this.socket.emit("send_query", query);
  }

  sendInit(query){
    console.log('==============> initial_call');
    
    this.socket.emit("initial_call", query);

  } 

}
