import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { environment } from 'src/environments/environment';

const AccountUrl = environment.cmp_url;

let headers = new HttpHeaders({ 'Accept':'*/*' });

let options = {
  headers: headers
}

@Injectable({
  providedIn: 'root'
})
export class CompanyDetailsService {
  constructor(private http: HttpClient) { } 

  getTabDetails(sheet_name: string, competitor_name){
    let payload = {
      "parameter": [
          {
              "key": "Competitor Name",
              "value": competitor_name,
              "operator": "equal_to"
          }
      ],
      "sheet_name": sheet_name,
      "api_id": 81,
      "bid": 4,
      "account_id": 3
    }
    return this.http.post<any>(environment.cmp_url +'/api/excel-data?token=ptCwQ-8tVlvNVSdoF7QTJuGn_JFI7eFcj5V2tODjLDkQVNNSS04MS1leGNlbHVybA&bid=4', payload);
  }
}
