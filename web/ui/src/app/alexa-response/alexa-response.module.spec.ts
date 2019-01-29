import { AlexaResponseModule } from './alexa-response.module';

describe('AlexaResponseModule', () => {
  let alexaResponseModule: AlexaResponseModule;

  beforeEach(() => {
    alexaResponseModule = new AlexaResponseModule();
  });

  it('should create an instance', () => {
    expect(alexaResponseModule).toBeTruthy();
  });
});
