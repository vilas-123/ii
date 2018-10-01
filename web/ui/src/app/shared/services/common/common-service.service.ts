import { Injectable } from '@angular/core';

@Injectable({
  providedIn: 'root'
})
export class CommonServiceService {

  showloader: boolean = false;

  constructor() {
      this.showloader = false;
  }



  isEmpty(object) {
    // check empty variable
    if(!object)
    {
      return false;
    }
    // check empty array
    if(object instanceof Array){
      return object.length > 0 ? false : true;
    } else if(object instanceof Object){ //check empty object
      if(Object.keys(object).length){
        return false;
      } else {
        return true;
      }
    } else {
      return true;
    }
  }
}
