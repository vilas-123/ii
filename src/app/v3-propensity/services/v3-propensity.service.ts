import { Injectable } from '@angular/core';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';
import { Subject, Observable } from 'rxjs';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { environment } from 'src/environments/environment';

const AccountUrl = environment.api_url;

let headers = new HttpHeaders({  
  'Accept':'*/*'
});

let options = {
  headers: headers
}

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

  //added call for activity track 30-10-2020 Prerana
  requestForActivityTrack(query){
    return this.socket
        .emit("asmi_v3_tack_user_activity",query);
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
    return this.http.post(AccountUrl+'/asmi/set_opp_areas_feedback',query);
  }

  private v3subject = new Subject<any>(); 
  v3SendData(message: string) {
      this.v3subject.next(message);
  }

  v3ClearData() {
      this.v3subject.next();
  }

  v3GetData(): Observable<any> {
      return this.v3subject.asObservable();
  }
  getAllregion(){
    return this.http.get(AccountUrl + '/scratchpad/get_dropdowns?field=region');
  }
  getAlllob(){
    return this.http.get(AccountUrl + '/scratchpad/get_dropdowns?field=lob');
  }
  getAccountList(searchKeyword:string) {
    let search = searchKeyword;   
    return this.http.get(AccountUrl + '/api/get_company_names?query='+search);
  }
  //added call for send user activity Prerana 30-10-2020
  sendUserActivity(accountId, email, username, section= "", subSection= "", widget= "", filters = [], contact_id= "", onclick="", fid="", zone=""){
    //added call for activity track Prerana 30-10-2020
    let requestData = {
      "account_id": accountId,
      "section_name" : section,
      "sub_section_name" : subSection,
      "widget_name": widget,
      "filters" : filters,
      "email": email,
      "username": username,
      "contact_id": contact_id,
      "onclick": onclick,
      "fid": fid,
      "zone": zone  
    };
    this.requestForActivityTrack(requestData);
  }
  req_download_usage_report_ui_to_dev(query){
    this.socket.emit("download_report__update_asmi_data_from_ui", query);
  }
  res_download_usage_report_dev_to_ui(){
    return this.socket
        .fromEvent("download_report__update_asmi_data_to_ui")
        .pipe(map( data => { return data; } ));
  }
  send_upload_stream_file(ss, stream, query){
    ss(this.socket).emit("download_report__update_asmi_data_from_ui_stream_file", stream, query);
  } 
}
