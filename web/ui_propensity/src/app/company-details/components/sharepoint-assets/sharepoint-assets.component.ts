import { Component, OnChanges, Input } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';

@Component({
  selector: 'app-sharepoint-assets',
  templateUrl: './sharepoint-assets.component.html',
  styleUrls: ['./sharepoint-assets.component.css']
})
export class SharepointAssetsComponent implements OnChanges {

  @Input() sharePointData: any;
  @Input () showcheckBox: any;
  @Input () checked:any;
  sharePoints = <any>[];

  constructor(private common: CommonServiceService) { }

  ngOnChanges(){
    if(this.sharePointData){
      this.sharePoints = [];
      this.sharePointData.forEach(element =>{
        let obj = {};
        obj['label'] = element[0];
        obj['url'] = element[2];
        this.sharePoints.push(obj);
      })
    }
  }

}
