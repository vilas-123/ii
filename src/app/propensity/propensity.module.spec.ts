import { PropensityModule } from './propensity.module';

describe('PropensityModule', () => {
  let propensityModule: PropensityModule;

  beforeEach(() => {
    propensityModule = new PropensityModule();
  });

  it('should create an instance', () => {
    expect(propensityModule).toBeTruthy();
  });
});
