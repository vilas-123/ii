import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { ProductPropensityGridComponent } from './product-propensity-grid.component';

describe('ProductPropensityGridComponent', () => {
  let component: ProductPropensityGridComponent;
  let fixture: ComponentFixture<ProductPropensityGridComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ ProductPropensityGridComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(ProductPropensityGridComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
