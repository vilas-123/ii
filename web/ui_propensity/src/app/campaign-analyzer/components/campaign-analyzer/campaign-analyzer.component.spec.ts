import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { CampaignAnalyzerComponent } from './campaign-analyzer.component';

describe('CampaignAnalyzerComponent', () => {
  let component: CampaignAnalyzerComponent;
  let fixture: ComponentFixture<CampaignAnalyzerComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ CampaignAnalyzerComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(CampaignAnalyzerComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
