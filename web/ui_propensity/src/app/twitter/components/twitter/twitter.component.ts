import { Component, OnInit, ViewChild } from '@angular/core';
import { TwitterService } from '../../services/twitter.service';
import { Subscription } from 'rxjs';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import * as moment from 'moment';
import {MatChipInputEvent} from '@angular/material/chips';
import {COMMA, ENTER} from '@angular/cdk/keycodes';
import {MatAutocompleteSelectedEvent, MatAutocomplete} from '@angular/material/autocomplete';
import { OpportunitiesService } from '../../../shared/services/opportunities-service/opportunities.service';

@Component({
  selector: 'app-twitter',
  templateUrl: './twitter.component.html',
  styleUrls: ['./twitter.component.css']
})
export class TwitterComponent implements OnInit {

  constructor(private twitterService: TwitterService, public common : CommonServiceService, private opService: OpportunitiesService) { }

  toDate=new Date();
  fromDate = new Date(new Date().setMonth(new Date().getMonth() - 1));
  options = [];
  getOptionsSubscription : Subscription;
  twitterHandler = "";
  blogUrl = "";
  showTweets = false;
  showTweetsLoader = false;
  toDateMax = new Date();
  fromDateMax= new Date(this.toDateMax.getMonth()-1);//set 1 month previous date
  recent_tweets = [];
  showResultDropdown = []; // show/hide classification dropdown values
  recent_tweets_checkboxes = {};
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
  visible = true;
  selectable = true;
  removable = true;
  addOnBlur = true;
  readonly separatorKeysCodes: number[] = [ENTER, COMMA];

  //show delete tweet popup
  deleteTweetPopup = false;
  @ViewChild('auto') matAutocomplete: MatAutocomplete;
  searchText = "";
  editChip = {};
  editLobChip = {};
  enableSubmit = [];


  ngOnInit() {
    this.editChip['primary_theme'] = [];
    this.editChip['secondary_theme'] = [];
    this.editChip['objective'] = [];
    this.editLobChip['lob'] = {};
    this.sendTrackStatus();
  }

