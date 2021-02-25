import { CompetitorAnalysisModule } from './competitor-analysis.module';

describe('CompetitorAnalysisModule', () => {
  let competitorAnalysisModule: CompetitorAnalysisModule;

  beforeEach(() => {
    competitorAnalysisModule = new CompetitorAnalysisModule();
  });

  it('should create an instance', () => {
    expect(competitorAnalysisModule).toBeTruthy();
  });
});
