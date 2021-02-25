import { Component, OnInit, Inject, ElementRef, ViewChild, OnDestroy } from '@angular/core';
import { HelpService } from '../../services/help-service/help.service';
import {MAT_DIALOG_DATA, MatDialogRef, MatAutocomplete, MatChipList, MatChipInputEvent, MatAutocompleteSelectedEvent} from "@angular/material";
import { FormGroup, FormBuilder, Validators, FormControl } from '@angular/forms';
import { Observable, Subscription } from 'rxjs';
import { ENTER, COMMA } from '@angular/cdk/keycodes';
import { OpportunitiesService } from '../../services/opportunities-service/opportunities.service';
import { CommonServiceService } from '../../services/common/common-service.service';

@Component({
  selector: 'app-settingform',
  templateUrl: './settingform.component.html',
  styleUrls: ['./settingform.component.css']
})
export class SettingformComponent implements OnInit,OnDestroy {
  public fruitCtrl = new FormControl();
  public fruitCtrl1 = new FormControl();
  public fruitCtrl2 = new FormControl();
  public fruitCtrl3 = new FormControl();
  public fruitCtrl4 = new FormControl();
  public filteredFruits: Observable<string[]>;

  @ViewChild('accountList') accountList: MatChipList;
  @ViewChild('fruitInput') fruitInput: ElementRef<HTMLInputElement>;
  @ViewChild('fruitInput1') fruitInput1: ElementRef<HTMLInputElement>;
  @ViewChild('fruitInput2') fruitInput2: ElementRef<HTMLInputElement>;
  @ViewChild('fruitInput3') fruitInput3: ElementRef<HTMLInputElement>;
  @ViewChild('fruitInput4') fruitInput4: ElementRef<HTMLInputElement>;
  @ViewChild('fruitInput5') fruitInput5: ElementRef<HTMLInputElement>;
  @ViewChild('auto1') matAutocomplete: MatAutocomplete;
  @ViewChild('auto2') matAutocomplete2: MatAutocomplete;
  @ViewChild('auto3') matAutocomplete3: MatAutocomplete;
  @ViewChild('query') queryInput;
  @ViewChild('queryC') queryInput1;
  
  post: any;
  selectable = true;
  addOnBlur = true;
  account = new FormControl();
  filteredAccounts: Observable<string[]>;
  accounts = <any>[];
  industries = <any>[];
  lobs = <any>[];
  competitions = <any>[];
  
  removable: boolean = true;
  separatorKeysCodes = [ENTER, COMMA];
  selectedVal = "No";

  form: FormGroup;
  questionList = <any>[];
  oldQuestionValue = <any>[];
  settingIntroForm: FormGroup;
  formAnswers = <any>[];
  received_ans = <any>[];
  answers = <any>[];
  answers1 = <any>[];
  answers2 = <any>[];
  answers3 = <any>[];
  answers4 = <any>[];
  suggestions = <any>[];
  index = 0;
  i=0;
  qry: any;
  typesOptionsArray: string[][] = [];
  public search = '';
  public search1 = '';
  temp: any;
  response: any;
  formLoader = true;
  opSubscription: Subscription;
  submitted = false;
  accountErrors=false;
  industryErrors=false;
  lobErrors=false;
  competitionErrors=false;  
  toggleVErrors = false;
  mobNoError = false;
  qry1: any;

  constructor(
    private fb: FormBuilder, 
    private elRef:ElementRef,
    private opService: OpportunitiesService,
    private common: CommonServiceService,
    private dialogRef: MatDialogRef<SettingformComponent>,
    @Inject(MAT_DIALOG_DATA) data
  ) 
  { 
    this.createForm();
  }


