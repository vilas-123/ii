import { MarketingDependencyModule } from './marketing-dependency.module';

describe('MarketingDependencyModule', () => {
  let marketingDependencyModule: MarketingDependencyModule;

  beforeEach(() => {
    marketingDependencyModule = new MarketingDependencyModule();
  });

  it('should create an instance', () => {
    expect(marketingDependencyModule).toBeTruthy();
  });
});
