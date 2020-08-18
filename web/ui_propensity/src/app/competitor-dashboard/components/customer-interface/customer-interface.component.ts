import { Component, OnInit } from '@angular/core';
import { ModalService } from '../../../shared/services/modal-service/modal.service';

@Component({
  selector: 'app-customer-interface',
  templateUrl: './customer-interface.component.html',
  styleUrls: ['./customer-interface.component.css']
})
export class CustomerInterfaceComponent implements OnInit {

  constructor(private modalService: ModalService) { }

  ngOnInit() {
  }
  expandView(){
    this.openModal('custom-modal-1');
  }
  openModal(id: string) {
    this.modalService.open(id);
  }
  closeModal(){
    this.modalService.close('custom-modal-1');
  }

}
