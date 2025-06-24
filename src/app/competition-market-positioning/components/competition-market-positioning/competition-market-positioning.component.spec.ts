import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { CompetitionMarketPositioningComponent } from './competition-market-positioning.component';

describe('CompetitionMarketPositioningComponent', () => {
  let component: CompetitionMarketPositioningComponent;
  let fixture: ComponentFixture<CompetitionMarketPositioningComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ CompetitionMarketPositioningComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(CompetitionMarketPositioningComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
