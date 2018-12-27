import { Component, OnInit, Input, SimpleChanges } from '@angular/core';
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
      this.newData = Object.assign([],this.pptdata)
    }
    
  }
  
  setCheckboxVall(i,valname,valtype){
    console.log('=====>',i,valname,valtype);
    if(this.newData.indexOf(i) != -1){
      this.newData[i] = {name:valname,key:'heatmapData',type:valtype}
    }
    console.log('=====>',this.pptdata);
    console.log('=====>',this.newData);
  }
  sendpptreq() {
    console.log('call');
  }
  
}
