import { Component, OnInit, Input } from '@angular/core';

@Component({
  selector: 'app-relationship',
  templateUrl: './relationship.component.html'
})
export class RelationshipComponent implements OnInit {

  @Input() relationshipDataTable;
  constructor() { }

  ngOnInit() {
  }

}
