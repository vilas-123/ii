import { async, ComponentFixture, TestBed } from '@angular/core/testing';
import { IndustryMessagingComponent } from './industry-messaging.component';

describe('IndustryMessagingComponent', () => {
  let component: IndustryMessagingComponent;
  let fixture: ComponentFixture<IndustryMessagingComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ IndustryMessagingComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(IndustryMessagingComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
