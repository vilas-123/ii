import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { AccountEngagementComponent } from './account-engagement.component';

describe('AccountEngagementComponent', () => {
  let component: AccountEngagementComponent;
  let fixture: ComponentFixture<AccountEngagementComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ AccountEngagementComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(AccountEngagementComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
