import { HorrizontalQueryModule } from './horrizontal-query.module';

describe('HorrizontalQueryModule', () => {
  let horrizontalQueryModule: HorrizontalQueryModule;

  beforeEach(() => {
    horrizontalQueryModule = new HorrizontalQueryModule();
  });

  it('should create an instance', () => {
    expect(horrizontalQueryModule).toBeTruthy();
  });
});
