import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { CustomerIntentComponent } from './customer-intent.component';

describe('CustomerIntentComponent', () => {
  let component: CustomerIntentComponent;
  let fixture: ComponentFixture<CustomerIntentComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ CustomerIntentComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(CustomerIntentComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
