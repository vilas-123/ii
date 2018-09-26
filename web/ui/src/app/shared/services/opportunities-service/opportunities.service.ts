import { Injectable } from '@angular/core';
import { Observable, Observer, of } from 'rxjs';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';


@Injectable({
  providedIn: 'root'
})
export class OpportunitiesService {

  constructor(private socket: Socket) { }

  getInit() {
       return this.socket
           .fromEvent("intial_data")
           .pipe(map( data => { return data; } ));
   }
   
   sendInit(query){
     this.socket.emit("intial_call", query);

   }
}
