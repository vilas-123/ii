import { Injectable } from '@angular/core';
import { Socket } from 'ngx-socket-io';
import { map } from 'rxjs/operators';
import { Observable ,BehaviorSubject, Subject} from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class WebsiteTrackerService {
  companyName: BehaviorSubject<any> = new BehaviorSubject<any>('');


  constructor(private socket: Socket) { }
  sendWebsiteTrackerData(query){
    this.socket.emit("website_ui_to_dev", query);
  }
  getWebsiteTrackerData(){
    return this.socket
        .fromEvent("website_dev_to_ui")
        .pipe(map( data => { return data; } ));
  }

}
