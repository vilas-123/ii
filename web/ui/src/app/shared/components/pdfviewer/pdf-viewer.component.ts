import { Component, OnInit, Input, SimpleChanges } from '@angular/core';
import { map } from 'rxjs/operators';
import { log } from 'util';

@Component({
  selector: 'app-pdf-viewer',
  templateUrl: './pdf-viewer.component.html'
})
export class PdfViewerComponent implements OnInit{

    @Input() PData: any;

    page: number;
    totalPages: number;
    isLoaded: boolean = false;
    path:string;
    pdfloader:boolean = true;
  
    constructor() { }
    
    ngOnChanges(changes: SimpleChanges): void{
      console.log('PData',this.PData)
      this.page = this.PData.page_num;
      this.path = this.PData.path;
     
    }

    ngOnInit() {
     
    }

    afterLoadComplete(pdfData: any) {
      console.log('pdfData',pdfData)
      this.pdfloader =  false;
      this.totalPages = pdfData.numPages;
      this.isLoaded = true;
      console.log("loaded-----------------");
      setTimeout(()=>{
        this.page = this.PData.page_num
      },1000)
    }
  
    nextPage() {
      this.page++;
    }
  
    prevPage() {
      this.page--;
    }
    NumberNotFound(val: any) {
      if (val > this.totalPages) {
        alert('page not found');
        this.page = this.totalPages;
      }
    }

}
