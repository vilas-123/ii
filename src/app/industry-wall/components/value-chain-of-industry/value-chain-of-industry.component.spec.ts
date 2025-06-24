import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { ValueChainOfIndustryComponent } from './value-chain-of-industry.component';

describe('ValueChainOfIndustryComponent', () => {
  let component: ValueChainOfIndustryComponent;
  let fixture: ComponentFixture<ValueChainOfIndustryComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ ValueChainOfIndustryComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(ValueChainOfIndustryComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
