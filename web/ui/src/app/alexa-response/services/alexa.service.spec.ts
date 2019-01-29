import { TestBed } from '@angular/core/testing';

import { AlexaService } from './alexa.service';

describe('AlexaService', () => {
  beforeEach(() => TestBed.configureTestingModule({}));

  it('should be created', () => {
    const service: AlexaService = TestBed.get(AlexaService);
    expect(service).toBeTruthy();
  });
});
