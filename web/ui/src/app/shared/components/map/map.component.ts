import { Component, OnInit} from '@angular/core';
import { map } from 'rxjs/operators';
import * as d3 from 'd3';

@Component({
  selector: 'app-map',
  templateUrl: './map.component.html',
  styleUrls: ['./map.component.css']
})
export class MapComponent implements OnInit {

    title ="map cmp"
    data = {
      "source_name": "kable",
      "company_id": "Y2F0ZXJwaWxsYXIgaW5jLl9kZWVyZmllbGRfdW5pdGVkIHN0YXRlcyBvZiBhbWVyaWNh",
      "company_name": "caterpillar inc.",
      "geographic_presence_data": {
        "company_data": {
          "Europe": [
            {
              "count": "0",
              "code": "FR",
              "name": "France",
              "longitude": "1.8883335",
              "latitude": "46.603354",
              "actual_name": "France",
              "continent": "Europe"
            },
            {
              "count": "2",
              "code": "DE",
              "name": "Germany (2)",
              "longitude": "10.4234469",
              "latitude": "51.0834196",
              "actual_name": "Germany",
              "continent": "Europe"
            },
            {
              "count": "1",
              "code": "BE",
              "name": "Belgium (1)",
              "longitude": "4.66696",
              "latitude": "50.6407351",
              "actual_name": "Belgium",
              "continent": "Europe"
            },
            {
              "count": "0",
              "code": "LU",
              "name": "Luxembourg",
              "longitude": "6.1296751",
              "latitude": "49.8158683",
              "actual_name": "Luxembourg",
              "continent": "Europe"
            },
            {
              "count": "1",
              "code": "CH",
              "name": "Switzerland (1)",
              "longitude": "8.2319736",
              "latitude": "46.7985624",
              "actual_name": "Switzerland",
              "continent": "Europe"
            },
            {
              "count": "4",
              "code": "GB",
              "name": "United Kingdom (4)",
              "longitude": "-3.2765753",
              "latitude": "54.7023545",
              "actual_name": "United Kingdom",
              "continent": "Europe"
            },
            {
              "count": "0",
              "code": "IE",
              "name": "Ireland",
              "longitude": "-7.9794599",
              "latitude": "52.865196",
              "actual_name": "Ireland",
              "continent": "Europe"
            },
            {
              "count": "2",
              "code": "SE",
              "name": "Sweden (2)",
              "longitude": "14.5208584",
              "latitude": "59.6749712",
              "actual_name": "Sweden",
              "continent": "Europe"
            }
          ],
          "Oceania": [
            {
              "count": "1",
              "code": "NZ",
              "name": "New Zealand (1)",
              "longitude": "172.8344077",
              "latitude": "-41.5000831",
              "actual_name": "New Zealand",
              "continent": "Oceania"
            },
            {
              "count": "1",
              "code": "AU",
              "name": "Australia (1)",
              "longitude": "134.755",
              "latitude": "-24.7761086",
              "actual_name": "Australia",
              "continent": "Oceania"
            }
          ],
          "source_link": [
            "http://www.caterpillar.com/en/careers/career-areas/dealer-technician/education/thinkbig-technicianeducation/locations.html",
            "https://craft.co/caterpillar",
            "http://excel",
            ""
          ],
          "Africa": [
            {
              "count": "0",
              "code": "ZA",
              "name": "South Africa",
              "longitude": "24.991639",
              "latitude": "-28.8166236",
              "actual_name": "South Africa",
              "continent": "Africa"
            }
          ],
          "Asia": [
            {
              "count": "1",
              "code": "CN",
              "name": "China (1)",
              "longitude": "104.999927",
              "latitude": "35.000074",
              "actual_name": "China",
              "continent": "Asia"
            },
            {
              "count": "0",
              "code": "GE",
              "name": "Georgia",
              "longitude": "-83.1137366",
              "latitude": "32.3293809",
              "actual_name": "Georgia",
              "continent": "Asia"
            },
            {
              "count": "0",
              "code": "IN",
              "name": "India",
              "longitude": "78.6677428",
              "latitude": "22.3511148",
              "actual_name": "India",
              "continent": "Asia"
            },
            {
              "count": "1",
              "code": "JP",
              "name": "Japan (1)",
              "longitude": "139.2394179",
              "latitude": "36.5748441",
              "actual_name": "Japan",
              "continent": "Asia"
            },
            {
              "count": "0",
              "code": "HK",
              "name": "Hong Kong",
              "longitude": "114.1628131",
              "latitude": "22.2793278",
              "actual_name": "Hong Kong",
              "continent": "Asia"
            },
            {
              "count": "0",
              "code": "LK",
              "name": "Sri Lanka",
              "longitude": "80.7038245875",
              "latitude": "7.878",
              "actual_name": "Sri Lanka",
              "continent": "Asia"
            },
            {
              "count": "0",
              "code": "TH",
              "name": "Thailand",
              "longitude": "100.83273",
              "latitude": "14.8971921",
              "actual_name": "Thailand",
              "continent": "Asia"
            },
            {
              "count": "0",
              "code": "AE",
              "name": "United Arab Emirates",
              "longitude": "53.9994829",
              "latitude": "24.0002488",
              "actual_name": "United Arab Emirates",
              "continent": "Asia"
            },
            {
              "count": "1",
              "code": "SG",
              "name": "Singapore (1)",
              "longitude": "103.8520359",
              "latitude": "1.2904753",
              "actual_name": "Singapore",
              "continent": "Asia"
            },
            {
              "count": "0",
              "code": "MY",
              "name": "Malaysia",
              "longitude": "112.8471939",
              "latitude": "2.3923759",
              "actual_name": "Malaysia",
              "continent": "Asia"
            }
          ],
          "North America": [
            {
              "count": "2",
              "code": "CA",
              "name": "Canada (2)",
              "longitude": "-107.9917071",
              "latitude": "61.0666922",
              "actual_name": "Canada",
              "continent": "North America"
            },
            {
              "count": "0",
              "code": "PA",
              "name": "Panama",
              "longitude": "-81.3066246",
              "latitude": "8.3096067",
              "actual_name": "Panama",
              "continent": "North America"
            },
            {
              "count": "1",
              "code": "MX",
              "name": "Mexico (1)",
              "longitude": "-99.1333416",
              "latitude": "19.4326009",
              "actual_name": "Mexico",
              "continent": "North America"
            },
            {
              "count": "3",
              "code": "US",
              "name": "United States (3)",
              "longitude": "-100.4458825",
              "latitude": "39.7837304",
              "actual_name": "United States",
              "continent": "North America"
            },
            {
              "count": "0",
              "code": "DO",
              "name": "Dominican Republic",
              "longitude": "-70.3028026",
              "latitude": "19.0974031",
              "actual_name": "Dominican Republic",
              "continent": "North America"
            }
          ],
          "South America": [
            {
              "count": "0",
              "code": "CL",
              "name": "Chile",
              "longitude": "-71.3187697",
              "latitude": "-31.7613365",
              "actual_name": "Chile",
              "continent": "South America"
            },
            {
              "count": "0",
              "code": "EC",
              "name": "Ecuador",
              "longitude": "-79.3666965",
              "latitude": "-1.3397668",
              "actual_name": "Ecuador",
              "continent": "South America"
            },
            {
              "count": "0",
              "code": "PE",
              "name": "Peru",
              "longitude": "-75.0458515",
              "latitude": "-6.8699697",
              "actual_name": "Peru",
              "continent": "South America"
            },
            {
              "count": "0",
              "code": "BR",
              "name": "Brazil",
              "longitude": "-53.2",
              "latitude": "-10.3333333",
              "actual_name": "Brazil",
              "continent": "South America"
            }
          ]
        }
      },
      "crawled_timestamp": "1536052641787"
    }

