import { Component, OnInit, Input, SimpleChanges} from '@angular/core';
import * as d3 from 'd3';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';
import { OpportunitiesService } from "../../services/opportunities-service/opportunities.service";
import { feature, object } from 'ts-topojson';
import { OnChanges } from '@angular/core';
import { Subscription } from 'rxjs';
let g:any;
// declare var topojson:any;

@Component({
  selector: 'app-map',
  templateUrl: './map.component.html',
  styleUrls: ['./map.component.css']
})
export class MapComponent implements OnInit , OnChanges{
  mainLoader: boolean = false;
    // private svg;
    title ="map cmp"
    data: any = {};
    filterList: any = [];
    filterValueList: any = [];
    fitersObj: any = {};
    checkBoxList: any = [];
    checkBoxListValue: any = [];
    lastData: any = [];
    fffff;
    lastKey: any ="";
    filterSub: Subscription;
    selectedLob = "";
    @Input() locationData: any;
    constructor(
      private common : CommonServiceService,
      private opService : OpportunitiesService
    ) { }

    ngOnInit() {
        // console.log("in mappp", this.locationData);
    }

    ngAfterContentInit() {
      d3.select('#p').style('color', 'red');
    }

    ngOnChanges(changes: SimpleChanges){
        if(!this.common.isEmpty(this.locationData) && !this.common.isEmpty(this.locationData.data)) {

            this.selectedLob = this.locationData.selected_lob;

            //if key present then create filters for opportunity page ow show location
            if(!this.common.isEmpty(this.locationData.key)){
              this.createFilters(this.locationData.data[this.locationData.key], "first call");
            } else {
              this.geograph(this.locationData.data);
            }

        }
        // console.log('locationData',this.locationData);
    }
    trackByIndex(index: number, obj: any): any {
      return index;
    }

    createFilters(data:any, flag) {
        let filerts = [];
        this.checkBoxList= [];
            if(!this.common.isEmpty(data.add_checkbox)) {
                this.checkBoxList =  Object.assign([], data.add_checkbox);
                this.checkBoxListValue =  Object.assign([], data.add_checkbox);
            }



            if(!this.common.isEmpty(data.selected_checkbox)){
                let cnt = 0;
                for (let row of this.checkBoxList) {
                    if(data.selected_checkbox[row] === true) {
                        this.checkBoxListValue[cnt] = true;
                    } else {
                      this.checkBoxListValue[cnt] = false;
                    }
                    cnt ++;
                }
            } else {
              this.checkBoxListValue[0] = true;
            }
            if( !this.common.isEmpty(data.filters)){
                for(let subrow in data.filters) {
                  filerts.push(subrow);
                  if(data.filters[subrow].indexOf('All') === -1){
                    data.filters[subrow].unshift('All');
                  }


                }

                this.filterList = Object.assign([], filerts);

                this.fitersObj = data.filters;
                this.fffff = "Internet Access Service";
                // console.log("asdasdasdasdadsasdf difihgsdfiugh jkdfshglkjsdf kjlsdgh",this.filterList);
                if(!this.common.isEmpty(data.selected_filters)){
                    for (let i = 0; i < this.filterList.length; i++) {
                        if(data.selected_filters[this.filterList[i]]) {

                            this.filterValueList[i] = data.selected_filters[this.filterList[i]];
                            // console.log("sdff sdfsdf sdf sdffsdf", data.selected_filters[this.filterList[i]], this.filterValueList)
                        }
                    }
                } else {
                   for (let i = 0; i < this.filterList.length; i++) {
                        this.filterValueList[i] = data.filters[this.filterList[i]][0];
                   }

                }
                if(flag == "first call") {
                  this.changedMainValue(flag, this.filterList[0]);

                }
            }
    }

