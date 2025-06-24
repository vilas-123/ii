import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { ComSocialListeningG50Component } from './com-social-listening-g50.component';

describe('ComSocialListeningG50Component', () => {
  let component: ComSocialListeningG50Component;
  let fixture: ComponentFixture<ComSocialListeningG50Component>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ ComSocialListeningG50Component ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(ComSocialListeningG50Component);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
