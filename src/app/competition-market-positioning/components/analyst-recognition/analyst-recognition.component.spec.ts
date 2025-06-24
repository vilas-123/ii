import { async, ComponentFixture, TestBed } from '@angular/core/testing';
import { AnalystRecognitionComponent } from './analyst-recognition.component';

describe('AnalystRecognitionComponent', () => {
  let component: AnalystRecognitionComponent;
  let fixture: ComponentFixture<AnalystRecognitionComponent>;

  beforeEach(async(() => {
    TestBed.configureTestingModule({
      declarations: [ AnalystRecognitionComponent ]
    })
    .compileComponents();
  }));

  beforeEach(() => {
    fixture = TestBed.createComponent(AnalystRecognitionComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