  ngOnInit() {
    this.opSubscription = this.opService.getAsmiIntroData().subscribe(
      (data: any)  => {
        console.log('data============================>',data);
        this.response = data;
        this.questionList = data.question_ans_asmi_intro;
        this.oldQuestionValue = data.old_asmi_intro;
        //console.log('questionList===>',this.questionList);
        this.formLoader = false;
        if(!this.common.isEmpty(data) && !this.common.isEmpty(data.old_asmi_intro)){
          if(this.oldQuestionValue[0].answer.length){
            this.answers = this.oldQuestionValue[0].answer;
            this.settingIntroForm.controls.account.setValue(this.answers);
          }
          if(this.oldQuestionValue[1].answer.length){
            this.answers1 = this.oldQuestionValue[1].answer;   
            this.answers1.map((item) => {
              this.onClicked(item);                  
            });
            this.settingIntroForm.controls.industry.setValue(this.answers1);
          }
          if(this.oldQuestionValue[2].answer.length){
            this.answers2 = this.oldQuestionValue[2].answer;
            this.answers2.map((item) => {
              this.onClickedLob(item);                
            });
            this.settingIntroForm.controls.lob.setValue(this.answers2);
          }
          if(this.oldQuestionValue[3].answer.length){
            this.answers3 = this.oldQuestionValue[3].answer;
            this.settingIntroForm.controls.competition.setValue(this.answers3);
          }
          if(this.oldQuestionValue[4].answer.length){
            this.answers4 = this.oldQuestionValue[4].answer;      
            this.settingIntroForm.controls.toggleValue.setValue(this.answers4[0]);
            this.settingIntroForm.controls.mobileNo.setValue(this.answers4[1]);
            this.selectedVal = this.answers4[0];
          }
        }        
    },
    (err) => {
      console.error('ERROR:',err);
      this.closeDialog();
    },
    () => { console.log('doneeeeeeeeeeeeee');
    });
  }

  createForm(){
    this.settingIntroForm = this.fb.group({
      account: ['',[Validators.required]],
      industry: ['',[Validators.required]],
      lob: ['',[Validators.required]],
      competition: ['',[Validators.required]],
      needUpdate: '',
      toggleValue:'',
      mobileNo: ['',[Validators.required]]
    });
  }
  sendQueryH(query){
    if(this.qry != query){
      console.log('query===>',query);
      this.qry= query;
      this.answers.push(query);
      this.accountErrors = false;
      console.log("query answer ary",this.answers);
      this.settingIntroForm.controls.account.setValue(this.answers);
      this.elRef.nativeElement.querySelector('#search-boxH').value = "";
      document.getElementById('search-boxH').innerText = "";
    }
  }
  sendQuery1(queryC){
    console.log('query===>',queryC);
  if(this.qry1 != queryC){
    this.answers3.push(queryC);
    this.qry1 = queryC;

    console.log("query answer ary",this.answers3);
    this.settingIntroForm.controls.competition.setValue(this.answers3);
    // this.queryInput1.nativeElement.value = "";

    this.elRef.nativeElement.querySelector('#search-box1').value = "";
  }
  }
  removeF(item, type){
    const index = this.answers.indexOf(item);
    if (index >= 0) {
      this.answers.splice(index, 1);
      /* if(this.answers.length==0){
        this.accountErrors=true;
      }else{
        this.accountErrors=false;
      } */
    }
  }

  remove(item, type){
    const index = this.answers1.indexOf(item);
    this.typesOptionsArray = this.questionList[1].suggestion;
    if (index >= 0) {
      this.answers1.splice(index, 1);
      for (let i = this.typesOptionsArray.length; i > index; i--) { 
        this.typesOptionsArray[i] = this.typesOptionsArray[i - 1]; 
    }
      this.typesOptionsArray[index]=item;
    }

    
  }

  remove1(item, type){
    const index = this.answers2.indexOf(item);
    this.typesOptionsArray = this.questionList[2].suggestion;
    if (index >= 0) {
      this.answers2.splice(index, 1);
      for (let i = this.typesOptionsArray.length; i > index; i--) { 
        this.typesOptionsArray[i] = this.typesOptionsArray[i - 1]; 
    }
      this.typesOptionsArray[index]=item;
    }
  }

  remove3(item, type){
    const index = this.answers3.indexOf(item);

    if (index >= 0) {
      this.answers3.splice(index, 1);
    }
  }
  public selected(event: MatAutocompleteSelectedEvent): void {
    this.answers.push(event.option.viewValue);
    this.accountErrors=false;
    console.log("answres",this.answers);
    if(this.index == 0){
    this.fruitInput.nativeElement.value = '';
    this.fruitCtrl.setValue(null);
    this.fruitInput.nativeElement.blur();}
  }

  public selected1(event: MatAutocompleteSelectedEvent,suggestion): void {
    this.answers1.push(event.option.viewValue);
    this.industryErrors=false;
    this.fruitInput1.nativeElement.value = '';
    this.fruitCtrl1.setValue(null);
    this.fruitInput1.nativeElement.blur();
  }

  public selected2(event: MatAutocompleteSelectedEvent): void {
    this.answers2.push(event.option.viewValue);
    this.lobErrors=false;
    console.log("newselected2",this.answers2);
    this.fruitInput2.nativeElement.value = '';
    this.fruitCtrl2.setValue(null);
    this.fruitInput2.nativeElement.blur();
  }

