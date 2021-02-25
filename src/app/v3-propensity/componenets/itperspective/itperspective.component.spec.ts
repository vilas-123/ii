import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { ITPerspectiveComponent } from './itperspective.component';

describe('ITPerspectiveComponent', () => {
  let component: ITPerspectiveComponent;
  let fixture: ComponentFixture<ITPerspectiveComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ ITPerspectiveComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(ITPerspectiveComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
