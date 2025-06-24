import { Component, Input, OnInit } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';

@Component({
  selector: 'app-industry-recommendation',
  templateUrl: './recommendation.component.html',
  styleUrls: ['./recommendation.component.css']
})
export class RecommendationComponent implements OnInit {

  @Input() recommendationData;

  constructor(public common: CommonServiceService) { }

  ngOnInit() {
  }

}
