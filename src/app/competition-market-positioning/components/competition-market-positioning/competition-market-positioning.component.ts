import { BreakpointObserver, BreakpointState } from '@angular/cdk/layout';
import { Component, OnInit } from '@angular/core';
import { Subscription } from 'rxjs';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';

interface LinksType{
  name: string,
  path: string,
  displayName: string
}

@Component({
  selector: 'app-competition-market-positioning',
  templateUrl: './competition-market-positioning.component.html',
  styleUrls: ['./competition-market-positioning.component.css']
})

export class CompetitionMarketPositioningComponent implements OnInit {

  showLoader = false;
  filterList = [];
  filters = {'competitor category':['Communication Service Provider', 'Pure Play', 'Big Tech', 'Professional Service Provider/SI']};

  mobileView: boolean = false;
  selectedFilters = {};
  multiSelectFilter: any = [];
  filterType = [];
  fitersObj: any = {};
  filterValueList: any = [];
  getDataSubscription: Subscription;
  showCompanies = true;

  constructor(public breakpointObserver: BreakpointObserver, public common : CommonServiceService) { }

  ngOnInit() {
    this.emptyData();
    this.getData();
    this.breakpointObserver
    .observe(['(min-width: 769px)'])
    .subscribe((state: BreakpointState) => {
      if (state.matches) {
        this.mobileView = false;
      } else {
        this.mobileView = true;
      }
    });
    this.createFilters(this.filters);
  }

  emptyData(){
    // this.showLoader = true;
  }

  getData(){
    var filterData = {
      'filters': this.selectedFilters
    };

    // this.competitorDashboardService.sendRequest(filterData);
    if(this.getDataSubscription){
      this.getDataSubscription.unsubscribe();
    }

    this.emptyData();

    this.filters['Companies'] = ['Volvo', 'Oracle', 'Tata Communications', 'Accenture', 'Light'];
  }

  //create filters
  createFilters(data){
    let filters = [];
    if(!this.common.isEmpty(data)){
      let cnt = 0;
      for(let subrow in data) {
        if((!this.common.isEmpty(data[subrow]) || (!this.common.isEmpty(this.selectedFilters[subrow]))) && subrow != 'theme') {
          filters.push(subrow);
          this.multiSelectFilter.push(this.filterType[subrow]);
        }
      }
    }
    this.filterList = Object.assign([], filters);
    this.fitersObj = Object.assign({}, data);
    for(let i=0; i<this.filterList.length; i++){
      this.filterValueList[i] = (this.selectedFilters.hasOwnProperty(this.filterList[i]) && this.selectedFilters[this.filterList[i]]) ? this.selectedFilters[this.filterList[i]] : "";
    }
  }

}
