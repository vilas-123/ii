import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { ProductPropensityGridMobileComponent } from './product-propensity-grid.component';

describe('ProductPropensityGridMobileComponent', () => {
  let component: ProductPropensityGridMobileComponent;
  let fixture: ComponentFixture<ProductPropensityGridMobileComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ ProductPropensityGridMobileComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(ProductPropensityGridMobileComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
