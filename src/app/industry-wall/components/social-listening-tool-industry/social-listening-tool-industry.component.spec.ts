import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { SocialListeningToolIndustryComponent } from './social-listening-tool-industry.component';

describe('SocialListeningToolIndustryComponent', () => {
  let component: SocialListeningToolIndustryComponent;
  let fixture: ComponentFixture<SocialListeningToolIndustryComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ SocialListeningToolIndustryComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(SocialListeningToolIndustryComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
