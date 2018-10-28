import { Component, OnInit } from '@angular/core';
import {SuiModal, ComponentModalConfig, ModalSize} from "ng2-semantic-ui"
import { AfterViewInit } from '@angular/core';
import { ElementRef } from '@angular/core';
import { ViewChild } from '@angular/core';
import { OnDestroy } from '@angular/core';


interface IConfirmModalContext {
    html:string;
    id:string;
    flag: string;
}

@Component({
  selector: 'app-modal-popup',
  templateUrl: './modal-popup.component.html',
  styleUrls: ['./modal-popup.component.css']
})

export class ModalPopupComponent implements OnInit, AfterViewInit {



  @ViewChild('preview') myDiv: ElementRef;

  constructor(
     public modal:SuiModal<IConfirmModalContext, void, void>,
     private elRef:ElementRef
  ) {
      console.log("sdfsdfsdfsdf", this.modal)

   }

  ngOnInit() {
  }
  ngAfterViewInit() {
      this.myDiv.nativeElement.src = "data:text/html;charset=utf-8," + escape(this.modal.context.html);
  }

}

export class ConfirmModal extends ComponentModalConfig<IConfirmModalContext, void, void> {
    constructor(html:string, id:string, size:ModalSize = ModalSize.Small, flag:string) {
        super(ModalPopupComponent, { html, id, flag });

        this.isClosable = false;
        this.transitionDuration = 200;
        this.size = size;
        this.isFullScreen = true;
        this.isClosable = true;
    }
}
