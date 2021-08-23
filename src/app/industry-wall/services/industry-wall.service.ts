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
}
