import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { environment } from 'src/environments/environment';
import { Observable } from 'rxjs';

const AccountUrl = environment.cmp_url;
@Injectable({
  providedIn: 'root',
})

export class CompetitorNameService {

  constructor(private http:HttpClient) { }

  postcompitatorName(name: string):Observable<any>{
    let payload = {
      "parameter": [
        {
          "key": "Competitor Name",
          "value": name,
          "operator": "equal_to"
        }
      ],
      "sheet_name": "Master Sheet",
      "api_id":19,
      "bid": 2,
      "account_id": 1
    }
   
     return this.http.post<any>(AccountUrl +'/api/excel-data?token=8PiDP9jCup5By_oGfFEPF-w0ECntZnmaTtTMuH9ZcsAQ01QIChEbyBOb3QgVG91Y2gpLTE5LWV4Y2VsdXJs&bid=2', payload)
  
  }
}
