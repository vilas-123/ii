import { Component, OnInit } from '@angular/core';
import {SuiModal, ComponentModalConfig, ModalSize} from "ng2-semantic-ui"


interface IConfirmModalContext {
    html:string;
    id:string;
}

@Component({
  selector: 'app-modal-popup',
  templateUrl: './modal-popup.component.html',
  styleUrls: ['./modal-popup.component.css']
})

export class ModalPopupComponent implements OnInit {

  constructor(
     public modal:SuiModal<IConfirmModalContext, void, void>
  ) { }

  ngOnInit() {
  }

}

export class ConfirmModal extends ComponentModalConfig<IConfirmModalContext, void, void> {
    constructor(html:string, id:string, size:ModalSize = ModalSize.Small) {
        super(ModalPopupComponent, { html, id });

        this.isClosable = false;
        this.transitionDuration = 200;
        this.size = size;
    }
}
