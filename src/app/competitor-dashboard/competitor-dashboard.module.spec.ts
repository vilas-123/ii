import { CompetitorDashboardModule } from './competitor-dashboard.module';

describe('CompetitorDashboardModule', () => {
  let competitorDashboardModule: CompetitorDashboardModule;

  beforeEach(() => {
    competitorDashboardModule = new CompetitorDashboardModule();
  });

  it('should create an instance', () => {
    expect(competitorDashboardModule).toBeTruthy();
  });
});
