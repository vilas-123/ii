import { TestBed } from '@angular/core/testing';

import { WebsiteTrackerService } from './website-tracker.service';

describe('WebsiteTrackerService', () => {
  beforeEach(() => TestBed.configureTestingModule({}));

  it('should be created', () => {
    const service: WebsiteTrackerService = TestBed.get(WebsiteTrackerService);
    expect(service).toBeTruthy();
  });
});
