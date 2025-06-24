import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { ComSocialCompanyDetailsComponent } from './com-social-company-details.component';

describe('ComSocialCompanyDetailsComponent', () => {
  let component: ComSocialCompanyDetailsComponent;
  let fixture: ComponentFixture<ComSocialCompanyDetailsComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ ComSocialCompanyDetailsComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(ComSocialCompanyDetailsComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
