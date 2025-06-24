import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { UploadglobaldataComponent } from './uploadglobaldata.component';

describe('UploadglobaldataComponent', () => {
  let component: UploadglobaldataComponent;
  let fixture: ComponentFixture<UploadglobaldataComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ UploadglobaldataComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(UploadglobaldataComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
