import { Injectable } from '@angular/core';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';
import { Subject, Observable } from 'rxjs';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { environment } from 'src/environments/environment';
import { Workbook } from 'exceljs';
import * as FileSaver from 'file-saver';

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
    //debugger;
    return this.socket
        .emit("asmi_v3_contacts_data_ui_to_dev",query);
  }

  responseForDownloadContactExcelDevtoUI(){
    //debugger;
    return this.socket
        .fromEvent("asmi_v3_contacts_excel_return_to_ui")
        .pipe(map( data => { return data; } ));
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
  // getg50details(query){
  //   return this.http.post(cmpurl + '/api/excel-data?token=xaMLmh1SMY3oCCXkq9kz-3bY5t9MJVd30gqXvVG9p-4Q01QIChEbyBOb3QgVG91Y2gpLTE0Mi1leGNlbHVybA&bid=2',query);
  // }

  getg50details(){
    let payload = {
      "parameter": [
      ],
      "sheet_name": "Sheet1",
      "api_id": 142,
      "bid": 2,
      "account_id": 1
    }
    return  this.http.post<any>(environment.cmp_url +'/api/excel-data?token=xaMLmh1SMY3oCCXkq9kz-3bY5t9MJVd30gqXvVG9p-4Q01QIChEbyBOb3QgVG91Y2gpLTE0Mi1leGNlbHVybA&bid=2', payload)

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

  sendCMPUserActivity(accountId, email, username, section= "", subSection= "", widget= "", filters = [], contact_id= "", onclick="", fid="", zone=""){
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
    this.requestForCMPActivityTrack(requestData);
  }

  sendSocialUserActivity(accountId, email, username, section= "", subSection= "", widget= "", filters = [], contact_id= "", onclick="", fid="", zone=""){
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
    this.requestForSocialActivityTrack(requestData);
  }
  // send user activity woth account name
  sendUserActivityName(accountId,accountName, email, username, section= "", subSection= "", widget= "", filters = [], contact_id= "", onclick="", fid="", zone=""){
    //console.log('sendUserActivityName ==');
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

  // Send Social Listening Tool Activity
  sendSocialListeningToolActivity(accountName, email, username, section= "", subSection= "", widget= "", filters = [], contact_id= "", onclick="", fid="", zone=""){
    //console.log('sendUserActivityName ==');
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
    //console.log('sendUserActivityName ==');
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

  //Company details inner page tracking
  sendCompanyDetailsInnerPageActivity(accountId,accountName, email, username, section= "", subSection= "", widget= "", filters = [], contact_id= "", onclick="", fid="", zone=""){
    //console.log('sendUserActivityName ==');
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
  send_upload_stream_file(ss, stream, query){
    ss(this.socket).emit("download_report__update_asmi_data_from_ui_stream_file", stream, query);
  } 

  exportAsExcelFile(json: any[], excelFileName: string, headersArray: any[]): void {
    //Excel Title, Header, Data
    const header = headersArray;
    const data = json;
    //Create workbook and worksheet
    let workbook = new Workbook();
    let worksheet = workbook.addWorksheet(excelFileName);
    //Add Header Row
    let headerRow = worksheet.addRow(header);
    // Cell Style : Fill and Border
    headerRow.eachCell((cell, number) => {
      // cell.fill = {
      //   type: 'pattern',
      //   pattern: 'solid',
      //   fgColor: { argb: 'FFFFFF00' }
      //   // bgColor: { argb: 'FF0000FF' }
      // }
      cell.font = {size: 12,bold: true}
      cell.border = { top: { style: 'thin' }, left: { style: 'thin' }, bottom: { style: 'thin' }, right: { style: 'thin' } }
    })
    // Add Data and Conditional Formatting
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
    // worksheet.getCell('b1').value = { hyperlink: ""}
    worksheet.getColumn(1).width = 45;
    worksheet.getColumn(2).width = 50;
    worksheet.getColumn(3).width = 20;
    worksheet.getColumn(4).width = 30;
    worksheet.getColumn(5).width = 100;
    worksheet.getColumn(1).alignment = { wrapText: true };
    worksheet.addRow([]);
    // worksheet.getCell('B2').value = { hyperlink: "vjvjv"}
    //Alignment of cells
     worksheet.getCell('A1','B1').alignment = {vertical: 'top', horizontal: 'left'}
    //Generate Excel File with given name
    workbook.xlsx.writeBuffer().then((data) => {
      let blob = new Blob([data], { type: EXCEL_TYPE });
      FileSaver.saveAs(blob, excelFileName + EXCEL_EXTENSION);
    })
    
  }
}
