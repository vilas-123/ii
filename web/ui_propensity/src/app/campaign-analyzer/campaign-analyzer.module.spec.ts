import { CampaignAnalyzerModule } from './campaign-analyzer.module';

describe('CampaignAnalyzerModule', () => {
  let campaignAnalyzerModule: CampaignAnalyzerModule;

  beforeEach(() => {
    campaignAnalyzerModule = new CampaignAnalyzerModule();
  });

  it('should create an instance', () => {
    expect(campaignAnalyzerModule).toBeTruthy();
  });
});
