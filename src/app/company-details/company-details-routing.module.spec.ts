import { CompanyDetailsRoutingModule } from './company-details-routing.module';

describe('CompanyDetailsRoutingModule', () => {
  let companyDetailsRoutingModule: CompanyDetailsRoutingModule;

  beforeEach(() => {
    companyDetailsRoutingModule = new CompanyDetailsRoutingModule();
  });

  it('should create an instance', () => {
    expect(companyDetailsRoutingModule).toBeTruthy();
  });
});
