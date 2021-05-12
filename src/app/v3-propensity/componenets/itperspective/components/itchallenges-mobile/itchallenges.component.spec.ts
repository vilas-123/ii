import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { ITChallengesMobileComponent } from './itchallenges.component';

describe('ITChallengesMobileComponent', () => {
  let component: ITChallengesMobileComponent;
  let fixture: ComponentFixture<ITChallengesMobileComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ ITChallengesMobileComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(ITChallengesMobileComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
