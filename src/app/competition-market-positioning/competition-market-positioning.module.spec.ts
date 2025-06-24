import { CompetitionMarketPositioningModule } from './competition-market-positioning.module';

describe('CompetitionMarketPositioningModule', () => {
  let competitionMarketPositioningModule: CompetitionMarketPositioningModule;

  beforeEach(() => {
    competitionMarketPositioningModule = new CompetitionMarketPositioningModule();
  });

  it('should create an instance', () => {
    expect(competitionMarketPositioningModule).toBeTruthy();
  });
});
