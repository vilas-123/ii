import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { AccountEngagementsComponent } from './account-engagements.component';

describe('AccountEngagementsComponent', () => {
  let component: AccountEngagementsComponent;
  let fixture: ComponentFixture<AccountEngagementsComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ AccountEngagementsComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(AccountEngagementsComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
