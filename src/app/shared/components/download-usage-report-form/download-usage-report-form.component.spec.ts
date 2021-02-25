import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { DownloadUsageReportFormComponent } from './download-usage-report-form.component';

describe('DownloadUsageReportFormComponent', () => {
  let component: DownloadUsageReportFormComponent;
  let fixture: ComponentFixture<DownloadUsageReportFormComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ DownloadUsageReportFormComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(DownloadUsageReportFormComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
