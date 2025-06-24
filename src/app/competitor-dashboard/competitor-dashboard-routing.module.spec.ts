import { CompetitorDashboardRoutingModule } from './competitor-dashboard-routing.module';

describe('CompetitorDashboardRoutingModule', () => {
  let competitorDashboardRoutingModule: CompetitorDashboardRoutingModule;

  beforeEach(() => {
    competitorDashboardRoutingModule = new CompetitorDashboardRoutingModule();
  });

  it('should create an instance', () => {
    expect(competitorDashboardRoutingModule).toBeTruthy();
  });
});
