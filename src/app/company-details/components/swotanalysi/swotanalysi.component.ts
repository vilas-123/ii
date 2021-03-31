import { Component, OnInit, Input, SimpleChanges } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
@Component({
  selector: 'app-swotanalysi',
  templateUrl: './swotanalysi.component.html',
  styleUrls: ['./swotanalysi.component.css']
})
export class SWOTAnalysiComponent implements OnInit {
  num = 12;
  step =1;
  SWOTlist: any = [];
  @Input() swotData:any;
  DataArrr:any[] = [];

  constructor(private common : CommonServiceService) { }

  ngOnInit() {

  }
  ngOnChanges(changes: SimpleChanges){
    this.DataArrr= [];
    if (!this.common.isEmpty(this.swotData)) {
      this.createswotdat(this.swotData);
      console.log('swotData====>',this.swotData)
    }
  }
  showTab(i){
    console.log(i)
    this.step = i;
  }
  createswotdat(object) {
    if(!this.common.isEmpty(object)) {
      for (const key in object) {
        if (key && !this.common.isEmpty(object[key])) {
          if(!(key === "source_link")){
            this.DataArrr.push({'key':key,'value':object[key]})
          }
        }
      }
    }
    // console.log('DataArrr===>',this.DataArrr);
  }

}
