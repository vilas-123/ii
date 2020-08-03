import { V3PropensityModule } from './v3-propensity.module';

describe('V3PropensityModule', () => {
  let v3PropensityModule: V3PropensityModule;

  beforeEach(() => {
    v3PropensityModule = new V3PropensityModule();
  });

  it('should create an instance', () => {
    expect(v3PropensityModule).toBeTruthy();
  });
});
