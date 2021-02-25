import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { PropensityChartComponent } from './propensity-chart.component';

describe('PropensityChartComponent', () => {
  let component: PropensityChartComponent;
  let fixture: ComponentFixture<PropensityChartComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ PropensityChartComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(PropensityChartComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
