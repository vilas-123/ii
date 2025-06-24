import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { CXOMappingComponent } from './cxo-mapping.component';

describe('CXOMappingComponent', () => {
  let component: CXOMappingComponent;
  let fixture: ComponentFixture<CXOMappingComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ CXOMappingComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(CXOMappingComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
