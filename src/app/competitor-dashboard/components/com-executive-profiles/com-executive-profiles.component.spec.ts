import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { ComExecutiveProfilesComponent } from './com-executive-profiles.component';

describe('ComExecutiveProfilesComponent', () => {
  let component: ComExecutiveProfilesComponent;
  let fixture: ComponentFixture<ComExecutiveProfilesComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ ComExecutiveProfilesComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(ComExecutiveProfilesComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
