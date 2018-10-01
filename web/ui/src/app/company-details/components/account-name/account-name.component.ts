import { Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';

@Component({
  selector: 'app-account-name',
  templateUrl: './account-name.component.html'
})
export class AccountNameComponent implements OnInit {
  title = "Account Name";

  pageIsOpen = false;
  windowWidth;
  windowHeight;
  currentCard;
  nCards;
  cards;
  cover:any;

  accountDatas:any=[
    { 
      "CompanyLogo" : '../assets/images/congnizant.png',
      "companyName" : 'Cognizant Technology Solutions CDC',
      "companyOpportunities" : 15,
      "notificationstate" : 'active',
      "notification": true
    },
    { 
      "CompanyLogo" : '../assets/images/oracle.png',
      "companyName" : 'Oracle Corparation',
      "companyOpportunities" : 30,
      "notificationstate" : 'inactive',
      "notification": true
    },
    { 
      "CompanyLogo" : '../assets/images/wipro.png',
      "companyName" : 'Wipro Software',
      "companyOpportunities" : 5,
      "notificationstate" : 'inactive',
      "notification": true
    }
  ];

  constructor(private router: Router) { }

  ngOnInit() {
    this.windowWidth = window.innerWidth;
    this.windowHeight = window.innerHeight;
    this.cover = document.getElementById('cover');
  }


  /* When a card is clicked */
  public onCardClick(card) {
    this.currentCard = card;
    this.animateOutCard()
    setTimeout (() => {
      this.animateCoverUp(this.currentCard)
    }, 200)

    setTimeout (() => {
      this.router.navigateByUrl('/Companyinfo');
    }, 500)
    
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

