import { Component, OnInit,SimpleChanges } from '@angular/core';
import { Router } from '@angular/router';
import { Input } from '@angular/core';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';

@Component({
  selector: 'app-account-name',
  templateUrl: './account-name.component.html',
  styleUrls: ['./account-name.component.css'],
})
export class AccountNameComponent implements OnInit {
  @Input() companies:any;
  @Input() propensity_page:boolean;
  @Input() collectionnum:any;
  title = "Your Account"; 

  pageIsOpen = false;
  windowWidth;
  windowHeight;
  currentCard;
  nCards;
  cards;
  cover:any;
  companyIcon:string; 
  
  maxpage:number = 4;
  selectedPage:any;
  currentPage:any = 0;
  limit:any = 16;

  constructor(private router: Router,private common : CommonServiceService) { }

  ngOnInit() {
    this.windowWidth = window.innerWidth;
    this.windowHeight = window.innerHeight;
    this.cover = document.getElementById('cover');
    this.companyIcon = 'assets/images/company-icon.png';

    
  }
  ngOnChanges(changes: SimpleChanges) {
    console.log('collectionnum aaouut===>',this.collectionnum) 
    this.selectedPage = 1;
    
  }
  
  pageUpdate(pagenum){
   let pageoffset = (pagenum - 1) * 16;
   let sendPageDta ={
     offset: pageoffset,
     limit: this.limit
   }
   console.log('sendPageDta',sendPageDta);
  }

  ngDoCheck(): void {
    if(this.currentPage !== this.selectedPage){
      let pagenum = this.selectedPage;
      this.pageUpdate(pagenum);
      this.currentPage = this.selectedPage;
    }
  }

  /* When a card is clicked */
  public onCardClick(card, accountData) {
    this.currentCard = card;
    this.animateOutCard()
    setTimeout (() => {
      this.animateCoverUp(this.currentCard)
    }, 200)

    setTimeout (() => {
        this.router.navigate(['/'+accountData.account_id]);
        this.common.setAccountId(accountData.account_id);
    }, 500);
  }

  public opportunitieClick(card,accountData) {
    this.currentCard = card;
    this.animateOutCard()
    setTimeout (() => {
      this.animateCoverUp(this.currentCard)
    }, 200)

    setTimeout (() => {
      this.router.navigate(['/show-opportunities/'+accountData.account_id+'/'+accountData.opportunity_id]);
    }, 500);

  }

  public animateCoverUp(card) {
    var cardPosition = card.getBoundingClientRect();
    var cardStyle = getComputedStyle(card);
    this.setCoverPosition(cardPosition);
    this.setCoverColor(cardStyle);
    this.scaleCoverToFillWindow(cardPosition);

    setTimeout (() => {
      window.scroll(0, 0);
      this.pageIsOpen = true;
    }, 300)

  }

  public setCoverPosition(cardPosition) {
    this.cover.style.left = cardPosition.left + 'px';
    this.cover.style.top = cardPosition.top + 'px';
    this.cover.style.width = cardPosition.width + 'px';
    this.cover.style.height = cardPosition.height + 'px';
  }

  public setCoverColor(cardStyle) {
    this.cover.style.backgroundColor = cardStyle.backgroundColor;
  }

  public scaleCoverToFillWindow(cardPosition) {
    var scaleX = this.windowWidth / cardPosition.width;
    var scaleY = this.windowHeight / cardPosition.height;
    var offsetX = (this.windowWidth / 2 - cardPosition.width / 2 - cardPosition.left) / scaleX;
    var offsetY = (this.windowHeight / 2 - cardPosition.height / 2 - cardPosition.top) / scaleY;
    this.cover.style.transform = 'scaleX('+scaleX+') scaleY('+scaleY+') translate3d('+(offsetX)+'px, '+(offsetY)+'px, 0px)';
  }

  public resize() {
    if (this.pageIsOpen) {
      var cardPosition = this.cover.getBoundingClientRect();
      this.setCoverPosition(cardPosition);
      this.scaleCoverToFillWindow(cardPosition);
    }
    this.windowWidth = window.innerWidth;
    this.windowHeight = window.innerHeight;
  }


  animateOutCard() {
    var animCards = document.getElementsByClassName('card-anm');
    for (var i = 0; i < animCards.length; i++) {
       this.addClass(animCards[i])
    }
  }

  addClass(el) {
    setTimeout (() => {
      el.classList.add('out');
    }, 100)
  }

}
