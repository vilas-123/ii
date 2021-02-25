import { PropensityRoutingModule } from './propensity-routing.module';

describe('PropensityRoutingModule', () => {
  let propensityRoutingModule: PropensityRoutingModule;

  beforeEach(() => {
    propensityRoutingModule = new PropensityRoutingModule();
  });

  it('should create an instance', () => {
    expect(propensityRoutingModule).toBeTruthy();
  });
});
