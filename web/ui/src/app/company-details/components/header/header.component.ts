import { Component, OnInit } from '@angular/core';
import { Router, ActivatedRoute ,NavigationEnd} from '@angular/router';

@Component({
  selector: 'app-header',
  templateUrl: './header.component.html',
  styleUrls: ['./header.component.css']
})
export class HeaderComponent implements OnInit {

  logo_path:string;
  userName:string;
  location:string;

  constructor(private  router: Router,private _routerAct: ActivatedRoute) {
   }

  ngOnInit() {
    this.logo_path = "../assets/images/asmi-logo.png";
    this.userName = "A";  
    this.router.events.subscribe(events => {if (events instanceof NavigationEnd) { this.location = events.url; }});
  }

}
 