import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { IndustryWallLandingComponent } from './industry-wall-landing.component';

describe('IndustryWallLandingComponent', () => {
  let component: IndustryWallLandingComponent;
  let fixture: ComponentFixture<IndustryWallLandingComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ IndustryWallLandingComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(IndustryWallLandingComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
