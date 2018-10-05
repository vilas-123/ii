import { Component, OnInit, Input } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
@Component({
  selector: 'app-swotanalysi',
  templateUrl: './swotanalysi.component.html',
  styleUrls: ['./swotanalysi.component.css']
})
export class SWOTAnalysiComponent implements OnInit {
  num = 12;
  SWOTlist: any = [];
  showOverlay:boolean = false;
  @Input() swotData:any;
  keyArr:any[] = [];
  valueArr:any[] = [];
  valueArrsum:any[] = [];
  overlayHead:string= "";
  popupArr:any[] = []
  @Input () showcheckBox: any;
  @Input () checked:any;
  constructor(private common : CommonServiceService) { }

  ngOnInit() {
    this.createswotdat(this.swotData)
  }
  
  createswotdat(object) {
    if(!this.common.isEmpty(object)) {
      for (const key in object) {
        if (key && !this.common.isEmpty(object[key])) {
          if(!(key === "source_link")){
            const element = object[key];
            this.keyArr.push(key);
            this.valueArr.push(object[key]);
          }
        }
      }
      for (let index = 0; index < this.valueArr.length; index++) {
        this.valueArrsum.push(this.valueArr[index][0].summarized);
      }
    }
    
  }

  swotreadMore(tag,type) {
    this.showOverlay = true;
    this.overlayHead = tag.innerHTML;
    for (const key in this.swotData) {
      if (this.swotData.hasOwnProperty(key)) {
        if(key === type){
          this.popupArr = this.swotData[key]
        }
      }
    }
  }
  
  closeLayer(){
    this.overlayHead = "";
    this.showOverlay = false;
    this.popupArr = [];
  }

}
  