import { Component, OnInit, Output, EventEmitter, SkipSelf, ViewChild, Renderer, ElementRef } from '@angular/core';
import { FormBuilder, FormGroup, Validators, ValidatorFn, AbstractControl, FormControl } from '@angular/forms';
import {COMMA, ENTER} from '@angular/cdk/keycodes';
import { MatChipInputEvent, MatChipList, MatAutocompleteSelectedEvent, MatAutocomplete, MatChipInput} from '@angular/material';
import * as introJs from 'intro.js/intro.js';
import { Router, ActivatedRoute, Params } from '@angular/router';
import { CommonServiceService } from '../../services/common/common-service.service';
import { Observable } from 'rxjs/Observable';
import { startWith, map } from 'rxjs/operators';
import { group } from '@angular/animations';
import { VALID } from '@angular/forms/src/model';
import { HelpService } from '../../services/help-service/help.service';
import { Subscription } from 'rxjs';
import { OpportunitiesService } from '../../services/opportunities-service/opportunities.service';
import { HeaderService } from '../../services/header-service/header.service';
import { HttpClient } from '@angular/common/http';
import { Socket } from 'ngx-socket-io';
import { invalid } from '@angular/compiler/src/render3/view/util';
import { t } from '@angular/core/src/render3';


@Component({
  selector: 'app-help',
  templateUrl: './help.component.html',
  styleUrls: ['./help.component.css']
})
export class HelpComponent implements OnInit {
  public fruitCtrl = new FormControl();
  public fruitCtrl1 = new FormControl();
  public fruitCtrl2 = new FormControl();
  public fruitCtrl3 = new FormControl();
  public fruitCtrl4 = new FormControl();
  public filteredFruits: Observable<string[]>;
  visible = true;
  private isDisabled = false;
  selectable = true;
  addOnBlur = true;
  sampleImg = ""
  currentSlideNumber = <any>1;
  helpForm: FormGroup;
  //added mat-chips for account
  account = new FormControl();
  filteredAccounts: Observable<string[]>;
  accounts = <any>[];
  industries = <any>[];
  lobs = <any>[];
  competitions = <any>[];
  userName = '';

  removable: boolean = true;
  separatorKeysCodes = [ENTER, COMMA];
  selectedVal = "no";
  @Output() slideNumber: EventEmitter<any> = new EventEmitter();
  introJS = introJs();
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
  // @ViewChild('query') queryInput: ElementRef;
  // @ViewChild('queryC') queryInput: ElementRef;
  @ViewChild('query') queryInput;
  @ViewChild('queryC') queryInput1;

  post: any;

  accId = 0;
  currentId :string =  '';
  Formreq : Subscription;
  allFormData = <any>{};
  solutions = <any>{};
  opSubscription: Subscription;
  link:string = '';
  questions = <any>[];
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
  typesOptionsArray: string[][] = [];
  public search = '';
  public search1 = '';
  temp: any;
  renderer: any;
  helpInfo: any;
  feedbackPopup: boolean;
  qry: any;
  qry1: any;

  constructor(private fb: FormBuilder,
    private  router: Router,
    private common: CommonServiceService,
    private helpService: HelpService,
    private opService: OpportunitiesService,
    private headerService : HeaderService,
    private render:Renderer,
    private route: ActivatedRoute,
    private http: HttpClient,
    private socket: Socket, private elRef:ElementRef) {
      this.createForm();
      // this.filteredFruits = this.fruitCtrl1.valueChanges.pipe(
      //   startWith(null),
      //   map((fruit: string | null) => fruit ? this._filter(fruit) : this.answers1.slice()));
  }

  ngOnInit() {
    this.sampleImg = 'assets/images/asmiLogo.png';
    this.opService.getInit();
    this.opSubscription = this.opService.getInit().subscribe(
      (msg: any)  => {
         console.log('homecall',msg);
         if(!this.common.isEmpty(msg) && !this.common.isEmpty(msg.asmi_intro)){
            console.log('questiuon',msg.asmi_intro);
            this.helpInfo =msg;
            this.questions = msg.asmi_intro;
            this.suggestions = msg.asmi_intro;
            //this.accounts = msg.asmi_intro.link;
            this.userName = msg.user_name;
         }


        });
  }

