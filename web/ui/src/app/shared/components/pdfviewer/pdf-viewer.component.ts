import { Component, OnInit, Input, SimpleChanges, OnDestroy } from '@angular/core';
import { map } from 'rxjs/operators';
import { log } from 'util';

@Component({
  selector: 'app-pdf-viewer',
  templateUrl: './pdf-viewer.component.html'
})
export class PdfViewerComponent implements OnInit , OnDestroy{

    @Input() PData: any;

    page: number;
    totalPages: number;
    isLoaded: boolean = false;
    path:string= '../../assets/CI_Scan_Live.pdf';
    pdfloader:boolean = true;
    interval:any;
  
    constructor() { }
    
    ngOnChanges(changes: SimpleChanges): void{
      // this.page = this.PData.page_num;
    }

    ngOnInit() {
      
    }

    afterLoadComplete(pdfData: any) {
      console.log('pdfData',pdfData)
      this.totalPages = pdfData.numPages;
      this.isLoaded = true;
      setTimeout(() => {
        this.page = this.PData.page_num;
        console.log('timeeeeeeeeeeeeeeee');
        this.pdfloader =  false;
      }, 1000);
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

    ngOnDestroy(){

    }

}
