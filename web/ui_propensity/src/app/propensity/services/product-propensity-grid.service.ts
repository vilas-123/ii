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

  //check valid company id or not
  checkPage() {
    return this.socket
        .fromEvent("page_not_found")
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

   //get FilterData Data
  propensityRelationshipFilterData(data) {
    this.socket.emit("get_propensity_filter_data", data);
  }

  //send request get product content filter data
  productContentFilterData(data){
    this.socket.emit("icp_product_content_from_ui", data);
  }

  //get FilterData Data
  getProductContentFilterData() {
    return this.socket
    .fromEvent("icp_product_content_data_to_ui")
      .pipe(map( data => {
          return data;
      } ));
  }

  //get FilterData Data
  getpropensityFilterData() {
    return this.socket
    .fromEvent("propensity_filters_data_to_ui")
      .pipe(map( data => {
          return data;
      } ));
  }
  sentProductFeedBack(data){
    console.log("--->", data);

    this.socket.emit("save_user_inputs", data);
  }

  //get company recent development data
  getRecentDevelopmentData(){
   return this.socket
       .fromEvent("tata_recent_development_data_to_ui")
       .pipe(map( data => { return data; } ));
 }
}
