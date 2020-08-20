import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { ITInitiativesComponent } from './itinitiatives.component';

describe('ITInitiativesComponent', () => {
  let component: ITInitiativesComponent;
  let fixture: ComponentFixture<ITInitiativesComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ ITInitiativesComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(ITInitiativesComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
