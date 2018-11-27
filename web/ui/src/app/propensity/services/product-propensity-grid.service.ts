import { Injectable } from '@angular/core';
import { Observable, Observer, of } from 'rxjs';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';


@Injectable({
  providedIn: 'root'
})
export class ProductPropensityGridService {

  constructor(private socket: Socket) { }

  sendInit(query){
    console.log('query ===========>',query)
    this.socket.emit("send_query", query);
  }

  //get Propensity Data
  getPropensityData() {
    return this.socket
        .fromEvent("tata_overview_to_ui")
        .pipe(map( data => { return data; } ));
  }

}
 