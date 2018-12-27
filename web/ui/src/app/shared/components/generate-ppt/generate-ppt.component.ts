import { Component, OnInit, Input, SimpleChanges, Output, EventEmitter } from '@angular/core';
import { CommonServiceService } from '../../services/common/common-service.service';

@Component({
  selector: 'app-generate-ppt',
  templateUrl: './generate-ppt.component.html',
  styleUrls: ['./generate-ppt.component.css']
})
export class GeneratePPTComponent implements OnInit {
  @Input() pptdata;
  newData: any;
  winHT: number;
  winWT: number;
  headerHt: number;
  resultHT: number;
  headSpace: number;
  @Output() closeVall = new EventEmitter();
    
  constructor(private common : CommonServiceService) { }

  ngOnInit() {
    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }
  }
 
  ngOnChanges(changes: SimpleChanges) {
    if(!this.common.isEmpty(this.pptdata)){
      console.log('=====>pptdata',this.pptdata);
      this.newData = this.pptdata
      console.log('=====>newData',this.newData);
    }
   
  }
  
  setCheckboxVall(i,valname,valtype){
    console.log('=====>',i,valname,valtype);
    // if(this.newData.indexOf(i) !== -1){
      // this.newData[i] = {name:valname,key:'heatmapData',type:valtype}
      console.log('=====> call',this.newData[i])
    // }
    console.log('=====>pptdata',this.pptdata);
    console.log('=====>newData',this.newData);
  }

  sendpptreq() {
    console.log('call');
  }
  
  closeppt() {
    this.closeVall.emit(false);
  }

}
