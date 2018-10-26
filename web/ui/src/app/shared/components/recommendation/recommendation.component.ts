import { Component, OnInit, Input, OnChanges, SimpleChanges } from '@angular/core';
import { CommonServiceService } from '../../services/common/common-service.service';
import { FormGroup, FormBuilder } from '@angular/forms';
import { RecommendationService } from "../../services/recommendation/recommendation.service";

@Component({
  selector: 'app-recommendation',
  templateUrl: './recommendation.component.html',
  styleUrls: ['./recommendation.component.css']
})
export class RecommendationComponent implements OnChanges {
  @Input() recommendations: any;
  recommendationsList = [];
  recommendationForm: FormGroup;

  constructor(private common : CommonServiceService, private fb: FormBuilder, private recommendationService: RecommendationService) { }

  ngOnInit() {
    this.createForm();
  }

  ngOnChanges(changes: SimpleChanges){
    console.log("recom", this.recommendations);
    if(!this.common.isEmpty(this.recommendations)){
      if(!this.common.isEmpty(this.recommendations['recommendations'])){
        this.recommendationsList = this.recommendations['recommendations'];
      }
      this.createForm();
    }

  }

  //create recommendation form
  createForm(){
    this.recommendationForm = this.fb.group({
      recommendation: '',
      hotTip: false,
    });
  }

  //save recommendation details
  saveRecommendation(e){
    const recommendationObj = this.recommendationForm.value;
    this.recommendationService.sendInit({"statement": recommendationObj.recommendation, "flag": recommendationObj.hotTip, "opportunity_id": this.recommendations['opportunity_id'], "widget_name": this.recommendations['widget_name']});
  }

  //delete recommendation
  deleteRecommendation(){
    console.log("dddd");
    this.recommendationService.deleteRecommendation({"statement_id": 0});
  }

  //edit recommendation
  editRecommendation(){
    this.recommendationForm.get('recommendation').setValue("hhhhh");
  }
}
