import { Injectable } from '@angular/core';
import { Observable, Observer, of } from 'rxjs';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';


@Injectable({
  providedIn: 'root'
})
export class ProductPropensityGridService {

  constructor(private socket: Socket) { }
  AddountData:any= {}
  sendInit(query){
    this.socket.emit("send_query", query);

    console.log('callllllllllllllllll',query);
    this.AddountData  = query
  }

  getAccountData(){
    return this.AddountData;
  }

  //get Propensity Data
  getPropensityData() {
    return this.socket
        .fromEvent("propensity_page_data_to_ui")
        .pipe(map( data => { return data; } ));
  }

  //get Propensity Data
  getIctData() {
    return this.socket
        .fromEvent("tata_ict_to_ui")
        .pipe(map( data => { return data; } ));
  }

  //get chart Data
  getChartData() {    
    return this.socket
        .fromEvent("propensity_grid_data_to_ui")
        .pipe(map( data => { 
          return data; 
        } ));
  }

  debugger;
   //get FilterData Data
  propensityRelationshipFilterData(data) {
    this.socket.emit("get_propensity_filter_data", data);
    console.log('==============>req,',data) 
  }

  //get FilterData Data
  getpropensityFilterData() {
    return this.socket
    .fromEvent("propensity_filters_data_to_ui")
      .pipe(map( data => {
        console.log('==============>res,',data)          
          return data; 
      } ));
  }
}
 