import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { WebsiteTrackerComponent } from './website-tracker.component';

describe('WebsiteTrackerComponent', () => {
  let component: WebsiteTrackerComponent;
  let fixture: ComponentFixture<WebsiteTrackerComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ WebsiteTrackerComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(WebsiteTrackerComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