  createForm(){
    this.helpForm = this.fb.group({
      account: ['',[Validators.required, this.chipRequired]],
      industry: ['',[Validators.required]],
      lob: ['',[Validators.required]],
      competition: ['',[Validators.required]],
      needUpdate: '',
      toggleValue:'',
      mobileNo: ['',[Validators.required]]
    });
  }

  chipRequired(){

    // this.helpForm.get('account').valueChanges.subscribe(
    //       (account) => {
    //         this.helpForm.get('account').updateValueAndValidity();
    //       }

  }


  sendQueryH(query){

    if(this.qry != query){
      this.qry= query;
      this.answers.push(query);
      console.log("query answer ary",this.answers);
      this.search = "";
      this.helpForm.controls.account.setValue(this.answers);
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
    this.helpForm.controls.competition.setValue(this.answers3);
    // this.queryInput1.nativeElement.value = "";

    this.elRef.nativeElement.querySelector('#search-box1').value = "";
  }

}

  // setChangeValidate() {
  //   this.helpForm.get('mobileNo').valueChanges.subscribe(
  //     (mobileNo) => {
  //       if (mobileNo == '1') {
  //         this.helpForm.get('mobileNo').setValidators([Validators.required]);

  //       } else {
  //         this.helpForm.get('mobileNo').setValidators(Validators.required);
  //       }
  //       this.helpForm.get('mobileNo').updateValueAndValidity();
  //     }
  //   )
  // }

  goToPrevSlide(){
    this.currentSlideNumber -= 1;
  }

  goToNextSlide(){
    this.currentSlideNumber += 1;
    if (this.currentSlideNumber > 2){
    this.index += 1;
    }
    // if(this.currentSlideNumber >= 1 && this.helpForm.invalid && this.answers1.length === 0){
    //   this.render.setElementClass(event.target,"disable-div",true);
    // }
    // else
    // {
    //   this.render.setElementClass(event.target,"enable-div",true);
    // }

    if(this.currentSlideNumber == 8){
      this.slideNumber.emit(this.currentSlideNumber);
        if(window.location.href.indexOf("company-info") == -1){


             this.common.intro.start();

             document.querySelector('.introjs-skipbutton').addEventListener('click', event => {
              this.common.setNextIntroValue('false');
              localStorage.setItem('enableTour','false');
              this.common.setHideHelpIconValue('false');
              console.log("poo0000",this.common.setNextIntroValue)
              this.common.intro.exit();
            })

             this.feedbackPopup = false;
        }

      }
    }

    validateArrayNotEmpty(c: FormControl) {
      if (c.value && c.value.length === 0) {
        return {
          validateArrayNotEmpty: { valid: false }
        };
      }
      return null;
    }


  //remove item from chips
  removeF(item, type){
    const index = this.answers.indexOf(item);

    if (index >= 0) {
      this.answers.splice(index, 1);
    }
  }

  remove(item, type){
    const index = this.answers1.indexOf(item);
    this.typesOptionsArray = this.questions[1].suggestion;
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
    this.typesOptionsArray = this.questions[2].suggestion;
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
    console.log("answres",this.answers);
    if(this.index == 0){
    this.fruitInput.nativeElement.value = '';
    this.fruitCtrl.setValue(null);
    this.fruitInput.nativeElement.blur();}
  }

  public selected1(event: MatAutocompleteSelectedEvent,suggestion): void {
    this.answers1.push(event.option.viewValue);
    this.fruitInput1.nativeElement.value = '';
    this.fruitCtrl1.setValue(null);
    this.fruitInput1.nativeElement.blur();
  }

