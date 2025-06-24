import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { NewRequestFormDatabaseComponent } from './new-request-database-form.component';

describe('NewRequestFormDatabaseComponent', () => {
  let component: NewRequestFormDatabaseComponent;
  let fixture: ComponentFixture<NewRequestFormDatabaseComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ NewRequestFormDatabaseComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(NewRequestFormDatabaseComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
