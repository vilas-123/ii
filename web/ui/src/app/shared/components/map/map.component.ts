import { Component, OnInit, Input, SimpleChanges} from '@angular/core';
import { map } from 'rxjs/operators';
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
    fffff;
    @Input() locationData: any;
    constructor(private common : CommonServiceService) { }

    ngOnInit() {
    }

    ngAfterContentInit() {
      d3.select('#p').style('color', 'red');
    }

    ngOnChanges(changes: SimpleChanges){
        console.log("in mappp",changes);
        if(!this.common.isEmpty(this.locationData) && !this.common.isEmpty(this.locationData.data)) {
            this.createFilters(this.locationData.data[this.locationData.key]);
        }
        // console.log('locationData',this.locationData);
    }
    trackByIndex(index: number, obj: any): any {
      return index;
    }

    createFilters(data:any) {
        let filerts = [];
            if( !this.common.isEmpty(data.filters)){
                for(let subrow in data.filters) {
                  filerts.push(subrow);
                }

                this.filterList = Object.assign([], filerts);
                this.filterValueList = Object.assign([], filerts);;
                this.fitersObj = data.filters;
                this.fffff = "Internet Access Service";
                // console.log("asdasdasdasdadsasdf difihgsdfiugh jkdfshglkjsdf kjlsdgh",this.filterList);

                this.changedMainValue("asdsad", this.filterList[0]);
            }
    }

    changedMainValue(value, filterValue) {

      if(!this.common.isEmpty(this.locationData.data[this.locationData.key]) && !this.common.isEmpty(this.locationData.data[this.locationData.key].locations)) {
        let loc = [];
        let index = this.locationData.data[this.locationData.key].locations.map(x => {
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
        // console.log("sadasdasdasdasdasd asddasdasd asasddsa",loc);
        this.geograph(loc);
      }
    }


    geograph(data){
      let width = "100%",height = 700;

      let projection = d3.geoMercator()
          .center([0, 5 ])
          .scale(100);

      let path = d3.geoPath().projection(projection);
      document.getElementById('geographical_presence_graph').innerHTML = "";
      let svg = d3.select("#geographical_presence_graph").append("svg")
        .attr("width", width)
        .attr("height", height);

    var g = svg.append("g");

        // Define the div for the tooltip
        let div = d3.select("body").append("div")
            .attr("class", "tooltip2")
            .style("color", "#222")
            .style("background", "#000")
            .style("border-radius", "3px")
            .style("box-shadow", "0px 0px 2px 0px #a6a6a6")
            .style("padding", ".2em")
            .style("text-shadow", "#f5f5f5 0 1px 0")
            .style("position", "absolute")
            .style("opacity", 0);
      console.log("hgfhgdfjh dfjhfgjhdfgdhg");

    d3.json("/assets/js/world-110m2.json").then(function(us:any){

      g.selectAll("path")
            .data(object(us, us.objects.countries).geometries)
            .enter()
            .append("path").style("fill","#0f71bb").style("stroke", "#71afb8")
            .attr("d", path);

          g.selectAll("circle")
             .data(data)

             .enter()
             .append("circle")
             .attr("cx", function(d) {
                     return projection([d.longitude, d.latitude])[0];
             })
             .attr("cy", function(d) {
                     return projection([d.longitude, d.latitude])[1];
             })
             .on("mouseover", function(d) {
                  div.transition()
                      .duration(200)
                      .style("opacity", .9);
                  div.html('<table class="ui celled striped table"><thead><tr><th colspan="2">'+d.city+'</th></tr></thead><tbody><tr><td>Product</td><td>'+d.product+'</td></tr><tr><td>Region</td><td>'+d.region+'</td></tr><tr><td>Total MRC</td><td>'+d.total_mrc+'</td></tr><tr><td>Country Code</td><td>'+d.country_code+'</td></tr></table>')
                      .style("left", (d3.event.pageX) + "px")
                      .style("top", (d3.event.pageY - 28) + "px");
                  })
              .on("mouseout", function(d) {
                  div.transition()
                      .duration(500)
                      .style("opacity", 0);
              })
             .attr("r", 7)
             .style("fill", "#e13a65")
             .style("stroke" , "#7cb5ec")
             .style("cursor" , "pointer");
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
