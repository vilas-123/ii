import { CompetitorAnalysisRoutingModule } from './competitor-analysis-routing.module';

describe('CompetitorAnalysisRoutingModule', () => {
  let competitorAnalysisRoutingModule: CompetitorAnalysisRoutingModule;

  beforeEach(() => {
    competitorAnalysisRoutingModule = new CompetitorAnalysisRoutingModule();
  });

  it('should create an instance', () => {
    expect(competitorAnalysisRoutingModule).toBeTruthy();
  });
});
