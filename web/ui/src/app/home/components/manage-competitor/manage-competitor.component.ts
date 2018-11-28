import { Component, OnInit, Input, SimpleChanges, ViewChild, ElementRef } from '@angular/core';
import { FormGroup } from '@angular/forms';
import { FormBuilder } from '@angular/forms';
import { Validators } from '@angular/forms';
import { RecommendationService } from '../../../shared/services/recommendation/recommendation.service';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { IPopup } from 'ng2-semantic-ui';
import { transform } from 'topojson';
import { transition } from '@angular/animations';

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
  showerroe:boolean = false;
  Managecompetitiorimg:string = '/assets/images/Manage-competitior.png';
  inputvall = '';

  @ViewChild('name') nameField: ElementRef;
  @ViewChild('textareabox') textareaField: ElementRef;
 
 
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

  inputfun(nameInputtab,disInputtab,buttontab,blockType,clicktype){
    if( this.inputvall != ''){
      if(blockType == 'name' && clicktype == 'next'){
        nameInputtab.style['transform']='translateX(-100%)';
        disInputtab.style['transform']='translateX(-100%)';
        buttontab.style['transform']='translateX(-100%)';
        setTimeout(() => {
          this.textareaField.nativeElement.focus();
          this.nameField.nativeElement.blur();
        }, 400);
        disInputtab.classList.add('addanm');
      }
      if(blockType == 'dis' && clicktype == 'back'){
        nameInputtab.style['transform']='translateX(0%)';
        disInputtab.style['transform']='translateX(0%)';
        buttontab.style['transform']='translateX(0%)';
      }
      if(blockType == 'dis' && clicktype == 'next'){
        nameInputtab.style['transform']='translateX(-200%)';
        disInputtab.style['transform']='translateX(-200%)';
        buttontab.style['transform']='translateX(-200%)';
        setTimeout(() => {
          console.dir(buttontab.classList)
          buttontab.classList.add('reqsend');
        }, 600);
      }
      if(blockType == 'submit' && clicktype == 'back'){
        nameInputtab.style['transform']='translateX(-100%)';
        disInputtab.style['transform']='translateX(-100%)';
        buttontab.style['transform']='translateX(-100%)';
       
      }
    }else{
      this.showerroe = true;
    }
      
  }
  
  nameEnter(nameInputtab,disInputtab,buttontab,blockType,clicktype,e,input){
    if(e.keyCode == 13 && input.value != ''){
      this.inputfun(nameInputtab,disInputtab,buttontab,blockType,clicktype)
    }else{
      this.showerroe = true;
    }
  }
 
  inputVal(input){
    this.inputvall = input.value
    if( this.inputvall != ''){
      this.showerroe = false;
    }else{
      this.showerroe = true;
    }
  }

  inputKey(e){
    console.log(e)
  }

  //to create competitor form
  createCompetitorForm(){
    this.competitorForm = this.fb.group({
      name: ['', Validators.required],
      requestInfo: ''
    });
  }

  focusinput() {
    setTimeout(() => {
      this.nameField.nativeElement.focus();
      this.textareaField.nativeElement.blur();
    }, 400);
  }

  saveCompetitorRequest(popup:IPopup){ 

      document.documentElement.scrollTop += 2;
      let competitorFormRequest = this.competitorForm.value;
      let competitor_request = {};
      competitor_request['operation'] = 'save_data';
      competitor_request['product_name'] = this.productName;
      competitor_request['competitor_name'] = competitorFormRequest.name;
      competitor_request['description'] = competitorFormRequest.requestInfo;
      competitor_request['email'] = this.email;
      competitor_request['username'] = this.username;
      competitor_request['time'] = Date.now();
  
      this.competitorsList.unshift(competitor_request);
      this.recommendationService.sendInit({"competitor_request": competitor_request, "opportunity_id": this.opportunityId});
      this.competitorForm.reset();
      setTimeout(() => {
        popup.close();
      }, 4000);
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
