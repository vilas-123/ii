import { Component, OnInit } from '@angular/core';
import { TwitterService } from '../../services/twitter.service';
import { Subscription } from 'rxjs';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import * as moment from 'moment';
// import {MatChipInputEvent} from '@angular/material/chips';

// export interface Fruit {
//   name: string;
// }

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
  showResultDropdown = []; // show/hide classification dropdown values
  // recent_tweets_checkboxes = [];
  resultDropdownValues = {};
  selectedOption = {};
  filterList: any = [];
  fitersObj: any = {};
  selectedFilters: any = {};
  totalCount = 0;
  recordLimit = 10;
  offset= 1;
  showTableLoader = false;

  //chips for lob
  // visible = true;
  // selectable = true;
  // removable = true;
  // addOnBlur = true;
  // readonly separatorKeysCodes: number[] = [ENTER, COMMA];
  // fruits: Fruit[] = [
  //   {name: 'Lemon'},
  //   {name: 'Lime'},
  //   {name: 'Apple'},
  // ];

  ngOnInit() {
  }

  //on key up update autocomplete results
  showTwitterOptions(e){
    this.options = [];
    if(e.target.value.trim() && e.target.value.trim().length > 3){
      let data = {};
      data['section'] = "twitter";
      data['autocomplete_flag'] = true;
      data['screen_name'] = e.target.value.trim();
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
    this.resultDropdownValues = {};
    this.selectedFilters = {};
    let data = {};
    data['section'] = "twitter";
    data['screen_name'] = this.twitterHandler;
    data['start_date'] = moment(this.fromDate).format("DD/MM/YYYY");
    data['end_date'] = moment(this.toDate).format("DD/MM/YYYY");
    this.twitterService.sendOptionRequest(data);
    this.showTweets = true;
    this.showTweetsLoader = true;

    this.getTweets(false);
  }

  getTweets(flag){
    //get tweets
    if(this.getOptionsSubscription){
      this.getOptionsSubscription.unsubscribe();
    }

    this.getOptionsSubscription = this.twitterService.getOptions().subscribe(
      (msg: any)  => {
        // console.log("dddd", msg);
        this.showTweetsLoader = false;
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.recent_tweets)){
          if(!flag){
            this.showTableLoader = false;
            this.recent_tweets = msg.recent_tweets;
          } else {
            let tweets = msg.recent_tweets;
            if(!this.common.isEmpty(tweets)){
              tweets.forEach(element => {
                this.recent_tweets.push(element);
              })
            }
          }

          this.totalCount = msg.total_count;
        }

        if(!this.common.isEmpty(msg.classification_values)){
          this.resultDropdownValues = msg.classification_values;
          this.createFilters();
        }

        //create selected filters for all tweets
        this.createSelectedFilters();

        //show edit for all tweets
        for(let i=0; i< this.recent_tweets.length; i++){
          this.showResultDropdown[i] = false;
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

  showDropdownOptions(index){
    this.showResultDropdown[index] = true;
    console.log("gggg", this.showResultDropdown)
  }

  createFilters(){
    let filters = [];
    let cnt = 0;

    for(let subrow in this.resultDropdownValues) {
      if(subrow != "lob"){
        filters.push(subrow);
      }

    }



    this.filterList = Object.assign([], filters);

    // this.filterValueList = Object.assign([], filters);
    for(let key in this.resultDropdownValues){
      if(key != "lob"){
        this.fitersObj[key] = this.resultDropdownValues[key];
      }
    }

  }

  createSelectedFilters(){
    for(let i=0; i<this.recent_tweets.length; i++){
      let objKey = this.recent_tweets[i]['id_str'];
      let results = Object.assign({}, this.recent_tweets[i]['classification_results']);
      this.selectedFilters[objKey] = {};

      //create filters
      for(let key in this.resultDropdownValues){
        this.selectedFilters[objKey][key] = (results.hasOwnProperty(key)) ? results[key] : "";
      }

    }
  }

  submitFilters(id, index){
    this.showResultDropdown[index] = false;
    let data = {};
    data['section'] = "twitter";
    data['correction_data'] = {};
    data['correction_data']["id_str"] = id;
    data['correction_data']['results'] = Object.assign({}, this.selectedFilters[id]);
    this.twitterService.sendOptionRequest(data);

    //set filters to view
    for(let key in this.selectedFilters[id]){
      if(this.selectedFilters[id][key]){
        this.recent_tweets[index]['classification_results'][key] = this.selectedFilters[id][key]
      }
    }

  }

  //on scroll
  onScroll(event){
    event.preventDefault();
    if (event.target.offsetHeight + event.target.scrollTop >= event.target.scrollHeight) {
      if(((this.totalCount - (this.offset * this.recordLimit)) > 1) && this.recent_tweets.length < this.totalCount && !this.showTableLoader){
        this.showTableLoader = true;
        // this.marketingService.sendInit({"accounts_view": this.ratingArr, "offset": this.offset});

        let data = {};
        data['section'] = "twitter";
        data['screen_name'] = this.twitterHandler;
        data['start_date'] = moment(this.fromDate).format("DD/MM/YYYY");
        data['end_date'] = moment(this.toDate).format("DD/MM/YYYY");
        data['offset'] = this.offset;
        this.twitterService.sendOptionRequest(data);

        this.offset++;
      //
      } else {
        this.showTableLoader = false;
      }
      //
      this.getTweets(true);
      this.showTableLoader = false;
      // console.log("on end")

    } else {
      // console.log("not end");
    }
  }

  // add(event: MatChipInputEvent): void {
  //   const input = event.input;
  //   const value = event.value;
  //
  //   // Add our fruit
  //   if ((value || '').trim()) {
  //     this.fruits.push({name: value.trim()});
  //   }
  //
  //   // Reset the input value
  //   if (input) {
  //     input.value = '';
  //   }
  // }
  //
  // remove(fruit: Fruit): void {
  //   const index = this.fruits.indexOf(fruit);
  //
  //   if (index >= 0) {
  //     this.fruits.splice(index, 1);
  //   }
  // }

}
