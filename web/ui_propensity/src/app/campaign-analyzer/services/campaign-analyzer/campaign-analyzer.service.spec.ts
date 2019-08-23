import { TestBed } from '@angular/core/testing';

import { CampaignAnalyzerService } from './campaign-analyzer.service';

describe('CampaignAnalyzerService', () => {
  beforeEach(() => TestBed.configureTestingModule({}));

  it('should be created', () => {
    const service: CampaignAnalyzerService = TestBed.get(CampaignAnalyzerService);
    expect(service).toBeTruthy();
  });
});
