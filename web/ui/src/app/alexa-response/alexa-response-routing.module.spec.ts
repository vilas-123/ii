import { AlexaResponseRoutingModule } from './alexa-response-routing.module';

describe('AlexaResponseRoutingModule', () => {
  let alexaResponseRoutingModule: AlexaResponseRoutingModule;

  beforeEach(() => {
    alexaResponseRoutingModule = new AlexaResponseRoutingModule();
  });

  it('should create an instance', () => {
    expect(alexaResponseRoutingModule).toBeTruthy();
  });
});
