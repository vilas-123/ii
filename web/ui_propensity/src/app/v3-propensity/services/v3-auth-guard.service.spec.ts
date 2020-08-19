import { TestBed } from '@angular/core/testing';

import { V3AuthGuardService } from './v3-auth-guard.service';

describe('V3AuthGuardService', () => {
  beforeEach(() => TestBed.configureTestingModule({}));

  it('should be created', () => {
    const service: V3AuthGuardService = TestBed.get(V3AuthGuardService);
    expect(service).toBeTruthy();
  });
});
