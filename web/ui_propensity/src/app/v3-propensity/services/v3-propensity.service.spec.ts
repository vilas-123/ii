import { TestBed } from '@angular/core/testing';

import { V3PropensityService } from './v3-propensity.service';

describe('V3PropensityService', () => {
  beforeEach(() => TestBed.configureTestingModule({}));

  it('should be created', () => {
    const service: V3PropensityService = TestBed.get(V3PropensityService);
    expect(service).toBeTruthy();
  });
});
