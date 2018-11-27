import { Component, OnInit } from '@angular/core';
import { ScrollToService } from 'ng2-scroll-to-el';
import { ProductPropensityGridService } from '../../services/product-propensity-grid.service';
import { ActivatedRoute, Params } from '@angular/router';

@Component({
  selector: 'app-product-propensity-grid',
  templateUrl: './product-propensity-grid.component.html',
  styleUrls: ['./product-propensity-grid.component.css']
})
export class ProductPropensityGridComponent implements OnInit {

  winHT: number;
  winWT: number;
  headerHt: number;
  resultHT: number;
  headSpace: number;
  accId = 0;

  constructor( 
      private scrollService: ScrollToService,
      private propensityService:ProductPropensityGridService,
      private route: ActivatedRoute
      ){ }

  ngOnInit() { 

    this.winHT = window.innerHeight;
    this.winWT = window.innerWidth;
    this.headerHt = document.getElementsByClassName('header-section')[0].clientHeight;
    if ( this.winWT <= 768 ) {
      this.headSpace = this.headerHt + 30;
    } else {
      this.headSpace = this.headerHt;
    }
    this.classAddRemovefun('segment', 'add');
    
    this.route.params.subscribe((params: Params) => {
      if(params['id']){
        this.accId = params['id'];
        let sendquery = {"query": "", "account_id": params['id'],'propensity_page':true};
        console.log('===>',sendquery)
        this.propensityService.sendInit(sendquery);
      }
    })
  }





  public expandanim(expandtag, type, tagName) {

    if (type === 'open') {
      expandtag.id = 'makefull';
      setTimeout(() => {
        expandtag.children[0].firstChild.classList.remove('thumbnailShow');
        expandtag.children[0].firstChild.classList.add('thumbnailHide');
        expandtag.children[0].lastChild.style.display = 'block';
        setTimeout(() => {
          expandtag.children[0].firstChild.style.display = 'none';
        }, 100);
        setTimeout(() => {
          expandtag.children[0].lastChild.classList.remove('slidehide');
          expandtag.children[0].lastChild.classList.add('slideshow');
         }, 300);
         this.scrollToTop(expandtag);
      }, 300);
    }

    if (type === 'close') {
      expandtag.children[0].lastChild.classList.remove('slideshow');
      expandtag.children[0].lastChild.classList.add('slidehide');
      setTimeout(() => {
        expandtag.id = 'custom-padd';
        setTimeout(() => {
          expandtag.children[0].lastChild.style.display = 'none';
          expandtag.children[0].firstChild.classList.remove('thumbnailHide');
          expandtag.children[0].firstChild.classList.add('thumbnailShow');
        }, 300);
        setTimeout(() => {
          expandtag.children[0].firstChild.style.display = 'block';
        }, 100);
      }, 400);
    }
  }

  scrollToTop(element) {
    this.scrollService.scrollTo(element,600,-100);
  }

  classAddRemovefun(classname, type) {
    const animCards = document.getElementsByClassName(classname);
    for (let i = 0; i < animCards.length; i++) {
      if (type === 'add') {
        this.addClass(animCards[i], i, classname);
      }
      if (type === 'remove') {
        this.removeClass(animCards[i], i, classname);
      }
    }
  }

  addClass(el, i, classname) {
    setTimeout (() => {
      if (classname === 'segment') {
        el.classList.add('in');
      }
    }, 60 * i);
  }

  removeClass(el, i, classname) {
    setTimeout (() => {
      if (classname === 'segment') {
        el.classList.remove('in');
      }
    }, 60 * i);
  }

}
