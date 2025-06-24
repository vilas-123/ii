import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { MarketPositioningHighlightsComponent } from './market-positioning-highlights.component';

describe('MarketPositioningHighlightsComponent', () => {
  let component: MarketPositioningHighlightsComponent;
  let fixture: ComponentFixture<MarketPositioningHighlightsComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ MarketPositioningHighlightsComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(MarketPositioningHighlightsComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
