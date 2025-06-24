import { HorrizontalQueryRoutingModule } from './horrizontal-query-routing.module';

describe('HorrizontalQueryRoutingModule', () => {
  let horrizontalQueryRoutingModule: HorrizontalQueryRoutingModule;

  beforeEach(() => {
    horrizontalQueryRoutingModule = new HorrizontalQueryRoutingModule();
  });

  it('should create an instance', () => {
    expect(horrizontalQueryRoutingModule).toBeTruthy();
  });
});