  //send track status
  sendTrackStatus() {
    let data = {};
    data['tabname'] = 'learning_dashboard';
    data['page'] = 'propensity_page';
    data['opportunityId'] = "";
    data['accountId'] = "";
    data['source'] = "web";
    data['emailerId'] = "";
    this.opService.saveTrcking(data);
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

  //show extracted result for twitter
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

  //show extracted result for blog
  extractBlogResult(){
    this.recent_tweets = [];
    this.resultDropdownValues = {};
    this.selectedFilters = {};
    let data = {};
    data['section'] = "blog";
    data['screen_name'] = this.blogUrl;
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

        //show edit for all tweets for primary & secondary themes
        this.showHideDropdownValues()

        //show edit for all tweets for lob
        for(let i=0; i< this.recent_tweets.length; i++){
          this.editLobChip['lob'][i] = {};

          if((this.recent_tweets[i].hasOwnProperty('classification_results')) && (this.recent_tweets[i].classification_results.hasOwnProperty('lob')) &&  this.checkLobKeyPresent(this.recent_tweets[i].classification_results.lob))
          {
            let data = this.recent_tweets[i].classification_results.lob;
            for(var key in data){
              this.editLobChip['lob'][i][key] = false;
            }

          } else {
            this.recent_tweets[i]['classification_results']['lob'] = {};
            this.recent_tweets[i]['classification_results']['lob']['lob_key'] = [];
            this.editLobChip['lob'][i]['lob_key'] = true;
          }

        }

        //hide submit for tweets
        for(let i=0; i< this.recent_tweets.length; i++){
          this.enableSubmit[i] = false;
        }

      });
  }

  //hide or show dropdown values
  showHideDropdownValues(){
    for(let i=0; i< this.recent_tweets.length; i++){
      // let checkPrimaryPresent = Object.keys(this.recent_tweets[i]['classification_results']['primary_theme']).length;
      // let checkSecondaryPresent = Object.keys(this.recent_tweets[i]['classification_results']['secondary_theme']).length;
      // let checkObjectivePresent = Object.keys(this.recent_tweets[i]['classification_results']['objective']).length;

      let checkPrimaryPresent = this.checkLobKeyPresent(this.recent_tweets[i]['classification_results']['primary_theme']);
      let checkSecondaryPresent = this.checkLobKeyPresent(this.recent_tweets[i]['classification_results']['secondary_theme']);
      let checkObjectivePresent = this.checkLobKeyPresent(this.recent_tweets[i]['classification_results']['objective']);

      //add empty primary theme if primary theme not present
      if(checkPrimaryPresent){
        this.editChip['primary_theme'][i] = false;
      } else {
        this.recent_tweets[i]['classification_results']['primary_theme']['lob_key'] = [];
        this.editChip['primary_theme'][i] = true;
      }

      //add empty secondary theme if secondary theme not present
      if(checkSecondaryPresent){
        this.editChip['secondary_theme'][i] = false;
      } else {
        this.recent_tweets[i]['classification_results']['secondary_theme']['lob_key'] = [];
        this.editChip['secondary_theme'][i] = true;
      }

      //add empty objective if objective not present
      if(checkObjectivePresent){
        this.editChip['objective'][i] = false;
      } else {
        this.recent_tweets[i]['classification_results']['objective']['lob_key'] = [];
        this.editChip['objective'][i] = true;
      }

    }
  }

  //close tweets popup
  hidePopup(){
    this.showTweets = false;
  }

  checkStatus(e){
  }

  showDropdownOptions(index){
    this.showResultDropdown[index] = true;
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
    this.fitersObj['lob'] = [];
    for(let key in this.resultDropdownValues){
      if(key != "lob"){
        this.fitersObj[key] = this.resultDropdownValues[key];
      } else if(key == "lob"){
        for(let lobkey in this.resultDropdownValues['lob']){
          this.fitersObj['lob'].push(lobkey);
        }
      }
    }

  }

  //check only lob_key present in object
  checkLobKeyPresent(obj){
    if(Object.keys(obj).length == 1 && Object.keys(obj)[0] == "lob_key"){
      return false;
    } else if(Object.keys(obj).length == 0){
      return false;
    }
    return true;
  }

  createSelectedFilters(){
    for(let i=0; i<this.recent_tweets.length; i++){
      let objKey = this.recent_tweets[i]['id_str'];
      let results = Object.assign({}, this.recent_tweets[i]['classification_results']);
      this.selectedFilters[objKey] = {};

      //create filters
      for(let key in this.resultDropdownValues){
        this.selectedFilters[objKey][key] = (results.hasOwnProperty(key) && this.checkLobKeyPresent(results[key])) ? results[key] : {};
      }

    }
  }

  submitFilters(id, index){

    this.createSelectedFilters();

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
      // this.getTweets(true);
      this.showTableLoader = false;
      // console.log("on end")

    } else {
      // console.log("not end");
    }
  }

  //show cnfirm alert for delete
  deleteTweets(){
    this.deleteTweetPopup = true;
  }

  //delete tweets after confirm
  confirmDelete(){
    this.deleteTweetPopup = false;
    let deleteArr = [];
    if(!this.common.isEmpty(this.recent_tweets_checkboxes)){
      this.showTweetsLoader = true;
      for(let key in this.recent_tweets_checkboxes){
        let index = parseInt(key);
        deleteArr.push(this.recent_tweets[index].id_str);
        this.recent_tweets.splice(index, 1);
      }

      //call delete
      let data= {};
      data['section'] = "twitter";
      data['correction_data'] = {};
      data['correction_data']['id_list'] = deleteArr;
      data['correction_data']['delete'] = true;

      //empty checkbox empty
      this.recent_tweets_checkboxes = {};
      this.twitterService.sendOptionRequest(data);
      this.showTweetsLoader = false;
    }
  }

  //add result for classified results
  add(event: MatChipInputEvent,id, key, parentKey, options, index): void {
    if(!this.matAutocomplete.isOpen)
    {
        const input = event.input;
        const value = event.value;

        //if key from lob
        // if(isLob){
          if(!this.selectedFilters[id].hasOwnProperty(parentKey)){
            this.selectedFilters[id][parentKey] = {};
          }

          if(!this.selectedFilters[id][parentKey].hasOwnProperty(key)){
            this.selectedFilters[id][parentKey][key]=[];
          }

          // Add

        if(parentKey == "lob"){
          if ((value || '').trim() && options.indexOf(value) != -1) {
            this.selectedFilters[id][parentKey][key].push(value.trim());
            this.enableSubmit[index] = true;
          }
        } else {
          if ((value || '').trim()) {
            this.selectedFilters[id][parentKey][key].push(value.trim());
            this.recent_tweets[index]['classification_results'][parentKey][key].push(value.trim());
            this.enableSubmit[index] = true;
          }
        }
        // Reset the input value
        if (input) {
          input.value = '';
        }
    }


  }

  //if result selected from autocomplete for classified results
  selected(event: MatAutocompleteSelectedEvent,id, key, parentKey, index): void {
    // if(isLob){
      if(!this.selectedFilters[id].hasOwnProperty(parentKey)){
        this.selectedFilters[id][parentKey] = {};
      }

      if(!this.selectedFilters[id][parentKey].hasOwnProperty(key)){
        this.selectedFilters[id][parentKey][key]=[];
      }


      this.selectedFilters[id][parentKey][key].push(event.option.viewValue.trim());
      this.recent_tweets[index]['classification_results'][parentKey][key].push(event.option.viewValue.trim());
      this.enableSubmit[index] = true;

  }
  //remove chip from classified results
  remove(val,id, key, parentKey, index): void {
    //if key from lob
    // if(isLob){
    if(val){
      const newIndex = this.selectedFilters[id][parentKey][key].indexOf(val);

      if (newIndex >= 0) {
        this.selectedFilters[id][parentKey][key].splice(newIndex, 1);
        this.recent_tweets[index]['classification_results'][parentKey][key].splice(newIndex, 1);
      }
      console.log("ffff", this.recent_tweets[index]['classification_results'][parentKey][key])
      // const rIndex = this.recent_tweets[index]['classification_results'][parentKey][key].indexOf(val);
      // if (index >= 0) {
      //   this.recent_tweets[index]['classification_results'][parentKey][key].splice(rIndex, 1);
      // }

    } else {
      //delete key from object
      delete this.selectedFilters[id][parentKey][key];
      delete this.recent_tweets[index]['classification_results'][parentKey][key];

      //check sub keys present or not for show empty input
      if(this.common.isEmpty(this.selectedFilters[id][parentKey]) && (['primary_theme', 'secondary_theme', 'objective'].indexOf(parentKey) != -1)){
        this.recent_tweets[index]['classification_results'][parentKey]['lob_key'] = [];
        this.selectedFilters[id][parentKey]['lob_key'] = [];
        this.editChip[parentKey][index] = true;
      } else if(parentKey == 'lob' && this.common.isEmpty(this.selectedFilters[id]['lob'])){
        this.recent_tweets[index]['classification_results']['lob']['lob_key'] = [];
        this.editLobChip['lob'][index]['lob_key'] = true;
        this.enableSubmit[index] = true;
      }

    }
    this.enableSubmit[index] = true;
  }

  hideDeletePopup(){
    this.deleteTweetPopup = false;
  }

  changedObjectiveValue(val,id,i, key, oldKey){
    // console.log("hhh1",this.recent_tweets[i])
    // if(key == "objective"){
    //   this.recent_tweets[i]['classification_results'][key] = {};
    //   this.recent_tweets[i]['classification_results'][key][val] = [];
    //   this.showResultDropdown[i] = false;
    // } else {
      this.editChip[key][i] = false;
      let arr = Object.assign([], this.recent_tweets[i]['classification_results'][key][oldKey])
      delete this.recent_tweets[i]['classification_results'][key][oldKey];
      this.recent_tweets[i]['classification_results'][key][val] = [];
      // this.recent_tweets[i]['classification_results'][key][val] =  arr;
    // }
    this.enableSubmit[i] = true;
  }

  // after change lob filter key
  changedLobValue(val,id,i, key){
    this.editLobChip['lob'][i][key] = false;
    delete this.recent_tweets[i]['classification_results']['lob'][key];
    this.recent_tweets[i]['classification_results']['lob'][val] = [];
    this.enableSubmit[i] = true;
  }

  showDropdownValues(key, index){
    this.editChip[key][index] = true;
  }

  //show lob dropdown values
  showLobDropdownValues(key, index){
    this.editLobChip['lob'][index][key] = true;
  }

  //add lob category
  addLob(index){
    this.recent_tweets[index]['classification_results']['lob']['lob_key'] = [];
    this.editLobChip['lob'][index]['lob_key'] = true;
    this.enableSubmit[index] = true;
  }

  //show plus icon
  isShowPlus(index, obj){
    if(index == (Object.keys(obj).length - 1)){
      return true;
    }
    return false;
  }

}