    constructor() { }

    ngOnInit() {
    }

    ngAfterContentInit() {
      d3.select('#p').style('color', 'red');
      this.createGeographData(this.data.geographic_presence_data.company_data);
    }

    createGeographData(data){
      console.log('geo_data++++++++++++++++', data);

      var graph = []

      for(const key in data){
          var graph_data = {};

          if(key != 'Other' && key.trim() != "source_link"){
              if (data[key] && data[key] !== "") {
                for(const sub_key in data[key]){
                    graph.push({'name':data[key][sub_key].name, 'code':data[key][sub_key].code, 'latitude':data[key][sub_key].latitude, 'longitude':data[key][sub_key].longitude});
                }
              }


          }
          //  else {
          //     if(key == "source_link") {
          //           if(data[key]){
          //             //console.log(data[key]);
          //             setSource('sec8',data[key]);
          //         }
          //     }
          // }
      }
      this.geograph(graph);
    }

    geograph(data){
      console.log('geo data',data);

    //  console.log("++++++",data);


    var width = '100%',
    height = 400;

    var projection = d3.geoMercator()
    .center([0, 5 ])
    .scale(100)
    //.rotate([-180,0]);

    var svg = d3.select('#geographical_presence_graph').append('svg')
    .attr("width", width)
    .attr("height", height);

    // Define the div for the tooltip
    var div = d3.select("body").append("div")
    .attr("class", "tooltip2")
    .style("opacity", 0);

    var path = d3.geoPath()
    .projection(projection);

    var g = svg.append("g");
      
    // load and display the World
    // d3.json('assets/js/world-110m2.json', (error, topology) => {

    // // console.log("-----",topology);
    // // load and display the cities

    // g.selectAll("path")
    // .data(topojson.object(topology, topology.objects.countries)
    //     .geometries)
    // .enter()
    // .append("path")
    // .attr("d", path);

    // g.selectAll("circle")
    //   .data(data)

    //   .enter()
    //   //.append("a")
    //   //   .attr("xlink:href", function(d) {
    //   //     return "https://www.google.com/search?q="+d.city;}
    //   //   )
    //   .append("circle")
    //   .attr("cx", function(d) {
    //           return projection([d.longitude, d.latitude])[0];
    //   })
    //   .attr("cy", function(d) {
    //           return projection([d.longitude, d.latitude])[1];
    //   })
    //   .on("mouseover", function(d) {
    //       div.transition()
    //           .duration(200)
    //           .style("opacity", .9);
    //       div	.html("Presence:" + "<br/>"  + d.name)
    //           .style("left", (d3.event.pageX) + "px")
    //           .style("top", (d3.event.pageY - 28) + "px");
    //       })
    //   .on("mouseout", function(d) {
    //       div.transition()
    //           .duration(500)
    //           .style("opacity", 0);
    //   })
    //   .attr("r", 7)
    //   .style("fill", "rgba(124,181,236,0.5)")
    //   .style("stroke" , "#7cb5ec");
    //   // console.log("+++",data)

    // });


    // zoom and pan
    var zoom = d3.zoom()
    .on("zoom",function() {
      g.attr("transform","translate("+
          d3.event.translate.join(",")+")scale("+d3.event.scale+")");
      g.selectAll("circle")
          .attr("d", path.projection(projection));
      g.selectAll("path")
          .attr("d", path.projection(projection));
    });


    svg.call(zoom)
  } 
}