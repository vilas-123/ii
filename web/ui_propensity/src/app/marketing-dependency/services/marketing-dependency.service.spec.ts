import { TestBed } from '@angular/core/testing';

import { MarketingDependencyService } from './marketing-dependency.service';

describe('MarketingDependencyService', () => {
  beforeEach(() => TestBed.configureTestingModule({}));

  it('should be created', () => {
    const service: MarketingDependencyService = TestBed.get(MarketingDependencyService);
    expect(service).toBeTruthy();
  });
});
