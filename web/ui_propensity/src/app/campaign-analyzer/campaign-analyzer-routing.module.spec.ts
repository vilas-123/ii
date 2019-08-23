import { CampaignAnalyzerRoutingModule } from './campaign-analyzer-routing.module';

describe('CampaignAnalyzerRoutingModule', () => {
  let campaignAnalyzerRoutingModule: CampaignAnalyzerRoutingModule;

  beforeEach(() => {
    campaignAnalyzerRoutingModule = new CampaignAnalyzerRoutingModule();
  });

  it('should create an instance', () => {
    expect(campaignAnalyzerRoutingModule).toBeTruthy();
  });
});
