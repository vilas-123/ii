import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { CompetitorDashboardComponent } from './competitor-dashboard.component';

describe('CompetitorDashboardComponent', () => {
  let component: CompetitorDashboardComponent;
  let fixture: ComponentFixture<CompetitorDashboardComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ CompetitorDashboardComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(CompetitorDashboardComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
