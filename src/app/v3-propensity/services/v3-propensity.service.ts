import { Injectable } from '@angular/core';
import { Socket } from 'ngx-socket-io';
import { map } from 'rxjs/operators'; // Only need 'map' now, 'take' is not used directly here
import { Subject, Observable } from 'rxjs';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { environment } from 'src/environments/environment';
import { Workbook } from 'exceljs';
import * as FileSaver from 'file-saver';
// REMOVED: import * as ss from 'socket.io-stream'; // This line is now removed

const AccountUrl = environment.api_url;
const cmpurl = environment.cmp_url;
const EXCEL_TYPE = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;charset=UTF-8';
const EXCEL_EXTENSION = '.xlsx';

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

  requestForCMPActivityTrack(query){
    return this.socket
        .emit("asmi_cmp_user_activity_track",query);
  }

  requestForActivityTracCMPkName(query){
    return this.socket
        .emit("asmi_cmp_user_activity_track",query);
  }
  //Company details inner page tracking
  requestForCompanyDetailsInnerPageActivityTrack(query){
    return this.socket
        .emit("asmi_cmp_user_activity_track",query);
  }
  //added call for activity track 30-10-2020 Prerana
  requestForActivityTrack(query){
    return this.socket
        .emit("asmi_v3_tack_user_activity",query);
  }

  requestForSocialActivityTrack(query){
    return this.socket
        .emit("asmi_g50_user_activity_track",query);
  }

  requestForActivityTrackName(query){
    return this.socket
        .emit("asmi_g50_user_activity_track",query);
  }

  requestForSocialListeningToolActivityTrack(query){
    return this.socket
        .emit("social_listening_tool_user_activity_track",query);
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

  requestForDownloadContactExcel(query){
    return this.socket
        .emit("asmi_v3_contacts_data_ui_to_dev",query);
  }

  responseForDownloadContactExcelDevtoUI(){
    return this.socket
        .fromEvent("asmi_v3_contacts_excel_return_to_ui")
        .pipe(map( data => { return data; } ));
  }

  responseForAsmiv3FromDevtoUI(){
    return this.socket
        .fromEvent("asmi_v3_from_dev_to_ui")
        .pipe(map( data => { return data; } ));
  }

 // Socket event for submitting new database request (without file)
  sendNewDatabaseRequest(requestData: any) {
    console.log('Emitting "new_database_request_ui_to_dev" with:', requestData);
    this.socket.emit("new_database_request_ui_to_dev", requestData);
  } 

  // Socket response for new database request
  responseForNewDatabaseRequestDevToUI() {
    return this.socket
      .fromEvent("new_database_request_dev_to_ui")
      .pipe(map(data => { return data; }));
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

  getg50details(){
    let payload = {
      "parameter": [
      ],
      "sheet_name": "Sheet1",
      "api_id": 142,
      "bid": 2,
      "account_id": 1
    }
    return this.http.post<any>(environment.cmp_url +'/api/excel-data?token=xaMLmh1SMY3oCCXkq9kz-3bY5t9MJVd30gqXvVG9p-4Q01QIChEbyBOb3QgVG12cHIjU01YOTNPY0NYa3E5azMtM2JZNXQ5TUpWZDmwSjkxJUMxQIChEbyBOb3QgVG91Y2gpLTE0Mi1leGNlbHVybA&bid=2', payload)

  }

  getgUsers(){
    let payload = {
      "parameter": [
      ],
      "sheet_name": "Sheet1",
      "api_id": 143,
      "bid": 2,
      "account_id": 1
    }
    return this.http.post<any>(environment.cmp_url +'/api/excel-data?token=Lz4K9J0eolL_sWmqVJXafXdDoBR5gowghRUQMSeiCzkQ01QIChEbyBOb3QgVG91Y2gpLTE0My1leGNlbHVybA&bid=2', payload)

  }
  sendUserActivity(accountId, email, username, section= "", subSection= "", widget= "", filters = [], contact_id= "", onclick="", fid="", zone=""){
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

  sendCMPUserActivity(accountId, email, username, section= "", subSection= "", widget= "", filters = [], contact_id= "", onclick="", fid="", zone=""){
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
    this.requestForCMPActivityTrack(requestData);
  }

  send_upload_stream_file(ss, stream, query){
    ss(this.socket).emit("download_report__update_asmi_data_from_ui_stream_file", stream, query);
  } 

  sendNewDatabaseRequestStream(ss, stream, data) {
  // const socket = this.getSocketConnection(); // get your socket connection (implement accordingly)
  ss(this.socket).emit('client-new-database-request-stream', stream, data);
}

  sendSocialUserActivity(accountId, email, username, section= "", subSection= "", widget= "", filters = [], contact_id= "", onclick="", fid="", zone=""){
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
    this.requestForSocialActivityTrack(requestData);
  }
  sendUserActivityName(accountId,accountName, email, username, section= "", subSection= "", widget= "", filters = [], contact_id= "", onclick="", fid="", zone=""){
    let requestData = {
      "account_id": accountId,
      "account_name" :accountName,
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
    this.requestForActivityTrackName(requestData);
  }

  sendSocialListeningToolActivity(accountName, email, username, section= "", subSection= "", widget= "", filters = [], contact_id= "", onclick="", fid="", zone=""){
    let requestData = {

      "account_name" :accountName,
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
    this.requestForSocialListeningToolActivityTrack(requestData);
  }
  sendUserActivityCMPName(accountId,accountName, email, username, section= "", subSection= "", widget= "", filters = [], contact_id= "", onclick="", fid="", zone=""){
    let requestData = {
      "account_id": accountId,
      "account_name" :accountName,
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
    this.requestForActivityTracCMPkName(requestData);
  }

  sendCompanyDetailsInnerPageActivity(accountId,accountName, email, username, section= "", subSection= "", widget= "", filters = [], contact_id= "", onclick="", fid="", zone=""){
    let requestData = {
      "account_id": accountId,
      "account_name" :accountName,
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
    this.requestForCompanyDetailsInnerPageActivityTrack(requestData);
  }

  req_download_usage_report_ui_to_dev(query){
    this.socket.emit("download_report__update_asmi_data_from_ui", query);
  }
  res_download_usage_report_dev_to_ui(){
    return this.socket
        .fromEvent("download_report__update_asmi_data_to_ui")
        .pipe(map( data => { return data; } ));
  }
  // This method for send_upload_stream_file is removed as it relied on socket.io-stream
  /*
  send_upload_stream_file(ss, stream, query){
    ss(this.socket).emit("download_report__update_asmi_data_from_ui_stream_file", stream, query);
  }
  */

  exportAsExcelFile(json: any[], excelFileName: string, headersArray: any[]): void {
    const header = headersArray;
    const data = json;
    let workbook = new Workbook();
    let worksheet = workbook.addWorksheet(excelFileName);
    let headerRow = worksheet.addRow(header);
    headerRow.eachCell((cell, number) => {
      cell.font = {size: 12,bold: true}
      cell.border = { top: { style: 'thin' }, left: { style: 'thin' }, bottom: { style: 'thin' }, right: { style: 'thin' } }
    })
    data.forEach((element) => {
      let eachRow = [];
      headersArray.forEach((headers) => {
        eachRow.push(element[headers])
      })
      if (element.isDeleted === "Y") {
        let deletedRow = worksheet.addRow(eachRow);
        deletedRow.eachCell((cell, number) => {
          cell.font = { name: 'Calibri', family: 4, size: 11, bold: false, strike: true };
        })
      } else {
        worksheet.addRow(eachRow);
      }
    })
    worksheet.getColumn(1).width = 45;
    worksheet.getColumn(2).width = 50;
    worksheet.getColumn(3).width = 20;
    worksheet.getColumn(4).width = 30;
    worksheet.getColumn(5).width = 100;
    worksheet.getColumn(1).alignment = { wrapText: true };
    worksheet.addRow([]);
      worksheet.getCell('A1','B1').alignment = {vertical: 'top', horizontal: 'left'}
    workbook.xlsx.writeBuffer().then((data) => {
      let blob = new Blob([data], { type: EXCEL_TYPE });
      FileSaver.saveAs(blob, excelFileName + EXCEL_EXTENSION);
    })

  }
}