import { MarketingDependencyRoutingModule } from './marketing-dependency-routing.module';

describe('MarketingDependencyRoutingModule', () => {
  let marketingDependencyRoutingModule: MarketingDependencyRoutingModule;

  beforeEach(() => {
    marketingDependencyRoutingModule = new MarketingDependencyRoutingModule();
  });

  it('should create an instance', () => {
    expect(marketingDependencyRoutingModule).toBeTruthy();
  });
});
