import { Component, OnInit } from '@angular/core';

@Component({
  selector: 'app-tabs',
  templateUrl: './tabs.component.html',
  styleUrls: ['./tabs.component.css']
})
export class TabsComponent implements OnInit {

  links = [
    {name:'Home',path:'home'},
    {name:'Account Engagement', path:'account-engagement'}, 
    {name:'Account Overview', path: 'account-overview'},
    {name:'Business Perspective', path:'business-perspective'},
    {name:'IT Perspective', path:'it-perspective'},
    {name:'Customer Intent', path:'customer-intent'},
    {name:'Potential Opportunities', path:'potential-opportunities'},
    {name:'Contacts', path:'contacts'}
  ];
  activeLink = this.links[0];
  
  constructor() { }

  ngOnInit() {
  }

}
