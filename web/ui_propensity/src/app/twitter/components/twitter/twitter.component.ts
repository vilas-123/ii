import { Component, OnInit } from '@angular/core';
import { TwitterService } from '../../services/twitter.service';
import { Subscription } from 'rxjs';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import * as moment from 'moment';

@Component({
  selector: 'app-twitter',
  templateUrl: './twitter.component.html',
  styleUrls: ['./twitter.component.css']
})
export class TwitterComponent implements OnInit {

  constructor(private twitterService: TwitterService, public common : CommonServiceService) { }

  fromDate = "";
  options = [];
  getOptionsSubscription : Subscription;
  twitterHandler = "";
  showTweets = false;
  showTweetsLoader = false;
  toDate="";
  toDateMax = new Date();
  fromDateMax= new Date(this.toDateMax.getMonth()-1);//set 1 month previous date
  recent_tweets = [];
  // recent_tweets_checkboxes = [];

  ngOnInit() {
  }

  //on key up update autocomplete results
  showTwitterOptions(e){
    this.options = [];
    if(e.target.value.trim() && e.target.value.trim().length > 3){
      let data = {};
      data['twitter_section'] = true;
      data['autocomplete_flag'] = true;
      data['screen_name'] = "QUERY";
      this.twitterService.sendOptionRequest(data);

      if(this.getOptionsSubscription){
        this.getOptionsSubscription.unsubscribe();
      }

      this.getOptionsSubscription = this.twitterService.getOptions().subscribe(
        (msg: any)  => {
          // console.log("dddd", msg);
          if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.autocomplete_results)){
            this.options = msg.autocomplete_results;
          }
        });
    }
  }

  //show extracted result
  extractResult(){
    this.recent_tweets = [];
    let data = {};
    data['twitter_section'] = true;
    data['screen_name'] = this.twitterHandler;
    data['start_date'] = moment(this.fromDate).format("DD/MM/YYYY");
    data['end_date'] = moment(this.toDate).format("DD/MM/YYYY");
    this.twitterService.sendOptionRequest(data);
    this.showTweets = true;
    this.showTweetsLoader = true;

    //get tweets
    if(this.getOptionsSubscription){
      this.getOptionsSubscription.unsubscribe();
    }

    this.getOptionsSubscription = this.twitterService.getOptions().subscribe(
      (msg: any)  => {
        // console.log("dddd", msg);
        this.showTweetsLoader = false;
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.recent_tweets)){
          this.recent_tweets = msg.recent_tweets;
        }
      });
  }

  //close tweets popup
  hidePopup(){
    this.showTweets = false;
  }

  checkStatus(e){
    console.log("status", e)
  }

}
