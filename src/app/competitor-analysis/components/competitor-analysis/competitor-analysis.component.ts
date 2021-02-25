import { Component, OnInit } from '@angular/core';
import { CompetitorAnalysisService } from '../../services/competitor-analysis.service';
import { Subscription } from 'rxjs';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';

@Component({
  selector: 'app-competitor-analysis',
  templateUrl: './competitor-analysis.component.html',
  styleUrls: ['./competitor-analysis.component.css']
})
export class CompetitorAnalysisComponent implements OnInit {
  inputText = "";
  sourceLink = "";
  getDataSubscription : Subscription;
  showResult = false;
  resultData = {};
  selectedData = {};
  selectedButtonStyle = {"border":"1px solid #f13770","color": "#f13770!important"};
  disableSubmit = true;
  showResultMsg = false;
  constructor(private competitorService: CompetitorAnalysisService, public common : CommonServiceService) { }

  ngOnInit() {
  }

  //submit form
  submitLabel(){
    this.competitorService.sendTextRequest({"text": this.inputText, "source": this.sourceLink});

    if(this.getDataSubscription){
      this.getDataSubscription.unsubscribe();
    }

    this.getDataSubscription = this.competitorService.getData().subscribe(
      (msg: any)  => {
        // console.log("helppp", msg)
        if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.all_values)){
          this.showResult = true;
          this.resultData = msg.all_values;

          if(!this.common.isEmpty(msg.results)){
            this.selectedData = msg.results;
          }
        }
      }
    );

  }

  //return class for selected option
  setStyles(key, value){
    if(this.selectedData[key] == value){
      return "competitor-selected";
    } else {
      return ;
    }
  }

  //set selected option on button click
  buttonAction(key, value){
    this.selectedData[key] = value;
    this.disableSubmit = false;
  }

  //when user add new value other than selected value
  selectedValueChange(e, key){
    if(e.target.value.trim()){
      this.selectedData[key] = e.target.value;
      this.disableSubmit = false;
    }
  }

  //when textarea value change
  doTextareaValueChange(e){
    this.inputText = e.target.value;
  }

  //submit corrected result
  submitResult(){
    this.competitorService.sendTextRequest({"text": this.inputText, "source": this.sourceLink, "corrected_results": this.selectedData});
    this.disableSubmit = true;
    this.showResultMsg = true;
  }
}
