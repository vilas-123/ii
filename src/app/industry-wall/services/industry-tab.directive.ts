import { Directive, ViewContainerRef } from '@angular/core';

@Directive({
  selector: '[industry-active-tab]'
})
export class IndustryTabDirective {

  constructor(public viewContainerRef: ViewContainerRef) { }

}
