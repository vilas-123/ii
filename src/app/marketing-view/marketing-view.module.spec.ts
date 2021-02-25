import { MarketingViewModule } from './marketing-view.module';

describe('MarketingViewModule', () => {
  let marketingViewModule: MarketingViewModule;

  beforeEach(() => {
    marketingViewModule = new MarketingViewModule();
  });

  it('should create an instance', () => {
    expect(marketingViewModule).toBeTruthy();
  });
});
