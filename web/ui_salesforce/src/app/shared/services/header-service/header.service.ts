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
    this.socket.emit("send_query_salesforce", query);
  }

}
