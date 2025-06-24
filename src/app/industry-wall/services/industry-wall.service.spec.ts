import { TestBed } from '@angular/core/testing';

import { IndustryWallService } from './industry-wall.service';

describe('IndustryWallService', () => {
  beforeEach(() => TestBed.configureTestingModule({}));

  it('should be created', () => {
    const service: IndustryWallService = TestBed.get(IndustryWallService);
    expect(service).toBeTruthy();
  });
});
