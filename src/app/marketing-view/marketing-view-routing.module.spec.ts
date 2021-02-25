import { MarketingViewRoutingModule } from './marketing-view-routing.module';

describe('MarketingViewRoutingModule', () => {
  let marketingViewRoutingModule: MarketingViewRoutingModule;

  beforeEach(() => {
    marketingViewRoutingModule = new MarketingViewRoutingModule();
  });

  it('should create an instance', () => {
    expect(marketingViewRoutingModule).toBeTruthy();
  });
});
