import { Component, OnInit, ElementRef, ViewChild } from '@angular/core';
import { CommonServiceService } from 'src/app/shared/services/common/common-service.service';
import { AlexaService } from '../services/alexa.service';
import { Router, NavigationEnd } from '@angular/router';

@Component({
  selector: 'app-alexa-response',
  templateUrl: './alexa-response.component.html',
  styleUrls: ['./alexa-response.component.css']
})
export class AlexaResponseComponent implements OnInit {

  alexa_query:any="";
  alexa_ans: any = "";
  excel_path:any = "";
  extractedEntitiesArr = [];
  resColum = [];
  resRow = [];
  resLoader:boolean = false;
  showmsg:boolean = true;
  alexaRes:any = {};
  fistText:boolean = true;
  resultDone:boolean = true;
  logopath ='assets/images/Asmi-logo-alexa.png';
  alexaOtp = <any>"";
  alexaOtpArr = <any>[];

  @ViewChild('laderTag') loaderTag: ElementRef;
  @ViewChild('contentDiv') contentTag: ElementRef;
  @ViewChild('alexAloaderDiv') alexAloaderDiv: ElementRef;

  constructor(private common : CommonServiceService,private alexaService: AlexaService,private  router: Router) { }

    ngOnInit() {
        let userData: any = this.common.getLocalData(0);
        console.log("userData", userData);
        if(!this.common.isEmpty(userData)) {
          // console.log("in loop");
          // this.alexaService.sendAlexaCall().subscribe(()=>{
          //   console.log("in alexa call");
          // });
          this.alexaService.sendAlexaCall();

          this.alexaService.getAlexaResponse().subscribe((data)=>{
            this.alexaOtp = data;
            this.alexaOtpArr = this.alexaOtp.split('');
          });
        }

        console.dir(this.loaderTag.nativeElement.classList.remove('loading'))

        this.alexaService.getAlexaLoader().subscribe(()=> {
            console.log('loader Call');
            this.fistText = false;
            this.alexaOtp = "";
            this.alexaOtpArr = [];
            this.resultDone = true;
            setTimeout(() => {
                this.contentTag.nativeElement.classList.remove('showcontentDiv');
            }, 1000);
            setTimeout(() => {
                this.alexAloaderDiv.nativeElement.classList.remove('hide-alexa-loader');
            }, 2000);
            setTimeout(() => {
                this.resLoader = true;
                this.showmsg = true;
                this.loaderTag.nativeElement.classList.add('loading');
            }, 700);
            // setTimeout(() => {
            //     this.showmsg = false;
            // }, 700);
        });

        this.alexaService.getAlexaRes().subscribe((data) =>{
            this.extractedEntitiesArr = [];
            this.resColum = [];
            this.resRow = [];
            this.excel_path = ''
            this.alexa_query ="";
            this.alexa_ans = "";
            console.log('data ',data);
            this.alexaRes = Object.assign({},data);
            if(!this.common.isEmpty(this.alexaRes)){
                if(!this.common.isEmpty(this.alexaRes.query)){
                    this.alexa_query = this.alexaRes.query;
                    this.loaderTag.nativeElement.classList.add('ok');
                    this.fistText = false;
                    this.alexaOtp = "";
                    this.alexaOtpArr = [];
                    // this.resultDone = false;

                    setTimeout(() => {
                        this.resLoader = false;
                        this.showmsg = false;
                    }, 900);

                    setTimeout(() => {
                        this.alexAloaderDiv.nativeElement.classList.add('hide-alexa-loader');
                    }, 2000);
                    setTimeout(() => {
                        this.contentTag.nativeElement.classList.add('showcontentDiv');
                    }, 3000);
                    setTimeout(() => {
                        this.loaderTag.nativeElement.classList.remove('ok','loading');
                    }, 6000);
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
                if(!this.common.isEmpty(this.alexaRes.excel_path)){
                    this.excel_path = this.alexaRes.excel_path
                }
                this.resLoader = false;
                this.showmsg = true;
            }else{
                this.loaderTag.nativeElement.classList.add('danger');
                setTimeout(() => {
                    this.loaderTag.nativeElement.classList.remove('loading','danger');
                }, 10000);
            }
        });
   }


    loading(e){
        console.log('event',e)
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

}
