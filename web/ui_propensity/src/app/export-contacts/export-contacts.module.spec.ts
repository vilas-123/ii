import { ExportContactsModule } from './export-contacts.module';

describe('ExportContactsModule', () => {
  let exportContactsModule: ExportContactsModule;

  beforeEach(() => {
    exportContactsModule = new ExportContactsModule();
  });

  it('should create an instance', () => {
    expect(exportContactsModule).toBeTruthy();
  });
});
