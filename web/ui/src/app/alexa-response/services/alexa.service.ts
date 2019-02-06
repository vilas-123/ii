import { Injectable } from '@angular/core';
import { Observable, Observer, of } from 'rxjs';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})

export class AlexaService {

  constructor(private socket: Socket) { }

   //get company overview
    getAlexaRes() {
      return this.socket
        .fromEvent("alexa_results")
        .pipe(map( data => { 
          return data;
        }
      ));
    }

    //get company overview
    getAlexaLoader() {
      return this.socket
        .fromEvent("alexa_loader")
        .pipe(map( data => { 
          return data;
        }
      ));
    }

}
 