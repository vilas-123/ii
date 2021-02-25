import { TestBed } from '@angular/core/testing';

import { CompetitorAnalysisService } from './competitor-analysis.service';

describe('CompetitorAnalysisService', () => {
  beforeEach(() => TestBed.configureTestingModule({}));

  it('should be created', () => {
    const service: CompetitorAnalysisService = TestBed.get(CompetitorAnalysisService);
    expect(service).toBeTruthy();
  });
});