    getInnerFilter(f_row){
          let flag: boolean = false;
        let cnt = 0;
      for(let row of this.filterList) {
            // console.log("----------------------------",this.filterValueList[cnt], row, f_row);
           if(this.filterValueList[cnt] != row  && this.filterValueList[cnt].indexOf(f_row[row]) !== -1 ) {
              if( cnt > 0 && this.filterValueList[cnt -1] != row && !flag) {
                  flag =false;
              } else {
                  flag = true;
              }

           } else {
              if(this.filterValueList[cnt] != row){
                  if(flag) {
                    flag = false;
                  }
              } else {

              }
           }

           if(this.filterValueList[cnt] == 'All'){
             flag = true;
           }
          cnt++;
      }

      return flag;
    }

    getFilteredData(allData: any) {
      let loc = [];
      let index = allData.map(x => {
          let flag: boolean = false;
          if(x.label_info){
              let f_row = x.label_info;
              for (let sub_row of f_row) {
                  flag =  this.getInnerFilter(sub_row);
                  if(flag) {
                      break;
                  }

              }
          }

          if(flag) {
              loc.push(x);
          }
          // console.log("====================",flag, x);

      });
      return loc;
    }

    changedMainValue(value, filterValue) {
      if(!this.common.isEmpty(this.locationData.data[this.locationData.key]) && !this.common.isEmpty(this.locationData.data[this.locationData.key].locations)) {
        // console.log("hererere");

        let loc = [];
        this.lastData = [];
        this.lastKey = "";
        if(value != "first call") {
              let data = {};
              if(this.filterSub) {
                  this.filterSub.unsubscribe();
              }
              this.mainLoader = true;
              data['filters'] = this.getFilerts();
              data['opportunity_id'] = this.common.opportunityId;
              data['add_checkbox'] = this.getaddtionalFilters();
              data['key'] = this.locationData.key;
              data['selected_lob'] = this.selectedLob;
              // console.log("again hererer");
              console.log("ddddd",data);
              this.opService.requestRelationshipFilterData(data);

              this.opService.getRelationshipFilterData().subscribe((msg: any)  => {
                  this.lastKey = msg.key;
                  this.locationData['data'] = msg;
                  // console.log("last Key", msg)
                  this.createFilters(this.locationData.data[this.lastKey], "second call");
                  this.changeAdditionalData();
                  this.lastData = this.lastData.concat(this.locationData.data[this.lastKey].locations);
                  //this.lastData = this.lastData.concat(this.getFilteredData(this.locationData.data[this.lastKey].locations));
                  this.geograph(this.lastData);
                  this.mainLoader = false;
              });
        } else {
            this.changeAdditionalData()
            this.lastData = this.lastData.concat(this.getFilteredData(this.locationData.data[this.locationData.key].locations));
            this.geograph(this.lastData);
        }

        // console.log("sadasdasdasdasdasd asddasdasd asasddsa",loc);

        // this.geograph(this.lastData);

      }
    }

    addAdditionalDataFlag(data, val){
      let addedData =[];

      for(let row of data){
        if(val == "pop_info") {
          row['additional_flag_pop'] = true;
        } else {
          row['additional_flag'] = true;
        }
        addedData.push(row);
      }
      return addedData;
    }

    getFilerts(){
        let values = {};
        let cnt = 0;
        for(let row of this.filterList) {
            if(this.filterValueList[cnt] != row) {
              values[row] = this.filterValueList[cnt];
            }
            cnt ++
        }
        return values;
    }

    getaddtionalFilters(){
        let values = {};
          for (let i = 0; i < this.checkBoxList.length; i++) {
              if(this.checkBoxListValue[i] === true) {
                values[this.checkBoxList[i]] = true;
              } else {
                values[this.checkBoxList[i]] = false;
              }

            }
          return values;
    }

    changeAdditionalData(){
          this.lastData = [];
        if(!this.common.isEmpty(this.locationData)) {
            let data  = this.locationData.data[this.locationData.key];
            let addtionalData = [];
            for (let i = 0; i < this.checkBoxList.length; i++) {
                if(this.checkBoxListValue[i] != this.checkBoxList[i]) {
                  if(this.checkBoxListValue[i] === true) {
                    if(data["add_checkbox"].indexOf(this.checkBoxList[i]) !==-1) {
                        if(this.locationData.data[this.checkBoxList[i]]) {
                          let tmpData = this.addAdditionalDataFlag(this.locationData.data[this.checkBoxList[i]], this.checkBoxList[i]);
                          addtionalData = addtionalData.concat(tmpData);
                        }
                    }
                  } else {

                  }

                }
            }
            // console.log("addtional data", addtionalData);

            this.lastData =  this.lastData.concat(addtionalData);
            // let filData = this.getFilteredData(allData);
            // console.log("asd sadsad assdsa hhhhhhh",allData);

        // console.log("dasdasdasasd after -----------",this.lastData);

        }
    }

