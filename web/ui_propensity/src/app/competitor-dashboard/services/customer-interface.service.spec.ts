import { TestBed } from '@angular/core/testing';

import { CustomerInterfaceService } from './customer-interface.service';

describe('CustomerInterfaceService', () => {
  beforeEach(() => TestBed.configureTestingModule({}));

  it('should be created', () => {
    const service: CustomerInterfaceService = TestBed.get(CustomerInterfaceService);
    expect(service).toBeTruthy();
  });
});
