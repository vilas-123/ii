import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { WebTrackingComponent } from './web-tracking.component';

describe('WebTrackingComponent', () => {
  let component: WebTrackingComponent;
  let fixture: ComponentFixture<WebTrackingComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ WebTrackingComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(WebTrackingComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
