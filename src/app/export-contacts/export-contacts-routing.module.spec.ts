import { ExportContactsRoutingModule } from './export-contacts-routing.module';

describe('ExportContactsRoutingModule', () => {
  let exportContactsRoutingModule: ExportContactsRoutingModule;

  beforeEach(() => {
    exportContactsRoutingModule = new ExportContactsRoutingModule();
  });

  it('should create an instance', () => {
    expect(exportContactsRoutingModule).toBeTruthy();
  });
});
