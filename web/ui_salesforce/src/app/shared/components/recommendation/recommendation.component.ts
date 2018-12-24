import { Component, OnInit, Input, Output, OnChanges, SimpleChanges, EventEmitter } from '@angular/core';
import { CommonServiceService } from '../../services/common/common-service.service';
import { FormGroup, FormBuilder, Validators } from '@angular/forms';
import { RecommendationService } from "../../services/recommendation/recommendation.service";


@Component({
  selector: 'app-recommendation',
  templateUrl: './recommendation.component.html',
  styleUrls: ['./recommendation.component.css']
})
export class RecommendationComponent implements OnChanges {
  @Input() recommendations: any;
  @Output() valueChange = new EventEmitter();
  recommendationsList = <any>[];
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
  flag = <any>[];
  showcustomdialog:boolean = false;
  listValuetodelet: any = {};

  constructor(private common : CommonServiceService, private fb: FormBuilder, private recommendationService: RecommendationService) { }

  ngOnInit() {
    this.recommendationsList = [];
    if(this.recommendations.widget_key == "vendor_data"){
      if(!this.common.isEmpty(this.recommendations['recommendations'])){
        this.recommendationsList = this.recommendations['recommendations'];
        this.common.vendorRecommendations = this.recommendations['recommendations'];
        this.flag= this.recommendations['recommendations'];
      } else {
        this.recommendationsList = this.common.vendorRecommendations ? this.common.vendorRecommendations : [];
      }

    }

    if(this.recommendations.widget_key == "competitors_data"){
      if(!this.common.isEmpty(this.recommendations['recommendations'])){
        this.recommendationsList = this.recommendations['recommendations'];
        this.common.competitorsRecommendations = this.recommendations['recommendations'];
        this.flag= this.recommendations['recommendations'];
      } else {
        this.recommendationsList = this.common.competitorsRecommendations ? this.common.competitorsRecommendations : [];
      }

    }

    if(this.recommendations.widget_key == "relationship_analysis"){
      if(!this.common.isEmpty(this.recommendations['recommendations'])){
        this.recommendationsList = this.recommendations['recommendations'];
        this.common.relationshipRecommendations = this.recommendations['recommendations'];
        this.flag= this.recommendations['recommendations'];
      } else {
        this.recommendationsList = this.common.relationshipRecommendations ? this.common.relationshipRecommendations : [];
      }

    }

    if(this.recommendations.widget_key == "contracts_info"){
      if(!this.common.isEmpty(this.recommendations['recommendations'])){
          this.recommendationsList = this.recommendations['recommendations'];
          this.common.contractsInfoRecommendations = this.recommendations['recommendations'];
        } else {
          this.recommendationsList = this.common.contractsInfoRecommendations ? this.common.contractsInfoRecommendations : [];
        }
    }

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
        console.log("gggg11", this.recommendations['recommendations']);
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
      recommendation: ['', Validators.required],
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

    newObj['time'] = (recommendationObj.time) ? recommendationObj.time : Date.now();
    newObj['email'] = this.email;
    newObj['widget_key'] = this.widget_key;
    newObj['operation'] = operation;
    newObj['oldValue'] = this.oldStatement;
    newObj['analyst_name'] = (recommendationObj.analyst_name) ? recommendationObj.analyst_name : this.username;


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

    newObj['length'] = this.recommendationsList.length;

    if(newObj.widget_key == 'vendor_data'){
      this.common.vendorRecommendations = this.recommendationsList;
    }

    if(newObj.widget_key == 'contarcts_info'){
      this.common.contractsInfoRecommendations = this.recommendationsList;
    }

    if(newObj.widget_key == 'relationship_analysis'){
      this.common.relationshipRecommendations = this.recommendationsList;
    }


    this.valueChange.emit(newObj);

    this.recommendationService.sendInit({"recommendation_request":newObj, 'opportunity_id': this.opportunityId});
    this.operationFlag = "";
    this.oldStatement = "";
    this.checkHottip = false;
    this.recommendationForm.reset();
  }

  //reset form when open popup for add new recommendation
  clearForm(){
    this.operationFlag = "";
    this.recommendationForm.reset();
  }

  openDialog(item){
    this.showcustomdialog = true;
    this.listValuetodelet = item;
    console.log('listValuetodelet',this.listValuetodelet)
  }

  dialogValue(type:boolean){
    console.log('listValuetodelet',type)
    if(type === true){
      this.deleteRecommendation(this.listValuetodelet);
      this.showcustomdialog = false;
    }else{
      this.showcustomdialog = false;
      return;
    }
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
    this.listValuetodelet = {};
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
