import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { V3NoDataFoundMsgComponent } from './v3-no-data-found-msg.component';

describe('V3NoDataFoundMsgComponent', () => {
  let component: V3NoDataFoundMsgComponent;
  let fixture: ComponentFixture<V3NoDataFoundMsgComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ V3NoDataFoundMsgComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(V3NoDataFoundMsgComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
