import { Component, OnInit, Input, SimpleChanges } from '@angular/core';
import { FormGroup } from '@angular/forms';
import { FormBuilder } from '@angular/forms';
import { Validators } from '@angular/forms';
import { RecommendationService } from '../../../shared/services/recommendation/recommendation.service';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { IPopup } from 'ng2-semantic-ui';

@Component({
  selector: 'app-manage-competitor',
  templateUrl: './manage-competitor.component.html',
  styleUrls: ['./manage-competitor.component.css']
})
export class ManageCompetitorComponent implements OnInit {

  btnClases: any = [];
  mainBtnClases: any = []; 
  @Input() competitors: any;
  competitorForm: FormGroup;
  opportunityId = 0;
  productName = "";
  userType = "";
  email = "";
  username = "";
  Managecompetitiorimg:string = '/assets/images/Manage-competitior.png'
 
  competitorsList = []; 

  constructor(private fb: FormBuilder, private recommendationService: RecommendationService, private common : CommonServiceService) { }

  ngOnInit() {
    this.btnClases = ['ui', 'button', 'headCustomBtn', 'addbtn', 'pointer'];
    this.mainBtnClases = ['ui', 'button'];

    let localData = <any>{};
    localData = this.common.getLocalData(0);
    this.userType = localData.usertype;
    this.email = localData.email;
    this.username = localData.username;

    this.createCompetitorForm();
  }

  ngOnChanges(changes: SimpleChanges){
    // console.log("competitors", this.competitors);
    if(!this.common.isEmpty(this.competitors) && !this.common.isEmpty(this.competitors['data'])){
      this.competitorsList = this.competitors['data'];
    }

    //set opportunity id
    if(!this.common.isEmpty(this.competitors) && !this.common.isEmpty(this.competitors['opportunity_id'])){
      this.opportunityId = this.competitors['opportunity_id'];
    }

    //set product name
    if(!this.common.isEmpty(this.competitors) && !this.common.isEmpty(this.competitors['product'])){
      this.productName = this.competitors['product'];
    }

  }

  //to create competitor form
  createCompetitorForm(){
    this.competitorForm = this.fb.group({
      name: ['', Validators.required],
      requestInfo: ''
    });
  }

  saveCompetitorRequest(){
    let competitorFormRequest = this.competitorForm.value;

    let competitor_request = {};
    competitor_request['operation'] = 'save_data';
    competitor_request['product_name'] = this.productName;
    competitor_request['competitor_name'] = competitorFormRequest.name;
    competitor_request['description'] = competitorFormRequest.requestInfo;
    competitor_request['email'] = this.email;
    competitor_request['username'] = this.username;
    competitor_request['time'] = Date.now();
    // data.filters[subrow].unshift('All');

    this.competitorsList.unshift(competitor_request);
    this.recommendationService.sendInit({"competitor_request": competitor_request, "opportunity_id": this.opportunityId});
    this.competitorForm.reset();

  }

  //to clear all list
  clearList(popup:IPopup){
    let competitor_request = {};
    competitor_request['product_name'] = this.productName;
    competitor_request['operation'] = 'clear_data';
    competitor_request['email'] = this.email;
    competitor_request['username'] = this.username;

    this.recommendationService.sendInit({"competitor_request": competitor_request, "opportunity_id": this.opportunityId});

    this.competitorsList = [];
    popup.close();
  }

}
