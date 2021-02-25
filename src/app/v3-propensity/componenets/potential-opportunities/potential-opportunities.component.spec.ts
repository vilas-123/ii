import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { PotentialOpportunitiesComponent } from './potential-opportunities.component';

describe('PotentialOpportunitiesComponent', () => {
  let component: PotentialOpportunitiesComponent;
  let fixture: ComponentFixture<PotentialOpportunitiesComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ PotentialOpportunitiesComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(PotentialOpportunitiesComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
