import { TestBed } from '@angular/core/testing';

import { ExportContactsService } from './export-contacts.service';

describe('ExportContactsService', () => {
  beforeEach(() => TestBed.configureTestingModule({}));

  it('should be created', () => {
    const service: ExportContactsService = TestBed.get(ExportContactsService);
    expect(service).toBeTruthy();
  });
});
