import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Component, OnInit } from '@angular/core';
import { from, Observable, throwError } from 'rxjs';
import { catchError, tap, timeout } from 'rxjs/operators';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { environment } from 'src/environments/environment';

@Component({
  selector: 'app-horrizontal-query',
  templateUrl: './horrizontal-query.component.html',
  styleUrls: ['./horrizontal-query.component.css']
})
export class HorrizontalQueryComponent implements OnInit {

  constructor(public common: CommonServiceService, private http: HttpClient) { }

  
  horrizontalQueries = [];
  showError = false;

  ngOnInit() {
    // this.getData();
    // console.log("ddddddddddddddddddd", this.common.horrizontalQueries)

    


    this.common.showHorrizontalQuery.subscribe((resp)=>{
      this.common.horrizontalQueriesLoading = true;
      this.horrizontalQueries = [];

      const headers = new HttpHeaders()
      .append('Content-Type', 'application/json')
      .append('Access-Control-Allow-Headers', 'Content-Type')
      .append('Access-Control-Allow-Methods', 'GET')
      .append('Access-Control-Allow-Origin', '*');

      // this.http.get(environment.horizontal_url+ '/sample_db/'+resp, {headers}, {mode: 'no-cors'})
      //   .pipe(
      //     timeout(60000),
      //     catchError(err => {
      //       return throwError(err);
      //     })
      //   ).
        this.getHorrizontalQueryData(resp).subscribe((resp) => {
          
            this.common.horrizontalQueriesLoading = false;
            if(!this.common.isEmpty(resp) && !this.common.isEmpty(resp[0]['execution_results'])){
              this.horrizontalQueries = resp[0]['execution_results'];
              this.showError = false;
            } else {
              this.showError = true;
            }
        },(error)=>{
          this.common.horrizontalQueriesLoading = false;
          this.showError = true;
          this.horrizontalQueries = [];
        });

      // this.getHorrizontalQueryData('/ask/sample_db/'+resp).subscribe((resp)=>{
      //   this.companieDataLoading = false;
      //   if(!this.common.isEmpty(resp) && !this.common.isEmpty(resp[0]['execution_results'])){
      //     this.horrizontalQueries = resp[0]['execution_results'];
      //     console.log("ooooooooooooooooo",this.horrizontalQueries)
      //   }
      // });
    })
  }

  getHorrizontalQueryData(url): Observable<any> {
      return from(
        fetch(
          environment.horizontal_url+ '/sample_db/'+url, // the url you are trying to access
          {
            headers: {
              'Content-Type': 'application/json',
              'Access-Control-Allow-Origin': '*'
            },
            method: 'GET', // GET, POST, PUT, DELETE
            mode: 'no-cors' // the most important option
          }
        ));
    
  }

}
