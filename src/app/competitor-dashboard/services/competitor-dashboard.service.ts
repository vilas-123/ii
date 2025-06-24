import { Injectable } from '@angular/core';
import { Socket } from 'ngx-socket-io';
import { map, take } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})
export class CompetitorDashboardService {

  constructor(private socket: Socket) { }
  // sendWebTrackRequest(query){
  //   // console.log("query............. ",query);
  //   this.socket.emit("new_data", query);
  // }
  sendWebTrackRequest(query){
    this.socket.emit("website_ui_to_dev", query);
  }
  getWebsiteTrackerData(){
    return this.socket
        .fromEvent("website_dev_to_ui")
        .pipe(map( data => { return data; } ));
  }

  sendRatingRequest(query){
    // console.log("query............. ",query);
    this.socket.emit("cmp_rating_ui_dev", query);
  }
  getRatingData(){ 
    return this.socket
        .fromEvent("cmp_rating_dev_ui")
        .pipe(map( data => { return data; } ));
  }
  sendNewsRequest(query){
    // console.log("query............. ",query);
    this.socket.emit("cmp_news", query);
  }
  getNewsData(){
    return this.socket
        .fromEvent("cmp_news_return_ui")
        .pipe(map( data => { return data; } ));
  }
  sendRequest(query){
    // console.log("query............. ",query);
    this.socket.emit("get_competition_view_dashboard_data", query);
  }

  sendRequestg50(query){
    // console.log("query............. ",query);
    this.socket.emit("get_competition_view_dashboard_data_g50", query);
  }

  sendTwitterRequest(query){
    // console.log("Query.....",query);
    this.socket.emit("get_twitter_view_dashboard_data", query);
  }

  sendTwitterRequestg50(query){
    // console.log("Query.....",query);
    this.socket.emit("get_twitter_view_dashboard_data_g50", query);
  }

  getTwitterData(){
    return this.socket
        .fromEvent("competition_view_dashboard_tweets_data_to_ui")
        .pipe(map( data => { return data; } ));
  }

  getTwitterDatag50(){
    return this.socket
        .fromEvent("competition_view_dashboard_tweets_data_to_ui_g50")
        .pipe(map( data => { return data; } ));
  }

  getBlogsData(){
    return this.socket
        .fromEvent("competition_view_dashboard_blogs_data_to_ui")
        .pipe(map( data => { return data; } ));
  }

  getBlogsDatag50(){
    return this.socket
        .fromEvent("competition_view_dashboard_blogs_data_to_ui_g50")
        .pipe(map( data => { return data; } ));
  }
  

  getDashboardData(){
    return this.socket
        .fromEvent("competition_view_dashboard_data_to_ui")
        .pipe(map( data => { return data; } ));
  }

  getDashboardDatag50(){
    return this.socket
        .fromEvent("competition_view_dashboard_data_to_ui_g50")
        .pipe(map( data => { return data; } ));
  }

  getThemesData(){
    return this.socket
        .fromEvent("competition_view_dashboard_themes_data_to_ui")
        .pipe(map( data => { return data; } ));
  }

  getThemesDatag50(){
    return this.socket
        .fromEvent("competition_view_dashboard_themes_data_to_ui_g50")
        .pipe(map( data => { return data; } ));
  }
  
  getTwitterAnalysisData(){
    return this.socket
        .fromEvent("competition_view_dashboard_twitter_analysis_data_to_ui")
        .pipe(map( data => { return data; } ));
  }

  getTwitterAnalysisDatag50(){
    return this.socket
        .fromEvent("competition_view_dashboard_twitter_analysis_data_to_ui_g50")
        .pipe(map( data => { return data; } ));
  }
  sendJobAnalyticsData(query){
    this.socket.emit("job_analytics", query);
  }
  getJobAnalyticsData(){
    return this.socket
        .fromEvent("job_analytics_return_ui")
        .pipe(map( data => { return data; } ));
  }
}