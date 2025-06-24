import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { CmpNewsComponent } from './cmp-news.component';

describe('CmpNewsComponent', () => {
  let component: CmpNewsComponent;
  let fixture: ComponentFixture<CmpNewsComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ CmpNewsComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(CmpNewsComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
