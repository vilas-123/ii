import { AnalystRoutingModule } from './analyst-routing.module';

describe('AnalystRoutingModule', () => {
  let analystRoutingModule: AnalystRoutingModule;

  beforeEach(() => {
    analystRoutingModule = new AnalystRoutingModule();
  });

  it('should create an instance', () => {
    expect(analystRoutingModule).toBeTruthy();
  });
});
