import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { CustomerReferencesComponent } from './customer-references.component';

describe('CustomerReferencesComponent', () => {
  let component: CustomerReferencesComponent;
  let fixture: ComponentFixture<CustomerReferencesComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ CustomerReferencesComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(CustomerReferencesComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
