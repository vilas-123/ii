import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { PropensityHomeComponent } from './propensity-home.component';

describe('PropensityHomeComponent', () => {
  let component: PropensityHomeComponent;
  let fixture: ComponentFixture<PropensityHomeComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ PropensityHomeComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(PropensityHomeComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
