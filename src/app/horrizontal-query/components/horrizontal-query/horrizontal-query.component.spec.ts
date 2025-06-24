import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { HorrizontalQueryComponent } from './horrizontal-query.component';

describe('HorrizontalQueryComponent', () => {
  let component: HorrizontalQueryComponent;
  let fixture: ComponentFixture<HorrizontalQueryComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ HorrizontalQueryComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(HorrizontalQueryComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
