import { WebsiteTrackerModule } from './website-tracker.module';

describe('WebsiteTrackerModule', () => {
  let websiteTrackerModule: WebsiteTrackerModule;

  beforeEach(() => {
    websiteTrackerModule = new WebsiteTrackerModule();
  });

  it('should create an instance', () => {
    expect(websiteTrackerModule).toBeTruthy();
  });
});
