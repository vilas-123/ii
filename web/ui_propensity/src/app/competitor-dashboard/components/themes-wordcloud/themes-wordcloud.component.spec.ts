import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { ThemesWordcloudComponent } from './themes-wordcloud.component';

describe('ThemesWordcloudComponent', () => {
  let component: ThemesWordcloudComponent;
  let fixture: ComponentFixture<ThemesWordcloudComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ ThemesWordcloudComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(ThemesWordcloudComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