  public selected2(event: MatAutocompleteSelectedEvent): void {
    this.answers2.push(event.option.viewValue);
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
    this.temp = this.questions[1].suggestion;
    let index = this.temp.indexOf(suggestion);
    let element = this.temp[index];
    console.log(index)
    if (index >= 0) {
      this.temp.splice(index, 1);
    }

  }

  onClickedLob(suggestion) {
    this.temp = this.questions[2].suggestion;
    let index = this.temp.indexOf(suggestion);
    let element = this.temp[index];
    console.log(index)
    if (index >= 0) {
      this.temp.splice(index, 1);
    }

  }

  addItem2(event: MatChipInputEvent,type){
    let sug=this.questions[2].suggestion;
    const input = event.input;
    const value = event.value;
    if(this.index == 2){
      if ((value || '').trim() && (sug.includes(value))) {
      this.answers2.push(value.trim());
      console.log("answer2 value",this.answers2)
    }
    // Reset the input value
    if (input) {
      input.value = '';
    }
    this.fruitCtrl2.setValue(null);
    this.helpForm.controls.lob.setValue(this.answers2);
    }
  }

  addItem1(event: MatChipInputEvent,type): void {
    let sug=this.questions[1].suggestion;
    console.log("event",event)
      const input = event.input;
      const value = event.value;

      if ((value || '').trim() && (sug.includes(value))) {
        this.answers1.push(value.trim());
        console.log("answer1 value",this.answers1)
        // this.fruitInput1.nativeElement.hidden = true;
      }
      // Reset the input value
      if (input) {
        input.value = '';
      }

      this.helpForm.controls.industry.setValue(this.answers1);
      console.log("fruitctrl1",this.fruitCtrl1);
  }

  //add item in chips
//   addItem(event: MatChipInputEvent,type): void {
//     const input = event.input;
//     const value = event.value;

//     if(this.index == 0){
//         if ((value || '').trim()) {
//         this.answers.push(value.trim());
//         console.log("answer value",this.answers)
//       }
//       // Reset the input value
//       if (input) {
//         input.value = '';
//       }
//       this.fruitCtrl.setValue(null);
//     }
// }

  onValChange(val){
    this.helpForm.controls['toggleValue'].setValue(val);
    this.selectedVal = val;
    console.log("selected valueeeeeeeeeeeeePoo",this.selectedVal)
    // if(this.selectedVal == 'yes'){

    // }

  }



  //submit help form
  saveSetting(post){
      //this.currentSlideNumber += 1;
      this.goToNextSlide();
      //this.post=post;
      //this.common.setHiddenValue('false');
      this.common.setHideHelpIconValue('false');

      let formData = this.helpForm.value;
      //console.log("submittedform", formData);

      let userData: any = this.common.getLocalData(0);
     // console.log("user data",userData);

      this.received_ans = [ {  answer:formData.account, question: this.questions[0].question },
      { answer:formData.industry, question: this.questions[1].question },
      {  answer:formData.lob, question: this.questions[2].question },
      {  answer:formData.competition, question: this.questions[3].question },
      {  answer:[formData.toggleValue,formData.mobileNo], question: this.questions[4].question },
    ];

    //  if (formData.account!= '' && formData.industry!='' && formData.lob!='' && formData.competition!='' && (formData.mobileNo != '' || formData.toggleValue == "No")) {
    //   localStorage.setItem('enableTour', 'false')
    // }
    // else {
    //   localStorage.setItem('enableTour', 'true')
    // }
    localStorage.setItem('enableTour', 'true');

      this.solutions = {
         "received_ans": this.received_ans,
          "email":userData.email,
          "user_name":userData.username,
          "user_type":userData.usertype,
          "enableTour":this.common.enableTour,
          "user_id":this.helpInfo.user_id
        }

      console.log("submitted form",this.solutions);
      this.opService.sendData(this.solutions);
      // localStorage.setItem('enableTour', 'false');
      // localStorage.setItem('showHelpTour', 'false');
     }


  ngOnDestroy() {

    if (this.opSubscription ) {
      this.opSubscription.unsubscribe();
    }

  }

}
