import { Injectable } from '@angular/core';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';
import { Subject } from 'rxjs';
import { HttpClient } from '@angular/common/http';

@Injectable({
  providedIn: 'root'
})
export class V3PropensityService {

  updateAccId = new Subject<string>();
  constructor(
    private socket: Socket,
    private http: HttpClient) { } 

  requestForCustomerIntent(query){
    return this.socket
        .emit("asmi_v3_from_ui_to_dev",query);
  }

  responseForCustomerIntent(){
    return this.socket
        .fromEvent("asmi_v3_from_dev_to_ui")
        .pipe(map( data => { return data; } ));
  }

  requestForAsmiv3FromUItoDev(query){
    return this.socket
        .emit("asmi_v3_from_ui_to_dev",query);
  }

  responseForAsmiv3FromDevtoUI(){
    return this.socket
        .fromEvent("asmi_v3_from_dev_to_ui")
        .pipe(map( data => { return data; } ));
  }
  opportunitiesAreasFeedBack(query){
    return this.http.post('https://tataresearchstag.lightinfosys.com/asmi/set_opp_areas_feedback',query);
  }
}
