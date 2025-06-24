import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { FunnelAnalysisComponent } from './funnel-analysis.component';

describe('FunnelAnalysisComponent', () => {
  let component: FunnelAnalysisComponent;
  let fixture: ComponentFixture<FunnelAnalysisComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ FunnelAnalysisComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(FunnelAnalysisComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
