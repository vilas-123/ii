import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { LobMessagingComponent } from './lob-messaging.component';

describe('LobMessagingComponent', () => {
  let component: LobMessagingComponent;
  let fixture: ComponentFixture<LobMessagingComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ LobMessagingComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(LobMessagingComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
