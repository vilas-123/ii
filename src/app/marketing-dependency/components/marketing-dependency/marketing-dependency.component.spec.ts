import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { MarketingDependencyComponent } from './marketing-dependency.component';

describe('MarketingDependencyComponent', () => {
  let component: MarketingDependencyComponent;
  let fixture: ComponentFixture<MarketingDependencyComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ MarketingDependencyComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(MarketingDependencyComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
