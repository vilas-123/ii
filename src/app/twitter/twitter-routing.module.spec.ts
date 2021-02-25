import { TwitterRoutingModule } from './twitter-routing.module';

describe('TwitterRoutingModule', () => {
  let twitterRoutingModule: TwitterRoutingModule;

  beforeEach(() => {
    twitterRoutingModule = new TwitterRoutingModule();
  });

  it('should create an instance', () => {
    expect(twitterRoutingModule).toBeTruthy();
  });
});
