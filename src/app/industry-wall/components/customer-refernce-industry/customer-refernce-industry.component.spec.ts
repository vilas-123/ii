import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { CustomerRefernceIndustryComponent } from './customer-refernce-industry.component';

describe('CustomerRefernceIndustryComponent', () => {
  let component: CustomerRefernceIndustryComponent;
  let fixture: ComponentFixture<CustomerRefernceIndustryComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ CustomerRefernceIndustryComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(CustomerRefernceIndustryComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
