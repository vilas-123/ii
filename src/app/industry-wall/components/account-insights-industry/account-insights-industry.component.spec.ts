import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { AccountInsightsIndustryComponent } from './account-insights-industry.component';

describe('AccountInsightsIndustryComponent', () => {
  let component: AccountInsightsIndustryComponent;
  let fixture: ComponentFixture<AccountInsightsIndustryComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ AccountInsightsIndustryComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(AccountInsightsIndustryComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
