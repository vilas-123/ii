import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { BusinessImpactsComponent } from './business-impacts.component';

describe('BusinessImpactsComponent', () => {
  let component: BusinessImpactsComponent;
  let fixture: ComponentFixture<BusinessImpactsComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ BusinessImpactsComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(BusinessImpactsComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
