import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { AccountEnrichmentComponent } from './account-enrichment.component';

describe('AccountEnrichmentComponent', () => {
  let component: AccountEnrichmentComponent;
  let fixture: ComponentFixture<AccountEnrichmentComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ AccountEnrichmentComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(AccountEnrichmentComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
