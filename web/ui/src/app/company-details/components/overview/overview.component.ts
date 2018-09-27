import { Component, OnInit, Input } from '@angular/core';

@Component({
  selector: 'app-overview',
  templateUrl: './overview.component.html'
})
export class OverviewComponent implements OnInit {
  @Input() overviewData: any;
  templist: any = [];
  list: any = [];
  // overviewDatas:any;

  constructor() {
  }

  ngOnInit() {
    // this.overviewDatas = [this.overView];
    // console.log("overview",this.overView);
    // this.apidata.getoverviewdata().subscribe(
    //   (data) => {
    //       this.overviewDatas = [data];
    //       console.log(data['company_data']['overview']['subsidiary'][''])
    //       // for (let i = 0; i < this.overviewDatas.length; i++) {
    //       //   // tslint:disable-next-line:prefer-const
    //       //   let temp = this.overviewDatas[i].company_data.overview.subsidiary.children;
    //       //   for (let j = 0; j < temp.length; j++) {
    //       //     this.templist.push(temp[j]);
    //       //   }
    //       // }
    //       this.list = this.templist;
    //       },
    //       error => console.log(error),
    //       () => console.log('Done')
    // );
  }

}
