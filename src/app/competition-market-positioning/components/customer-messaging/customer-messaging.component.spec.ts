import { async, ComponentFixture, TestBed } from '@angular/core/testing';
import { CustomerMessagingComponent } from './customer-messaging.component';

describe('CustomerMessagingComponent', () => {
  let component: CustomerMessagingComponent;
  let fixture: ComponentFixture<CustomerMessagingComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ CustomerMessagingComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(CustomerMessagingComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
