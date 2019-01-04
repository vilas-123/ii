import { Component, OnInit, Input, SimpleChanges, Output, EventEmitter } from '@angular/core';
import { CommonServiceService } from '../../services/common/common-service.service';
import { OpportunitiesService } from '../../services/opportunities-service/opportunities.service';
import { Router, ActivatedRoute } from '@angular/router';
import { Subscription } from 'rxjs';
  
@Component({
  selector: 'app-generate-ppt',
  templateUrl: './generate-ppt.component.html',
  styleUrls: ['./generate-ppt.component.css']
})
export class GeneratePPTComponent implements OnInit {
  winHT: number;
  winWT: number;
  headerHt: number;
  resultHT: number;
  headSpace: number;
  @Output() closeVall = new EventEmitter();
  @Input() pptResData;
  pptdata:any = [];
  newdata:any = [];
  setType:any = [];
  accountId:any;
  pptPath: null;
  arrLenghtEqul:boolean = true;
  pptsub:Subscription;
  showLoader: boolean = false;
  newpptPath: any;
  showDownloadMsg: boolean = false;
  SaveType:boolean = true

  constructor(private common : CommonServiceService,
              private opService : OpportunitiesService) { }

  ngOnInit() {
    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;

    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }

    if(!this.common.isEmpty(this.pptResData.response)){
      // console.log('if------------>',this.pptResData);

      if(!this.common.isEmpty(this.pptResData.flag)){
        this.pptPath = this.pptResData.response.path;
        if(this.pptResData.flag === 'Partial'){
          this.pptdata = this.pptResData.response.tabs_present;
        }else{
          this.pptdata = this.opService.getpptDataList();
          if(this.pptdata.length == 0){
            this.SaveType=true;
          }else{
            this.SaveType=false;
          }
          this.pptPath = null;
        }
      }
    }else{
      // console.log('else------------>',this.pptResData);
      this.pptPath = null;
      this.pptdata = this.opService.getpptDataList();
      this.SaveType=false;
      // console.log('this.pptdata',this.pptdata)
      this.newdata = [];
    }


    for (let i = 0; i < this.pptdata.length; i++) {
      this.setType.push('select_'+i);
      this.newdata.push({name:this.pptdata[i],type: true})
    }

    this.accountId = this.opService.getAcId();
  }
 
  ngOnChanges(changes: SimpleChanges) {
    // console.log('pptResData',this.pptResData);
    
  }
  
  setCheckboxVall(i,vall){
    if(this.pptdata.indexOf(this.pptdata[i]) !== -1){
      // console.log('call')
      this.newdata[i] = {name:this.pptdata[i],type: vall}
    }
    let selected = [];
    for (let j = 0; j < this.newdata.length; j++) {
      if(this.newdata[j].type){
        selected.push(this.newdata[j].name)
      }
    } 

    if(this.newdata.length == selected.length){
      this.arrLenghtEqul = true;
    }else{
      this.arrLenghtEqul = false;
    }

    if(selected.length == 0){
      this.SaveType=true;
    }else{
      this.SaveType = false;
    }

    if(this.pptsub) {
      this.pptsub.unsubscribe();
    }

  }

  sendpptreq() {
    let selected = [];
    for (let j = 0; j < this.newdata.length; j++) {
      if(this.newdata[j].type){
        selected.push(this.newdata[j].name)
      }
    }
    let dataToSend = {
      accountId: this.accountId,
      filePath: this.pptPath,
      selectedTab: selected,
    }
    this.opService.sendpptData(dataToSend);

    if(this.pptsub) {
      this.pptsub.unsubscribe();
    }

    this.showLoader = true;
    this.pptsub = this.opService.getpptPath().subscribe((data) => {
      this.showLoader = false;
      this.showDownloadMsg = true;
      this.newpptPath = data['path'];
    })

  }
  
  closeppt() {
    this.closeVall.emit(false);
  }

}
