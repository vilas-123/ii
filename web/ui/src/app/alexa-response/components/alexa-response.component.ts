import { Component, OnInit } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { AlexaService } from '../services/alexa.service';

@Component({
  selector: 'app-alexa-response',
  templateUrl: './alexa-response.component.html',
  styleUrls: ['./alexa-response.component.css']
})
export class AlexaResponseComponent implements OnInit {

  winHT: number;
  winWT: number;
  headerHt: number;
  resultHT: number;
  headSpace: number;
  alexa_query:any="";
  alexa_ans: any = "";
  extractedEntitiesArr = [];
  resColum = [];
  resRow = [];
  resLoader:boolean = false;
  showmsg:boolean = true;
  alexaRes:any = {};

  constructor(private common : CommonServiceService,private alexaService: AlexaService) { }
 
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
        
        this.alexaService.getAlexaLoader().subscribe(()=> {
            
            console.log('loader Call');
            
            this.resLoader = true;
            this.showmsg = true;
            setTimeout(() => {
                this.showmsg = false;
            }, 3000);
        });

        this.alexaService.getAlexaRes().subscribe((data) =>{
            this.extractedEntitiesArr = [];
            this.resColum = [];
            this.resRow = [];

            console.log('data ',data);  
            this.alexaRes = Object.assign({},data);
            console.log('alexaRes',this.alexaRes);
            if(!this.common.isEmpty(this.alexaRes)){
                if(!this.common.isEmpty(this.alexaRes.query)){
                    this.alexa_query = this.alexaRes.query;
                }
                if(!this.common.isEmpty(this.alexaRes.text)){
                    this.alexa_ans = this.alexaRes.text;
                }
                if(!this.common.isEmpty(this.alexaRes.extracted_entities)){
                    let data = this.alexaRes.extracted_entities;
                    this.createExtractedData(data)
                }
                if(!this.common.isEmpty(this.alexaRes.response_table)){
                    let data = this.alexaRes.response_table;;
                    this.createResponseTable(data)
                }
                this.resLoader = false
            }
        });

        
   }

    createExtractedData(data){
        for (const key in data) {
        if (data.hasOwnProperty(key)) {
            let element = key;
            let vall = data[key];
            this.extractedEntitiesArr.push({key:element,Value:vall})
        }
        }
        
    }

    createResponseTable(data){
        this.resColum = this.getColumns(data);
        this.resRow = data;    
    }

    getColumns(array){
        let rowarr = []
        for (let index = 0; index < array.length; index++) {
        const object = array[index];
        for (const key in object) {
            if (object.hasOwnProperty(key)) {
            const element = key;
            if(!rowarr.includes(element)){
                rowarr.unshift(element);
            }
            }
        }
        }
        return rowarr;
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
 
