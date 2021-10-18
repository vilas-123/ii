import { Injectable } from '@angular/core';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';
import { Subject, Observable } from 'rxjs';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { environment } from 'src/environments/environment';

const AccountUrl = environment.api_url;

let headers = new HttpHeaders({ 'Accept':'*/*' });

let options = {
  headers: headers
}

@Injectable({
  providedIn: 'root'
})
export class IndustryWallService {
  common_industry_wall_loader:boolean = false;
  iw_top_filter:any = [];
  iw_top_selected_filter:any = [];
  constructor(
    private socket: Socket,
    private http: HttpClient) { } 

  requestForAsmiIndustryWallFromUItoDev(query){
    return this.socket
        .emit("asmi_industry_wall_from_ui_to_dev",query);
  }

  responseForAsmiIndustryWallFromDevtoUI(){
    return this.socket
        .fromEvent("asmi_industry_wall_from_dev_to_ui")
        .pipe(map( data => { return data; } ));
  }
  setUserTracking(track_req?:any){
    // User+ Widget + SubWidget + Filters + ReadMore + SourceLink+ Expand/Collapse + Documnent View / Downloads 
    // ReadMore + SourceLink+ Expand/Collapse + Documnent View / Downloads + case_link    
    // ReadMore >> Text, sheet_name >>Priority/Challenges/ Recommandation    
    // SourceLink >> source_link, sheet_name >>Priority/Challenges/ Recommandation    
    // Expand/Collapse, sheet_name >>Priority/Challenges/ Recommandation
    // Documnent View / Downloads >> PDF_name, LOB, Region
    // case_link >> source_link, document_title, LOB, Region

    var datatosend:any = {
      'user': '',
      'job_type':'tracking',
      'widget_name':(track_req.widget_name) ? track_req.widget_name : '',
      'sub_widget_name':(track_req.sub_widget_name) ? track_req.sub_widget_name : '',
      'filters':(track_req.filters) ? track_req.filters : '',
      'click_type': (track_req.click_type)? track_req.click_type : '',
      'tracking_data': (track_req.tracking_data) ? track_req.tracking_data : ''
    };
    //To send Request
    this.requestForAsmiIndustryWallFromUItoDev(datatosend);
  }
}
