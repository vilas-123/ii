import { Component, OnInit, Input, Output, OnChanges, SimpleChanges } from '@angular/core';
import { CommonServiceService } from '../../services/common/common-service.service';
import { FormGroup, FormBuilder } from '@angular/forms';
import { RecommendationService } from "../../services/recommendation/recommendation.service";
import { EventEmitter } from '@angular/core';

@Component({
  selector: 'app-recommendation',
  templateUrl: './recommendation.component.html',
  styleUrls: ['./recommendation.component.css']
})
export class RecommendationComponent implements OnChanges {
  @Input() recommendations: any;
  @Output() valueChange = new EventEmitter();
  recommendationsList = [];
  recommendationForm: FormGroup;
  opportunityId = 0;
  widget_key = "";
  userType = "";
  email = "";
  username = "";
  operationFlag = "";
  checkHottip = false;
  oldStatement = "";
  topicimg:any;

  constructor(private common : CommonServiceService, private fb: FormBuilder, private recommendationService: RecommendationService) { }

  ngOnInit() {
    this.topicimg = 'assets/images/topic.png';
    // console.log("this.recommendationsList",this.recommendationsList)
    this.checkHottip = false;
    this.createForm();
    let localData = <any>{};
    localData = this.common.getLocalData(0);
    this.userType = localData.usertype;
    this.email = localData.email;
    this.username = localData.username;

    // console.log("saveRecommendation",localData);
  }

  ngOnChanges(changes: SimpleChanges){
    // console.log("recom", this.recommendations);
    // console.log("userType", this.userType);
    if(!this.common.isEmpty(this.recommendations)){
      if(!this.common.isEmpty(this.recommendations['recommendations'])){
        this.recommendationsList = this.recommendations['recommendations'];
      } else {
        this.recommendationsList = [];
      }
        this.opportunityId = this.recommendations['opportunity_id'];
        this.widget_key = this.recommendations['widget_key'];
      this.createForm();
    }

  }

  //create recommendation form
  createForm(){
    this.recommendationForm = this.fb.group({
      recommendation: '',
      hotTip: false,
      time: ''
    });
  }

  //save recommendation details
  saveRecommendation(obj = {}){

    const recommendationObj = (!this.common.isEmpty(obj)) ?  obj: this.recommendationForm.value;
    let operation = (this.operationFlag)? this.operationFlag : "save";
    let newObj = <any>{};

    newObj['statement'] = recommendationObj.recommendation;
    newObj['flag'] = (!this.common.isEmpty(recommendationObj.hotTip)) ? recommendationObj.hotTip : false;
    newObj['opportunity_id'] = this.opportunityId;
    newObj['time'] = (recommendationObj.time) ? recommendationObj.time : Date.now();
    newObj['email'] = this.email;
    newObj['widget_key'] = this.widget_key;
    newObj['operation'] = operation;
    newObj['oldValue'] = this.oldStatement;
    newObj['analyst_name'] = (recommendationObj.analyst_name) ? recommendationObj.analyst_name : "";



    if(operation == "save"){
      this.recommendationsList.push(newObj);
    } else if(operation == "edit"){
      this.recommendationsList.forEach(element => {
        if(element.time == newObj.time){
          let index = this.recommendationsList.indexOf(element);
          element.statement = newObj.statement;
          element.flag = newObj.flag;
        }
      });
    }

    this.valueChange.emit(newObj);

    // console.log("sObj",newObj);

    this.recommendationService.sendInit(newObj);
    this.operationFlag = "";
    this.oldStatement = "";
    this.checkHottip = false;
    this.recommendationForm.reset();
  }

  //delete recommendation
  deleteRecommendation(item){
    //remove from list
    this.recommendationsList.forEach(element => {
      if(element.time == item.time){
        let index = this.recommendationsList.indexOf(element);

        this.recommendationsList.splice(index, 1);

      }
    });
    this.operationFlag = "delete";
    let obj = {};
    obj['recommendation'] = item.statement;
    obj['time'] = item.time;
    obj['hotTip'] = (item.flag) ? item.flag : false;
    this.saveRecommendation(obj);
  }

  //edit recommendation
  editRecommendation(item){
  // console.log("checked item",item);
  this.operationFlag = "edit";
  this.oldStatement = item.statement;
    this.recommendationForm.get('recommendation').setValue(item.statement);
    this.recommendationForm.get('time').setValue(item.time);
    this.checkHottip = item.flag;
  }
}
