import { TestBed } from '@angular/core/testing';

import { CompetitorDashboardService } from './competitor-dashboard.service';

describe('CompetitorDashboardService', () => {
  beforeEach(() => TestBed.configureTestingModule({}));

  it('should be created', () => {
    const service: CompetitorDashboardService = TestBed.get(CompetitorDashboardService);
    expect(service).toBeTruthy();
  });
});
