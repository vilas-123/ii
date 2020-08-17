import { Component, OnInit, ViewEncapsulation, Inject } from '@angular/core';
import { DOCUMENT } from '@angular/platform-browser';
import { ActivatedRoute, Router } from '@angular/router';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { stringify } from '@angular/core/src/util';

interface LinksType{
  name: string,
  path: string
}

@Component({
  selector: 'app-tabs',
  templateUrl: './tabs.component.html',
  styleUrls: ['./tabs.component.css']
})

export class TabsComponent implements OnInit {

  links: LinksType[] = [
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

  constructor(@Inject(DOCUMENT) private _document, private router: Router, private common: CommonServiceService) { 

  }

  ngOnInit() {

    // if(!this.common.accountId){
    //   console.log("IN NGONINT ACCOUNT EMPY CONDION");
    //   this.router.navigate(['']);
    // }
    this._document.body.classList.add('bodybg-color');
    let currentPath = this.router.url;
    let pathArr = currentPath.split("/");
    if (pathArr[2]){
      this.activeLink = this.links.find((res: LinksType)=> res.path == pathArr[2]);
    }
  
  }

  ngOnDestroy() {
    // remove the class form body tag
    this._document.body.classList.remove('bodybg-color');
  }

}
