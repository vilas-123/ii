import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { UploadAsmiDataComponent } from './upload-asmi-data.component';

describe('UploadAsmiDataComponent', () => {
  let component: UploadAsmiDataComponent;
  let fixture: ComponentFixture<UploadAsmiDataComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ UploadAsmiDataComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(UploadAsmiDataComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
