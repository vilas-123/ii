import { Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';

@Component({
  selector: 'app-notfound',
  templateUrl: './notfound.component.html',
  styleUrls: ['./notfound.component.css']
})
export class NotfoundComponent implements OnInit {
  notfound:string;
  errorname:string;
  constructor(private  router: Router) { }

  ngOnInit() {
    this.notfound = '../../../../assets/images/404.png';
    this.errorname = 'Error.Page not found';
  }

  goback(){
    console.log("hhhh");
    this.router.navigate(['/']);
  }

}
