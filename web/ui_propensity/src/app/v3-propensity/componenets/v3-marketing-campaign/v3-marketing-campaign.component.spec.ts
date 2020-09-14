import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { V3MarketingCampaignComponent } from './v3-marketing-campaign.component';

describe('V3MarketingCampaignComponent', () => {
  let component: V3MarketingCampaignComponent;
  let fixture: ComponentFixture<V3MarketingCampaignComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ V3MarketingCampaignComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(V3MarketingCampaignComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
