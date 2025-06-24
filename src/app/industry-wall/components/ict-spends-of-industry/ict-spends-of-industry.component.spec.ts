import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { IctSpendsOfIndustryComponent } from './ict-spends-of-industry.component';

describe('IctSpendsOfIndustryComponent', () => {
  let component: IctSpendsOfIndustryComponent;
  let fixture: ComponentFixture<IctSpendsOfIndustryComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ IctSpendsOfIndustryComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(IctSpendsOfIndustryComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
