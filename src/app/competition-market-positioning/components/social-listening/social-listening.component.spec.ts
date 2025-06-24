import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { SocialListeningComponent } from './social-listening.component';

describe('SocialListeningComponent', () => {
  let component: SocialListeningComponent;
  let fixture: ComponentFixture<SocialListeningComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ SocialListeningComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(SocialListeningComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
