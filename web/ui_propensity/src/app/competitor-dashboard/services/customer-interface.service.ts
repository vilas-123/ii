import { Injectable } from '@angular/core';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})
export class CustomerInterfaceService {

  constructor(private socket: Socket) { }
  sendCustomerReferenceRequest(query){
    console.log("Query.....",query);
    this.socket.emit("get_cust_ref_dashboard_data", query);
  }

  getCustomerReferenceResponse(){
    return this.socket
        .fromEvent("cust_ref_dashboard_data_to_ui")
        .pipe(map( data => { return data; } ));
  }

  
}
