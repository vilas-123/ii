import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { VendorLandscapeComponent } from './vendor-landscape.component';

describe('VendorLandscapeComponent', () => {
  let component: VendorLandscapeComponent;
  let fixture: ComponentFixture<VendorLandscapeComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ VendorLandscapeComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(VendorLandscapeComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
