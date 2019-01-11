import { Injectable } from '@angular/core';
import { Socket } from 'ngx-socket-io';
import { map } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})
export class RecommendationService {

  constructor(private socket: Socket) { }

  sendInit(query){
    
     this.socket.emit("save_user_inputs", query);
   }

   //get competitors data
   getCompetitors() {
        return this.socket
            .fromEvent("send_competitor_data_to_ui")
            .pipe(map( data => { return data; } ));
    }

}
