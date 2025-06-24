import { TestBed } from '@angular/core/testing';

import { CompetitorNameService } from './competitor-name.service';

describe('CompetitorNameService', () => {
  beforeEach(() => TestBed.configureTestingModule({}));

  it('should be created', () => {
    const service: CompetitorNameService = TestBed.get(CompetitorNameService);
    expect(service).toBeTruthy();
  });
});
