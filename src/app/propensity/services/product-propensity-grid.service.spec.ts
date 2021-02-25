import { TestBed } from '@angular/core/testing';

import { ProductPropensityGridService } from './product-propensity-grid.service';

describe('ProductPropensityGridService', () => {
  beforeEach(() => TestBed.configureTestingModule({}));

  it('should be created', () => {
    const service: ProductPropensityGridService = TestBed.get(ProductPropensityGridService);
    expect(service).toBeTruthy();
  });
});
