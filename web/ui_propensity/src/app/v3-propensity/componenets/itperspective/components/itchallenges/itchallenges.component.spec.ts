import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { ITChallengesComponent } from './itchallenges.component';

describe('ITChallengesComponent', () => {
  let component: ITChallengesComponent;
  let fixture: ComponentFixture<ITChallengesComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ ITChallengesComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(ITChallengesComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