    geograph(data){
      let width = "100%",height = 480;

      let projection = d3.geoMercator()
          .center([0, 5 ])
          .scale(140);

      let path = d3.geoPath().projection(projection);
      document.getElementById('geographical_presence_graph').innerHTML = "";
      var element = document.getElementById('tooltip2');
       if(element){
        element.parentNode.removeChild(element);
       }
      let svg = d3.select("#geographical_presence_graph").append("svg")
        .attr("width", width)
        .attr("height", height);

    var g = svg.append("g");

        // Define the div for the tooltip
        let div = d3.select("body")
            .append("div")
            .attr("id", "tooltip2")
            .style("color", "#fff")
            .style("border-radius", "3px")
            .style("box-shadow", "0px 0px 2px 0px #a6a6a6")
            .style("position", "absolute")
            .style("opacity", 0)
            .style('z-index','99999');

    function getTooltipHtml(data,city_country_name){
        let htmlContent ="";
        let keysArr = [];
        let valuesArr = [];
        let country_name = "";

        if(data.country_name){
          country_name = data.country_name;
        }else {
          country_name = '-'
        }
        if(country_name === '-'){
          country_name = city_country_name;
        }
        var days_remaining_key = "";
        var days_remaining_Value = "";
        var days_Value = "";
        htmlContent += '<div class="min-wt-table"><table class="ui celled striped table maptooltip"><thead><th colspan="2"><span class="reddot"></span><span class="cityText">'+ country_name +'</span></th></thead>';

        for(let key in data){

          if(data[key] != "" && key != 'country_name' && key != "latitude" && key != "longitude" && key != "additional_flag_pop" && key != "country_code" && key != "additional_flag"){

            let newKey = key.split('_').join(' ');

            if(key === 'days_remaining'){
              days_Value = key;
              days_remaining_key = '<b style="color:#f13770!important">'+newKey.charAt(0).toUpperCase() + newKey.slice(1)+'</b>';
              if(Array.isArray(data[key])){
                days_remaining_Value = '<b style="color:#f13770!important">'+data[key].toString()+'</b>';
              } else {
                days_remaining_Value = '<b style="color:#f13770!important">'+data[key]+'</b>';
              }
            } else {
              keysArr.push(newKey.charAt(0).toUpperCase() + newKey.slice(1));
              if(Array.isArray(data[key])){
                valuesArr.push(data[key].toString());
              } else {
                valuesArr.push(data[key])
              }
            }

          }
        }
        if(days_Value){
          keysArr.unshift(days_remaining_key);
          valuesArr.unshift(days_remaining_Value);
        }

        if(keysArr.length){
          htmlContent += '<tbody>';
          let index = 0;
          keysArr.forEach(element => {
            htmlContent += '<tr><td>'+element+'</td><td>'+valuesArr[index]+'</td></tr>';
            index++;
          });
          htmlContent += '</tbody></table></div>';
        }

        return htmlContent;
 }

    var focusedElement;

    var setWindowClickListener = function(e) {
      if (e.target !== focusedElement) {
        focusedElement = null;
        window.removeEventListener('click', setWindowClickListener);
        //  alert('blur');
        div.transition()
                  .duration(500)
                  .style("opacity", 0);
              div.html("");
      }
    }

    function drawMap(data) {
      g.selectAll("circle")
         .data(data)

         .enter()
         .append("circle")
         .attr("cx", function(d:any) {
                 return projection([d.longitude, d.latitude])[0];
         })
         .attr("cy", function(d:any) {
                 return projection([d.longitude, d.latitude])[1];
         })
         .on("click", function(d:any) {
                
                focusedElement = d3.event.target;
                window.addEventListener('click', setWindowClickListener);

                let closeicon = "<span id='close-tooltip' class='close pointer color-fff absolute top-right-0'>&times;</span>"
                let htmlContent = '';
                let city_country_name = '';
                let cityname = '';
                let countryname ='';
                let comma = '';

                console.log('full data====',d);

                if(d.city){
                  cityname = d.city;
                }
                if(d.city && d.country_name){
                  comma = ', '
                }
                if(d.country_name){
                  countryname = d.country_name;
                }

                city_country_name = cityname + comma + countryname;
                // console.log('city_country_name==========',city_country_name)
                if(d.label_info){
                  let d_data = d.label_info;

                  for (let i = 0; i < d_data.length; i++) {
                    htmlContent += getTooltipHtml(d_data[i],city_country_name);
                  }
                } else {
                    htmlContent += getTooltipHtml(d,city_country_name);
                }



                htmlContent += closeicon;
              div.transition()
                  .duration(200)
                  .style("opacity", 1);
              div.html(htmlContent)
                  .style("left", (d3.event.pageX + 15) + "px")
                  .style("top", (d3.event.pageY - 10) + "px");
              })

         .attr("r", 4)
         .style("fill",
               function(d:any){
                  let val = "#e13a65";
                  if(d.additional_flag) {
                      val =  "#6fe90d";
                  } else if(d.additional_flag_pop) {
                     val = "#ffa200";
                  }


                  return val;
               }
          )
         .style("stroke" , function(d:any){
            return d.additional_flag ? "#fff" : "#fff";
         })
         .style('z-index',function(d:any){
           let val = "999999";
           if(d.additional_flag) {
               val =  "6666";
           } else if(d.additional_flag_pop) {
              val = "6666";
           }
           return val;
         })
         .style('stroke-width','1px')
         .style("cursor" , "pointer")
    }
    div.on('click',function(){
      if(d3.event.target.id == 'close-tooltip'){
        div.transition()
              .duration(500)
              .style("opacity", 0);
          div.html("");
          d3.selectAll('body').style('overflow','inherit')

      }
    })

  // var tooltip = d3.select("#tooltip2");
  // var tooltipWithContent = d3.selectAll("#tooltip2, #tooltip2 *");

  // function equalToEventTarget() {
  //     return this == d3.event.target;
  // }

  // d3.select("body").on("click",function(){
  //     console.log('blurblurblurblurblurblurblurblurblurblurblurblurblur',d3.event.target);

  //     var outside = tooltipWithContent.filter(equalToEventTarget).empty();
  //     if (outside) {
  //         tooltip.classed("hidden", true);
  //         console.log('blurbl55555555555555555');
  //         // div.transition()
  //         //     .duration(500)
  //         //     .style("opacity", 0);
  //         // div.html("");
  //         // d3.selectAll('body').style('overflow','inherit')
  //     }
  // });

    // div.on('blur',function(){
    //   console.log('blurblurblurblurblurblurblurblurblurblurblurblurblur');
    // })

    // d3.selectAll('.close-tooltip')
    // .on("click",function(){
    //   console.log('ssssssss call');
    //       // div.transition()
    //       //     .duration(500)
    //       //     .style("opacity", 0);
    //       // div.html("");
    //       //     // .html("");
    //   });
    
    d3.json("https://asmiuat.com/ui/salesforce/assets/js/world-110m2.json").then(function(us:any){
      g.selectAll("path")
            .data(object(us, us.objects.countries).geometries)
            .enter()
            .append("path").style("fill","#0f71bb").style("stroke", "#7bb4dc").style('stroke-width','1px')
            .attr("d", path);
            drawMap(data);
 
    });

    // zoom and pan
    var zoom = d3.zoom()
        .on("zoom",function() {

            g.attr("transform", d3.event.transform);

            // g.attr("transform","translate("+
            //     d3.event.translate.join(",")+")scale("+d3.event.scale+")");
            g.selectAll("circle")
                .attr("d", path.projection(projection));
            g.selectAll("path")
                .attr("d", path.projection(projection));
      });


    svg.call(zoom);

  }

}
