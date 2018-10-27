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

  constructor(private common : CommonServiceService, private fb: FormBuilder, private recommendationService: RecommendationService) { }

  ngOnInit() {
    this.createForm();
    let localData = <any>{};
    localData = this.common.getLocalData(0);
    this.userType = localData.usertype;
    this.email = localData.email;
    console.log("userType", localData.usertype);
  }

  ngOnChanges(changes: SimpleChanges){
    console.log("recom", this.recommendations);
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
    let newObj = <any>{};

    newObj['statement'] = recommendationObj.recommendation;
    newObj['flag'] = recommendationObj.hotTip;
    newObj['time'] = "27 Oct 2018";
    newObj['email'] = this.email;
    newObj['widget_key'] = this.widget_key;

    this.recommendationsList.push(newObj);

    if(recommendationObj.hotTip){
      this.valueChange.emit(newObj);
    }

    this.recommendationService.sendInit({"statement": recommendationObj.recommendation, "flag": (!this.common.isEmpty(recommendationObj.hotTip)) ? recommendationObj.hotTip : false, "opportunity_id": this.opportunityId, "widget_key": this.widget_key, "time": recommendationObj.time, "email": this.email});
  }

  //delete recommendation
  deleteRecommendation(item){
    let obj = {};
    obj['recommendation'] = item.statement;
    obj['time'] = item.time;
    this.saveRecommendation(obj);
  }

  //edit recommendation
  editRecommendation(item){
    this.recommendationForm.get('recommendation').setValue(item.statement);
    this.recommendationForm.get('time').setValue(item.time);
  }
}
