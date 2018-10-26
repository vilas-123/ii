import { Component, OnInit, Input, SimpleChanges} from '@angular/core';
import * as d3 from 'd3';
import { CommonServiceService } from '../../../shared/services/common/common-service.service';

import { feature, object } from 'ts-topojson';
import { OnChanges } from '@angular/core';
let g:any;
// declare var topojson:any;

@Component({
  selector: 'app-map',
  templateUrl: './map.component.html',
  styleUrls: ['./map.component.css']
})
export class MapComponent implements OnInit , OnChanges{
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
    @Input() locationData: any;
    constructor(private common : CommonServiceService) { }

    ngOnInit() {
        // console.log("in mappp", this.locationData);
    }

    ngAfterContentInit() {
      d3.select('#p').style('color', 'red');
    }

    ngOnChanges(changes: SimpleChanges){
        if(!this.common.isEmpty(this.locationData) && !this.common.isEmpty(this.locationData.data)) {
            //if key present then create filters for opportunity page ow show location
            if(!this.common.isEmpty(this.locationData.key)){
              this.createFilters(this.locationData.data[this.locationData.key]);
            } else {
              this.geograph(this.locationData.data);
            }

        }
        // console.log('locationData',this.locationData);
    }
    trackByIndex(index: number, obj: any): any {
      return index;
    }

    createFilters(data:any) {
        let filerts = [];
        this.checkBoxList= [];
            if(!this.common.isEmpty(data.add_checkbox)) {
                this.checkBoxList =  Object.assign([], data.add_checkbox);
                this.checkBoxListValue =  Object.assign([], data.add_checkbox);
            }
            this.checkBoxListValue[0] = true;
            if( !this.common.isEmpty(data.filters)){
                for(let subrow in data.filters) {
                  filerts.push(subrow);
                }

                this.filterList = Object.assign([], filerts);
                this.filterValueList = Object.assign([], filerts);;
                this.fitersObj = data.filters;
                this.fffff = "Internet Access Service";
                // console.log("asdasdasdasdadsasdf difihgsdfiugh jkdfshglkjsdf kjlsdgh",this.filterList);
                this.filterValueList[0] = data.filters[this.filterList[0]][0];
                this.changedMainValue("asdsad", this.filterList[0]);
            }
    }

    getFilteredData(allData: any) {
      let loc = [];
      let index = allData.map(x => {
          let cnt = 0;
          let flag: boolean = false;
          for(let row of this.filterList) {
                // console.log("----------------------------",this.filterValueList[cnt], row);
               if(this.filterValueList[cnt] != row  && this.filterValueList[cnt].indexOf(x[row]) !== -1 ) {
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
              cnt++;
          }
          // console.log("====================",flag, x);
          if(flag) {
            loc.push(x);
          }
      });
      return loc;
    }

    changedMainValue(value, filterValue) {

      if(!this.common.isEmpty(this.locationData.data[this.locationData.key]) && !this.common.isEmpty(this.locationData.data[this.locationData.key].locations)) {
        let loc = [];
        this.lastData = [];

        // console.log("sadasdasdasdasdasd asddasdasd asasddsa",loc);
        this.lastData = this.getFilteredData(this.locationData.data[this.locationData.key].locations);
        // this.geograph(this.lastData);
        this.changeAdditionalData()
      }
    }
    changeAdditionalData(){
        console.log("dasdasdasasd asasdsad", this.checkBoxListValue);
        if(!this.common.isEmpty(this.locationData)) {
            let data  = this.locationData.data[this.locationData.key];
            let addtionalData = [];
            for (let i = 0; i < this.checkBoxList.length; i++) {
                if(this.checkBoxListValue[i] != this.checkBoxList[i]) {
                  if(this.checkBoxListValue[i] === true) {
                    if(data["add_checkbox"].indexOf(this.checkBoxList[i]) !==-1) {
                        if(this.locationData.data[this.checkBoxList[i]]) {
                          addtionalData = addtionalData.concat(this.locationData.data[this.checkBoxList[i]]);
                          console.log("asd sadsad assdsa hhhhhhh1111111111111",addtionalData, this.locationData.data[this.checkBoxList[i]]);
                        }
                    }
                  } else {

                  }

                }
            }

            let allData =  this.lastData.concat(addtionalData);
            // let filData = this.getFilteredData(allData);
            console.log("asd sadsad assdsa hhhhhhh",allData);
            this.geograph(allData);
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
        let div = d3.select("body").append("div")
            .attr("id", "tooltip2")
            .style("color", "#fff")
            .style("border-radius", "3px")
            .style("box-shadow", "0px 0px 2px 0px #a6a6a6")
            .style("position", "absolute")
            .style("opacity", 0)
            .style('z-index','99999');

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
         .on("mouseover", function(d:any) {
                let htmlContent = '<table class="ui celled striped table maptooltip">';
                let keysArr = [];
                let valuesArr = [];
                let city = "";

                if(d.city){
                    city = d.city;
                }else {
                    city = '-'
                }

                htmlContent += '<thead><th colspan="2"><span class="reddot"></span><span class="cityText">'+ city +'</span></th></thead>';

                for(let key in d){
                  if(d[key] != "" && key != 'city' && key != "latitude" && key != "longitude"){
                    let newKey = key.split('_').join(' ');
                    keysArr.push(newKey.charAt(0).toUpperCase() + newKey.slice(1));
                    if(Array.isArray(d[key])){
                      valuesArr.push(d[key].toString());
                    } else {
                      valuesArr.push(d[key])
                    }

                  }
                }

                if(keysArr.length){
                  htmlContent += '<tbody>';
                  let index = 0;
                  keysArr.forEach(element => {
                    htmlContent += '<tr><td>'+element+'</td><td>'+valuesArr[index]+'</td>                    </tr>';
                    index++;
                  });
                  htmlContent += '<tbody>';
                }

                // var city;
                // var product;
                // var region;
                // var total_mrc;
                // var country_code;
                // if(d.city){
                //     city = d.city;
                // }else {
                //     city = '-'
                // }
                // if(d.product){
                //     product = d.product;
                // }else {
                //     product = '-'
                // }
                // if(d.region){
                //     region = d.region;
                // }else {
                //     region ='-'
                // }
                // if(d.total_mrc){
                //     total_mrc = d.total_mrc;
                // }else {
                //     total_mrc = '-';
                // }
                // if(d.country_code){
                //     country_code = d.country_code;
                // }else {
                //     country_code = '-';
                // }


              div.transition()
                  .duration(200)
                  .style("opacity", 1);
              // div.html('<table class="ui celled striped table maptooltip"><thead><tr><th colspan="2"><span class="reddot"></span><span class="cityText">'+ city +'</span></th></tr></thead><tbody><tr><td>Product</td><td>'+product+'</td></tr><tr><td>Region</td><td>'+region+'</td></tr><tr><td>Total MRC</td><td>'+total_mrc+'</td></tr><tr><td>Country Code</td><td>'+country_code+'</td></tr></table>')
              div.html(htmlContent)
                  .style("left", (d3.event.pageX + 15) + "px")
                  .style("top", (d3.event.pageY - 10) + "px");
              })
            .on("mouseout", function(d) {
                div.transition()
                    .duration(500)
                    .style("opacity", 0);
                    // .html("");
            })
         .attr("r", 3)
         .style("fill", "#fff")
         .style("stroke" , "#e13a65")
         .style('stroke-width','2px')
         .style("cursor" , "pointer")
    }

    d3.json("/assets/js/world-110m2.json").then(function(us:any){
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
