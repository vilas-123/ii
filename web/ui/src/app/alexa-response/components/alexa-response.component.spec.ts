import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { AlexaResponseComponent } from './alexa-response.component';

describe('AlexaResponseComponent', () => {
  let component: AlexaResponseComponent;
  let fixture: ComponentFixture<AlexaResponseComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ AlexaResponseComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(AlexaResponseComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
