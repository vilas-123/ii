import { Component, OnInit, Input } from '@angular/core';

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
  constructor() { }

  ngOnInit() {
    this.createswotdat(this.swotData)
  }
  
  createswotdat(object) {
    for (const key in object) {
      if (object.hasOwnProperty(key)) {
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
  