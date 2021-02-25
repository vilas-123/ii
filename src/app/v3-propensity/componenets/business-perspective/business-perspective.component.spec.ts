import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { BusinessPerspectiveComponent } from './business-perspective.component';

describe('BusinessPerspectiveComponent', () => {
  let component: BusinessPerspectiveComponent;
  let fixture: ComponentFixture<BusinessPerspectiveComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ BusinessPerspectiveComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(BusinessPerspectiveComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
