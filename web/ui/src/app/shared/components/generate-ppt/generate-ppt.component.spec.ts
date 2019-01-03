import { async, ComponentFixture, TestBed } from '@angular/core/testing';

import { GeneratePPTComponent } from './generate-ppt.component';

describe('GeneratePPTComponent', () => {
  let component: GeneratePPTComponent;
  let fixture: ComponentFixture<GeneratePPTComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ GeneratePPTComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(GeneratePPTComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
 