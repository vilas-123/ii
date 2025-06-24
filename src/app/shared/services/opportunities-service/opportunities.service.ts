import { Injectable } from '@angular/core';
import { Observable, Observer, of } from 'rxjs';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';


@Injectable({
  providedIn: 'root'
})
export class OpportunitiesService {
  
  constructor(private socket: Socket) { }

  getInit() {
    console.log('as');
       return this.socket
           .fromEvent("initial_data")
           .pipe(map( data => { return data; } ));
   }

   sendInit(query){
     this.socket.emit("initial_call", query);
   }

   checkLoginAndUser(){
     this.socket.emit("check_login", {});
   }

   getLoginAndUser(){
     return this.socket
         .fromEvent("get_login")
         .pipe(map( data => { return data; } ));
   }
   getAnalystData() {
        return this.socket
            .fromEvent("analyst_page_data")
            .pipe(map( data => { return data; } ));
    }

    getEmailerData() {
         return this.socket
             .fromEvent("emailer_data")
             .pipe(map( data => { return data; } ));
     }

     setEmailerData(data) {
            console.log('setEmailerData data======',data);
           this.socket.emit("save_emailer", data);
     }

     sendEmailer(data) {
      console.log('sendEmailer data======',data);
        this.socket.emit("send_emailer", data);
     }

     requestEmailerData(id) {
           this.socket.emit("get_emailer_data", {"opportunityId" : id});
     }

     requestEmailerList(id) {
           this.socket.emit("get_emailer_list", {"opportunityId" : id});
     }

     requestEmailerPreview(eid, id) {
           this.socket.emit("get_emailer_preview", {"emailer_id" : eid, "opportunityId" : id});
     }
     getEmailerPreview() {
          return this.socket
              .fromEvent("send_emailer_preview_ui")
              .pipe(map( data => { return data; } ));
     }

     getEmailerList() {
          return this.socket
              .fromEvent("send_emailer_list_ui")
              .pipe(map( data => { return data; } ));
     }

     requestFilterList(query, type, data) {
           this.socket.emit("analyst_page_filters", {"query" : query, type: type, data: data});
     }

     getFilterList() {
          return this.socket
              .fromEvent("analyst_page_filters_to_ui");
      }

      requestRelationshipFilterData(data) {
            this.socket.emit("get_relationship_filter_data", data);
      }

      getRelationshipFilterData() {
           return this.socket
               .fromEvent("relationship_data_to_ui")
                 .pipe(map( data => { return data; } ));
       }

       saveTrcking(data) {
             this.socket.emit("save_tracking_info", data);
       }

       sendFollowRequest(query){
         this.socket.emit("save_user_inputs", query);
       }
       uploadExcel(query){
         this.socket.emit("asmi_data_request", query);
       }

       getUploadedExcelData(){
         return this.socket
             .fromEvent("asmi_data_request_to_ui")
               .pipe(map( data => { return data; } ));
       }

       generateReport(query){
         this.socket.emit("set_recipient_and_generate_report", query);
       }

       requestForCampaignMenu(query){
         this.socket.emit("get_marketing_view_data", query);
       }

       getCampaignMenuList() {
            return this.socket
                .fromEvent("campaign_flow_questions_to_ui")
                .pipe(map( data => { return data; } ));
       }

       downloadExcelCall(){
         return this.socket
             .fromEvent("campaign_history_data_to_ui")
             .pipe(map( data => { return data; } ));
       }

       getCampaignHistory(){
         return this.socket
             .fromEvent("campaign_history_data_to_ui")
             .pipe(map( data => { return data; } ));
       }

      sendData(data: any){
        this.socket.emit("asmi_intro_data", data);
      }

      getAsmiIntroData(){
        return this.socket.fromEvent("asmi_intro_user_form").pipe(map( data => { return data; } ));

      }
      getOldAsmiIntroData(){
        var data:any = {};
        data.update_intro_data_flag = true;
        this.socket.emit("update_asmi_intro_data",  data );
      }
      sendGneratedPdfData(data:any){
        this.socket.emit("asmi_generated_report_data", data);
      }

      //get propensity_graph_data_to_ui data
      getPropensityGraphData(){
        return this.socket
            .fromEvent("propensity_graph_data_to_ui")
            .pipe(map( data => { return data; } ));
      }
}
