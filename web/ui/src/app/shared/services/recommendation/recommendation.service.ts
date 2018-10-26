import { Injectable } from '@angular/core';
import { Socket } from 'ngx-socket-io';

@Injectable({
  providedIn: 'root'
})
export class RecommendationService {

  constructor(private socket: Socket) { }

  sendInit(query){
     // this.socket.emit("send_query", query);
   }

   deleteRecommendation(query){
     // this.socket.emit("send_query", query);
   }
}
