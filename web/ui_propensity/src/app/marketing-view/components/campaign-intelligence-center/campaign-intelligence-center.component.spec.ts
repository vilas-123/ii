import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { CampaignIntelligenceCenterComponent } from './campaign-intelligence-center.component';

describe('CampaignIntelligenceCenterComponent', () => {
  let component: CampaignIntelligenceCenterComponent;
  let fixture: ComponentFixture<CampaignIntelligenceCenterComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ CampaignIntelligenceCenterComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(CampaignIntelligenceCenterComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
