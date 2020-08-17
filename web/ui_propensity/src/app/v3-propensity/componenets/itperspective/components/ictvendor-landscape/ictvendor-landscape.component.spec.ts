import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { ICTVendorLandscapeComponent } from './ictvendor-landscape.component';

describe('ICTVendorLandscapeComponent', () => {
  let component: ICTVendorLandscapeComponent;
  let fixture: ComponentFixture<ICTVendorLandscapeComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ ICTVendorLandscapeComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(ICTVendorLandscapeComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
