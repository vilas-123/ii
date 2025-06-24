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
      "api_id": 19,
      "bid": 2,
      "account_id": 1
    }
    return       this.http.post<any>(environment.cmp_url +'/api/excel-data?token=8PiDP9jCup5By_oGfFEPF-w0ECntZnmaTtTMuH9ZcsAQ01QIChEbyBOb3QgVG91Y2gpLTE5LWV4Y2VsdXJs&bid=2', payload)

  }
}
