import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { SocialListeningG50Component } from './social-listening-g50.component';

describe('SocialListeningG50Component', () => {
  let component: SocialListeningG50Component;
  let fixture: ComponentFixture<SocialListeningG50Component>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ SocialListeningG50Component ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(SocialListeningG50Component);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
