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
      "api_id":81,
      "bid": 4,
      "account_id": 3
    }
   
     return this.http.post<any>(AccountUrl +'/api/excel-data?token=ptCwQ-8tVlvNVSdoF7QTJuGn_JFI7eFcj5V2tODjLDkQVNNSS04MS1leGNlbHVybA&bid=4', payload)
  
  }
}
