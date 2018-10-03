import { Component, OnInit, Input } from '@angular/core';
import { map } from 'rxjs/operators';

@Component({
  selector: 'app-news',
  templateUrl: './news.component.html',
  styleUrls: ['./news.component.css']
})
export class NewsComponent implements OnInit {
  @Input() newsData:any; 
  KeyArr:any = [];
  ValueArr:any = [];
  constructor() { }
  ngOnInit() {
    this.createNewsArr(this.newsData);
  }
  
  createNewsArr(data){
    for (const key in data) {
      if (data.hasOwnProperty(key)) {
        this.KeyArr.push(key);
        this.ValueArr.push(data[key]);
      }
    }
  }
 
} 
     