import { Component, OnInit, ViewEncapsulation, Inject } from '@angular/core';
import { DOCUMENT } from '@angular/platform-browser';
import { ActivatedRoute } from '@angular/router';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';

@Component({
  selector: 'app-tabs',
  templateUrl: './tabs.component.html',
  styleUrls: ['./tabs.component.css']
})
export class TabsComponent implements OnInit {

  links = [
    {name:'Home',path:''},
    {name:'Account Engagement', path:'account-engagement'}, 
    {name:'Account Overview', path: 'account-overview'},
    {name:'Business Perspective', path:'business-perspective'},
    {name:'IT Perspective', path:'it-perspective'},
    {name:'Customer Intent', path:'customer-intent'},
    {name:'Potential Opportunities', path:'potential-opportunities'},
    {name:'Contacts', path:'contacts'}
  ];
  activeLink = this.links[0];

  constructor(@Inject(DOCUMENT) private _document, private route: ActivatedRoute, private common: CommonServiceService) { 

  }

  ngOnInit() {
    let currentPath = this.route.snapshot.url;
    // console.log("current path...... ",currentPath[0].path);
    this._document.body.classList.add('bodybg-color');
    console.log("account id ",this.common.accountId);
  }

  ngOnDestroy() {
    // remove the class form body tag
    this._document.body.classList.remove('bodybg-color');
  }

}
