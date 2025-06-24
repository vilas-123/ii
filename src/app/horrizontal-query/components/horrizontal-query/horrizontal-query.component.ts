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
        this.getHorrizontalQueryData(environment.horizontal_url+ '/sample_db/'+resp).subscribe((resp) => {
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
    })
  }

  getHorrizontalQueryData(url){
      
    return this.http.get(url);
  }

}
