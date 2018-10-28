import { Injectable } from '@angular/core';
import { Socket } from 'ngx-socket-io';

@Injectable({
  providedIn: 'root'
})
export class RecommendationService {

  constructor(private socket: Socket) { }

  sendInit(query){
     this.socket.emit("save_user_inputs", query);
   }

}
