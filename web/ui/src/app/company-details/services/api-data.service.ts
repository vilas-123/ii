import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { pipe, Observable } from 'rxjs';
import { map} from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})
export class ApiDataService {

  constructor(private http: HttpClient) {
    console.log('serviceCall');
  }

  public getoverviewdata() {
    return this.http.get('/assets/api/overview.json')
                .pipe(map( (res) => res));
  }

  public getRecentDevelopmentData() {
    return this.http.get('/assets/api/recent_development.json')
                    .pipe(map((res) => res));
  }

  public getIctData() {
    return this.http.get('/assets/api/ict_oracle.json')
                    .pipe(map((res) => res));
  }

  public getTotalRevenue() {
    return this.http.get('/assets/api/financial_overview_new.json')
                    .pipe(map((res) => res));
  }

  public dailyForecast() {
    return this.http.get('./assets/api/dommy.json')
      .pipe(map(result => result));
  }

}