  public selected3(event: MatAutocompleteSelectedEvent): void {
    this.answers3.push(event.option.viewValue);
    console.log("newselected3",this.answers3);
    this.fruitInput3.nativeElement.value = '';
    this.fruitCtrl3.setValue(null);
    this.fruitInput3.nativeElement.blur();
  }
  
  onClicked(suggestion) { 
    this.temp = this.questionList[1].suggestion;
    let index = this.temp.indexOf(suggestion);
    let element = this.temp[index];
    
    if (index >= 0) {
      this.temp.splice(index, 1);
    }
    
  }

  onClickedLob(suggestion) {
    this.temp = this.questionList[2].suggestion;
    let index = this.temp.indexOf(suggestion);
    let element = this.temp[index];
    
    if (index >= 0) {
      this.temp.splice(index, 1);
    }
    
  }

  addItem2(event: MatChipInputEvent,type){
    let sug=this.questionList[2].suggestion;
    const input = event.input;
    const value = event.value; 
    //if(this.index == 2){
      if ((value || '').trim() && (sug.includes(value))) {
      this.answers2.push(value.trim());
      this.lobErrors = false;
      console.log("answer2 value",this.answers2)
    }
    // Reset the input value
    if (input) {
      input.value = '';
    }
    this.fruitCtrl2.setValue(null);
    this.settingIntroForm.controls.lob.setValue(this.answers2);
    //}
  }

  addItem1(event: MatChipInputEvent,type): void {
    let sug=this.questionList[1].suggestion;
    const input = event.input;
    const value = event.value;
    
    if ((value || '').trim() && (sug.includes(value))) {
      this.answers1.push(value.trim());
      this.industryErrors=false;
      console.log("answer1 value",this.answers1)
      // this.fruitInput1.nativeElement.hidden = true;
    }
    // Reset the input value
    if (input) {
      input.value = '';
    }
    
    this.settingIntroForm.controls.industry.setValue(this.answers1);    
  }

  onValChange(val){
    this.settingIntroForm.controls['toggleValue'].setValue(val);
    this.selectedVal = val;
    this.toggleVErrors = false;
  }
  // convenience getter for easy access to form fields
  get f() { return this.settingIntroForm.controls; }

  saveSetting(post) {
    this.submitted = true;
    //console.log('value--------------------->',this.settingIntroForm.value);
    
    let formData = this.settingIntroForm.value;
    
    if(formData.account.length == 0){
      this.accountErrors = true;
    }else{
      this.accountErrors = false;
    }
    if(formData.industry.length == 0){
      this.industryErrors = true;
    }else{
      this.industryErrors = false;
    }
    if(formData.lob.length == 0){
      this.lobErrors = true;
    }else{
      this.lobErrors = false;
    }
    if(formData.competition.length == 0){
      this.competitionErrors = true;
    }else{
      this.competitionErrors = false;
    }
    if(formData.toggleValue.length == 0){
      this.toggleVErrors = true;
    }else{
      this.toggleVErrors = false;
    }
    if(formData.toggleValue == 'No'){
      formData.mobileNo = '';
      this.mobNoError= false;
    }else if(formData.toggleValue == 'Yes'){
      if(formData.mobileNo.length == 0){
        this.mobNoError= true;
      }else{
        this.mobNoError= false;
      }
    }
    if(this.accountErrors || this.industryErrors || this.lobErrors || this.competitionErrors || this.toggleVErrors || this.mobNoError){
      return;
    }
    
    // stop here if form is invalid
    /* if (this.settingIntroForm.invalid) {
        return;
    } */
    this.received_ans = [ 
      {  answer:formData.account, question: this.questionList[0].question },
      {  answer:formData.industry, question: this.questionList[1].question },
      {  answer:formData.lob, question: this.questionList[2].question },
      {  answer:formData.competition, question: this.questionList[3].question },
      {  answer:[formData.toggleValue,formData.mobileNo], question: this.questionList[4].question },
    ];
    let updateData = {
      "received_ans": this.received_ans
    }
    // console.log('Submited DATA =========>',updateData);
    this.opService.sendData(updateData);
    this.dialogRef.close();
  }

  closeDialog() {
    this.dialogRef.close();
  }
  ngOnDestroy() {
    this.opSubscription.unsubscribe();
  } 

}
