var serverIp = '';
var serverPort = '';
var username = '';
var bot_id_name = "";


$.ajax({
    type: 'GET',
    url: '../ui_config.json',
    dataType: 'json',
    success: function(config) {
        serverIp = config.serverip;
        serverPort = config.serverport;
        username = config.bot_name;
    },
    async: false
});
console.log("serverIp", serverPort)
var serverUrl = "http://" + serverIp + ":" + serverPort;
var socket = io.connect(serverUrl);

var stats = {status: false, nlpbot: 0, bot: 0};
var myId = '';



 // swapnilg overview


function heading_processor(key){
       split_list = [];
       split_list = key.split("_");
       final_key = "";
       if(split_list){
            for (var i in split_list){
               f= split_list[i].charAt(0).toUpperCase() + split_list[i].slice(1);
               final_key += f + " ";
            }
       }
       return final_key;
   }







function CreateProfileHtml(data){

// data = {"info":{"profile":{"name":"Greg Bisset","company":"","exec_summary":"Greg joined InvoCare as NSW Funerals General Manager in January 2008, was promoted to National Funerals General Manager in March 2009, and appointed COO Australia in January 2012.","influencer":0,"position":"Chief Operating Officer Australia at InvoCare Limited","img_url":"https://media.licdn.com/mpr/mpr/shrinknp_400_400/AAEAAQAAAAAAAAe8AAAAJGM1NjEwOGI5LWZiZGYtNDUwYS1iNzljLWM5ODY1MTZkNDFiYw.jpg"},"interests":{"schools":[{"link":"/school/19873/?legacySchoolId=19873","name":"Stellenbosch University"},{"link":"/school/19875/?legacySchoolId=19875","name":"University of Cape Town"},{"link":"/school/19881/?legacySchoolId=19881","name":"University of South Africa/Universiteit van Suid-Afrika"}],"companies":[{"link":"/company-beta/82883/","name":"InvoCare"},{"link":"/company-beta/819966/","name":"Trak Recruiting"}],"groups":[{"link":"/groups/60855","name":"Retail Industry Professionals Group"},{"link":"/groups/86057","name":"Retail Industry Professionals Worldwide"},{"link":"/groups/1775767","name":"Australasian Retail Professionals (Australia, New Zealand, Asia Pacific)"}],"influencers":[{"link":"/in/hadenjeff/","name":"Jeff Haden"},{"link":"/in/mdell/","name":"Michael Dell"},{"link":"/in/markvhurd/","name":"Mark V. Hurd"},{"link":"/in/andrewflipfilipowski/","name":"Andrew 'Flip' Filipowski"},{"link":"/in/iamjoshjames/","name":"Josh James"},{"link":"/in/kevjohns/","name":"Kevin Johnson"}]},"skills":["Customer Service","People Management","Team Leadership","Executive Management","Operations Management","Change Leadership","Digital Strategy","Service Delivery","Corporate Branding","Organizational Change"],"company_overview":{"website":"www.invocare.com.au","founded":"","description":"InvoCare is a provider of funeral services. The company owns and operates private cemeteries and crematoria. InvoCare operates through several brands including Blackwell Funerals, Guardian Funerals, George Hartnett Funerals, Le Pine, Purslowe Funerals, Simplicity Funerals and White Lady Funerals. The company operates in Australia, Singapore, China, Hong Kong and New Zealand. It is headquartered in North Sydney, Australia.","revenue":"335","employees":"1,566","headquarter":"North Sydney, Australia","summarized_description":"InvoCare operates through several brands including Blackwell Funerals, Guardian Funerals, George Hartnett Funerals, Le Pine, Purslowe Funerals, Simplicity Funerals and White Lady Funerals. The company operates in Australia, Singapore, China, Hong Kong and New Zealand.","address":"Level 2, 40 Miller Street, North Sydney, Australia, 2060","geographic_presence":"Located in Australia","industry_type":"","class":""},"experience":[{"position":"Chief Operating Officer","company":"InvoCare Ltd","period":"9 yrs 6 mos","year":"Jan 2008 - Present"},{"position":"GM Northern District & NZ","company":"Country Road","period":"3 yrs 11 mos","year":"Jan 2004 - Dec 2007"},{"position":"Senior Business Development Manager","company":"M. H. Alshaya Co.","period":"5 yrs","year":"Jul 1998 - Jul 2003"},{"position":"Senior Manager Operations","company":"Woolworths Limited, South Africa","period":"13 yrs 4 mos","year":"Jan 1985 - May 1998"}],"contact":{"website":["http://www.oracle.com"],"twitter_id":["gregbisset"],"linkedin":"gregbisset","email":"mark@oracle.com"},"membership":[{"position":"Board of Directors","company":"Vantiv","period":"1 yrs 6 mos","year":"2016 - Present"},{"position":"Board of Directors","company":"The Leonardo","period":"4 yrs 6 mos","year":"2013 - Present"},{"position":"Vice Chairman and Trustee","company":"Utah Technology Council (UTC)","period":"11 yrs 6 mos","year":"2006 - Present"},{"position":"Board of Directors","company":"Infopia, Inc.","period":"3 yrs","year":"2006 - 2009"},{"position":"Board of Directors","company":"Altiris","period":"3 yrs","year":"2004 - 2007"}],"existing_customer":[false],"twitter_details":{"most_retweeted":{"@DFID_UK":3,"@SueDHellmann":5,"@Rotary":3,"@gatesfoundation":35,"@nothingbutnets":3,"@HansRosling":4,"@NickKristof":3,"@melindagates":21,"@CerrJ":3,"@ONECampaign":11},"friends_count":"183","hashtags_most_used":{"#teachers":12,"#givingtuesday":10,"#ted":16,"#mdgs":13,"#tbt":15,"#polio":32,"#endpolio":33,"#askbillg":27,"#billsletter":11,"#foreignaid":11},"followers_count":"36546725","location":"Seattle, WA","tweets":[{"tweet":"Congrats, @Venuseswilliams and @rogerfederer! Looking forward to a great weekend of tennis ahead. #Wimbledon","time":"2017-07-14 20:40:31"},{"tweet":"Progress can be hard to see. This #dataviz makes it easy... https://t.co/ntUZUEwL09","time":"2017-05-04 16:36:00"},{"tweet":"On my most recent visit to India, I made a #VR video about an amazing undertaking: https://t.co/75AT9frUja https://t.co/aLHhkAnvyK","time":"2017-04-26 02:03:02"},{"tweet":"This is progress...The malaria death rate in sub-Saharan Africa fell by 57% between 2000 and 2015. #WorldMalariaDay https://t.co/Xdbdog4BeA","time":"2017-04-25 05:02:00"},{"tweet":"I loved meeting these young people who are so passionate about fighting poverty: https://t.co/seVQ8dr7KA #BigDebate https://t.co/CUgkXG7NLE","time":"2017-04-20 18:05:31"},{"tweet":"I'm excited to be in London talking about the importance of #UKAid in making the world a safer, healthier place:... https://t.co/9bbZQVfEP5","time":"2017-04-19 21:56:48"},{"tweet":"At first glance, it's easy to miss the impact new innovations can have on the world. But look again--in #VR:... https://t.co/z2rV8Bg90Y","time":"2017-04-11 12:07:02"},{"tweet":"I'm excited about the potential of VR and I'll be sharing what I learn in my travels on a new #GearVR channel:... https://t.co/QT0DSEEHYn","time":"2017-04-09 20:12:01"},{"tweet":"I've been preparing for this moment my entire life: https://t.co/PMS8uhbJeG #TBT https://t.co/Dy4RiH6T6F","time":"2017-04-06 12:42:01"},{"tweet":"TB is not a disease of the past, but if the world works together to fight it, I have no doubt it can be. #WorldTBDay https://t.co/tqVs5EUDRV","time":"2017-03-24 12:03:00"}],"twitter_name":"Bill Gates"},"news":[{"publish_date":"17 Jul 21:53 PM","link":"https://in.news.yahoo.com/elon-musk-robots-able-everything-162324788.html","heading":"Elon Musk: ‘Robots will be able to do everything better than us’ CNBC via Yahoo News India17 Jul 21:53 PM","sort_date":"20170717","description":"And in the big picture, robots taking over jobs can be a good thing, says Microsoft co-founder Bill Gates, speaking alongside his billionaire buddy Warren Buffett at Columbia ... "},{"publish_date":"12 Jul 18:00 PM","link":"https://in.news.yahoo.com/microsoft-forming-grand-army-experts-123000075.html","heading":"Microsoft is forming a grand army of experts in the artificial intelligence wars with Google, Facebook, and Amazon Business Insider via Yahoo News India12 Jul 18:00 PM","sort_date":"20170712","description":"\"A lot of [Microsoft's AI priorities] draw on the original vision from [Microsoft co-founders] Bill Gates and Paul Allen,\" says Horvitz. (Microsoft Cortana's ... "},{"publish_date":"06 Jul 03:55 AM","link":"https://in.news.yahoo.com/15-predictions-bill-gates-made-222515359.html","heading":"Here Are 15 Predictions Bill Gates Made In 1999 That Are Now True International Business Times via Yahoo News India06 Jul 03:55 AM","sort_date":"20170706","description":"Microsoft co-founder and philanthropist Bill Gates wrote a book in 1999, \"Business @ the Speed of Thought,\" in which he made 15 predictions about the future. Markus Kirjonen ... "},{"publish_date":"30 Jun 19:10 PM","link":"https://finance.yahoo.com/news/billionaires-were-kids-apos-buffett-134018796.html","heading":"When billionaires were kids: Here's what Buffett, Gates and others wanted to be when they grew up CNBC via Yahoo Finance30 Jun 19:10 PM","sort_date":"20170630","description":"Bill Gates Co-founder of Microsoft Net worth: $89.2 billion, according to Forbes Bill Gates is the richest man in the world, according to Forbes. As the co-founder ... "},{"publish_date":"30 Jun 22:42 PM","link":"https://finance.yahoo.com/news/no-1-personality-trait-highly-171240167.html","heading":"The No. 1 personality trait for highly successful people across 8 industries CNBC via Yahoo Finance30 Jun 22:42 PM","sort_date":"20170630","description":"Microsoft's CEO Satya Nadella ranked first, followed by Microsoft founder Bill Gates and Facebook CEO Mark Zuckerberg. Additionally, Paysa used Watson to analyze ... "}],"education":[{"institute":"University of Cape Town","specialization":"Marketing","degree":"B. BusSc","year":"1978 - 1982"},{"institute":"Stellenbosch University/Universiteit Stellenbosch","specialization":"Project Management, Economics, Marketing","degree":"MBA","year":"1995 - 1997"},{"institute":"University of South Africa","specialization":"Economics","degree":"Hons B. Com","year":"1986 - 1987"}],"honors":[{"date":" 2012","source":"Asia Funeral Expo","description":"","title":"Asia Funeral Expo Innovation Award "},{"date":" 2010","source":"Australian Lions Drug Awareness Foundation","description":"","title":"James McLardie Award "}],"publications":[{"date":" 1992","publisher":"University of Stellenbosch","link":"http://books.google.com.au/books?id=f_ICHAAACAAJ&dq=greg+bisset+project+management&hl=en&sa=X&ei=7Ft2UcqdEsWjiAfr_IDoCA&sqi=2&ved=0CDoQ6AEwAA","title":"The Implementation of Project Management Within a Retail Environment"}]},"company":"invocare limited","name":"Greg Bisset"};
    if(checkObject(data) && checkObject(data.info)){
        console.log('asdasdsad');
        if(checkObject(data.info.profile))
            profileInfoHtml(data.info.profile);

        profileSection(data.info);

        if(checkObject(data.info.company_overview)){

            createOverviewHtml(data.info.company_overview,data.company);
        } else{
            $('#overview_div').hide();
        }
        if(data.info.existing_customer){
            createExistingCustomerHtml(data.info.existing_customer);
        }
        if(data.info.experience){
            createChartData(data.info.experience);
        }
        if(data.ppt_link){
            createDownloadLink(data.ppt_link);
        }

    }

}

function getDate(str){
    var new_str = str.split(" ")
    if (new_str.length === 2){
       str = new_str[0] + " 1 " + new_str[1]
    }
    var sdate =  new Date(Date.parse(str));
    return sdate;
}

function createChartData(experiance){
    var data = [];
    var category = [];
    for(var row in experiance){
        experiance[row].year = experiance[row].year.toLowerCase();
		if (experiance[row].year.indexOf('\u2013') !== -1){
			var dur  = experiance[row].year.split('\u2013');
		}else{
			var dur  = experiance[row].year.split('-');
		}
		if (dur.length === 2){
			dur[0] = dur[0].trim()
			dur[1] = dur[1].trim()
		}
        if((dur) && (dur.indexOf("unknown") === -1)){
            var from  = getDate(dur[0].trim());
            var to  = new Date();
            if(dur[1].trim().indexOf("present") === -1)
            {
                to  = getDate(dur[1].trim());
            }
            data.push({'name':experiance[row].company,'intervals':[{ 'from':from,'to':to,'label':experiance[row].position}]});
            // console.log({'name':experiance[row].company,'intervals':[{ 'from':from,'to':to,'label':experiance[row].position}]});
            // console.log(experiance[row].company);
            category.push(experiance[row].company);
        }

    }
    //console.log("data",data);
    createExperianceChart(data, category);
}


function createExperianceChart(tasks, category){

		   	// Define tasks
		   	//var tasks = [{
		   	//    name: 'Category 1',
		   	//    intervals: [{ // From-To pairs
		   	//        from: 2010,
		   	//        to: 2015,
		   	//        label: 'Category 1'
		   	//    }]
		   	//}, {
		   	//    name: 'Category 2- Should be null',
		   	//    intervals: [{ // From-To pairs
		   	//        from:2010,
		   	//        to: 2010,
		   	//        label: 'Category 2- Should be null'
		   	//    }]
		   	//}, {
		   	//    name: 'Category 3',
		   	//    intervals: [{ // From-To pairs
		   	//        from: 2011,
		   	//        to: 2012,
		   	//        label: 'Category 3'
		   	//    }, {
		   	//        from: 2013,
		   	//        to: 2015,
		   	//        label: 'Category 3'
		   	//    }]
		   	//}, {
		   	//    name: 'Category 4',
		   	//    intervals: [{ // From-To pairs
		   	//        from: 2013,
		   	//        to: 2015,
		   	//        label: 'Category 4'
		   	//    }]
		   	//}, {
		   	//    name: 'Category 5',
		   	//    intervals: [{ // From-To pairs
		   	//        from: 2013,
		   	//        to: 2014,
		   	//        label: 'Category 5'
		   	//    }, {
		   	//        from: 2015,
		   	//        to: 2015,
		   	//        label: 'Category 5'
		   	//    }]
		   	//},
		   	//];

		   	// Define milestones
		   	/*var milestones = [{
		   	    name: 'Get to bed',
		   	    time: Date.UTC(0, 0, 0, 22),
		   	    task: 1,
		   	    marker: {
		   	        symbol: 'triangle',
		   	        lineWidth: 1,
		   	        lineColor: 'black',
		   	        radius: 8
		   	    }
		   	}];
				*/
		   	// re-structure the tasks into line seriesvar series = [];
		   	var series = [];
		   	$.each(tasks.reverse(), function(i, task) {
		   	    var item = {
		   	        name: task.name,
		   	        data: []
		   	    };
		   	    $.each(task.intervals, function(j, interval) {
		   	        item.data.push({
		   	            x: interval.from,
		   	            y: i,

		   	            label: interval.label,
		   	            from: interval.from,
		   	            to: interval.to
		   	        }, {
		   	            x: interval.to,
		   	            y: i,
		   	            from: interval.from,
		   	            to: interval.to
		   	        });

		   	        // add a null value between intervals
		   	        if (task.intervals[j + 1]) {
		   	            item.data.push(
		   	                [(interval.to + task.intervals[j + 1].from) / 2, null]
		   	            );
		   	        }

		   	    });

		   	    series.push(item);
		   	});
		   	// create the chart
		   	var chart = new Highcharts.Chart({
		   	    chart: {
		   	        renderTo: 'container',
                    height:400
		   	    },

		   	    title: {
		   	        text: 'Experience'
		   	    },

		   	    xAxis: {
		   	        type: 'datetime',
                    lineColor: '#76797b'
		   	    },

		   	    yAxis: {

		            categories: category.reverse(),
		   	        tickInterval: 1,
		   	        tickPixelInterval: 1,
                     gridLineWidth: 1,
                     gridLineColor:"#76797b",
		   	        labels: {
                        enabled:false,
		   	            style: {
		   	                color: '#525151',
		   	                font: '12px Helvetica',
		   	                fontWeight: 'bold'
		   	            },
		   	           /* formatter: function() {
		   	                if (tasks[this.value]) {
		   	                    return tasks[this.value].name;
		   	                }
		   	            }*/
		   	        },

		   	        startOnTick: true,
		   	        endOnTick: true,
		   	        title: {
		   	            text: ''
		   	        },
		   	        minPadding: 0.2,
		   	        maxPadding: 0.2,
		               fontSize:'15px'

		   	    },

		   	     legend:{
                    enabled:false
                },
                credits: {
                    enabled: false
                },
                 tooltip: {
		   	        formatter: function() {
		   	            return '<b>'+ tasks[this.point.y].intervals[0].label    + '</b><br/>' +
		   	                Highcharts.dateFormat('%d-%m-%Y', this.point.options.from)  +
		   	                ' - ' + Highcharts.dateFormat('%d-%m-%Y', this.point.options.to);
		   	        }
		   	    },

		   	    plotOptions: {
		   	        line: {
		   	            lineWidth: 10,
		   	            marker: {
		   	                enabled: false
		   	            },
		   	            dataLabels: {
		   	                enabled: true,
		   	                align: 'left',
		   	                formatter: function() {
		   	                    return tasks[this.y].name ;
		   	                }
		   	            }
		   	        }
		   	    },

		   	    series: series

		   	},function(chart){

                $("#container .highcharts-data-labels").each(function( index ) {

                    $(this).children()[1].remove();

                });

            });

}


function createExistingCustomerHtml(exists){

    $('#existing_customer').html('<li><i class="fa fa-caret-right"></i> <b>Existing Customer:</b>&nbsp;<span style="text-transform: capitalize">'+exists+'<span></li>');
}


function createOverviewHtml(overview,company){
    $('#overview_main').show();
    if(checkObject(overview)){

        if(company)
            $('#overview_title').html('<span>'+company+'&nbsp;Overview<span>');
        if(overview.description){
            $('#overview_desc').html(overview.description);
        } else {
            $('#overview_desc').html("N.A");
        }
        if(overview.employees){
           var html = '<img src="images/dia3.png"/>';
				html += '<h3 >'+overview.employees+'</h3>';
				html += '<h4>Employees</h4>';
            $('#overview_employee').html(html);
        }
        if(overview.headquarter){

            var html = '<img src="images/dia1.png"/>';
					html += '<h3>'+overview.headquarter+'</h3>';
					html += '<h4>Headquarter</h4>';
            $('#overview_head').html(html);
        }
        if(checkObject(overview.revenue)){

                var html = '<img src="images/dia2.png"/>';
						html += '<h3>'+overview.key_financials.revenue+'</h3>';
						html += '<h4>Revenue</h4>';
                $('#overview_revenue').html(html);


        }

    }

}

function profileSection(info){



    var html  = '';
    var cnt = 0;
     var div_class = 'col-lg-6 col-md-6 col-sm-6';
    html+= '<div class="row row-eq-height">';
        if(checkObject(info.membership)) {
            if(!checkObject(info.twitter_details) && !checkObject(info.news) && !checkObject(info.education) && !checkObject(info.skills)){
                div_class = 'col-lg-12 col-md-12 col-sm-12';
            }
            html += createSectionMembership(info.membership, div_class);
            cnt++;
        }
        if(checkObject(info.education)){
            console.log("cnnt",cnt);
            if(cnt==0 && !checkObject(info.skills)){
                div_class = 'col-lg-12 col-md-12 col-sm-12';
            }
            html += createSectionEducationDetails(info.education, div_class);
            cnt++;
        }
        if(cnt == 2){
            html+= '</div><div class="row row-eq-height">';
        }
        if(checkObject(info.news)){
            var div_class = 'col-lg-6 col-md-6 col-sm-6';
            if((cnt==0 || cnt==2) && !checkObject(info.news)){
                div_class = 'col-lg-12 col-md-12 col-sm-12';
            }
            html += createSectionNewsDetails(info.news, div_class);
            cnt++;
        }
        if(cnt == 2){
            html+= '</div><div class="row row-eq-height">';
        }
        if(checkObject(info.skills)){
            var div_class = 'col-lg-6 col-md-6 col-sm-6';
            if(cnt==0 || cnt==2){
                div_class = 'col-lg-12 col-md-12 col-sm-12';
            }
            html += createSectionSkillsDetails(info.skills, div_class);
            cnt++;
        }


        if(checkObject(info.twitter_details)){
            // if(cnt==0 && !checkObject(info.education) && !checkObject(info.skills)){
                html+= '</div><div class="row row-eq-height">';
                div_class = 'col-lg-12 col-md-12 col-sm-12';
            // }
            html += createSectionTwitterDetails(info.twitter_details, div_class);
            html += '</div><div class="row row-eq-height">';
            cnt++;
        }


    html += '</div>';
    $('#sec_div').html(html);
    if(checkObject(info.twitter_details)){
        createTwitterchart(info.twitter_details);
    }
}
function createTwitterchart(data){
   if(!checkObject(data.hashtags_most_used)) { return;}
   data = data.hashtags_most_used;

    var colors = Highcharts.getOptions().colors;
    var browserData = [];
    var dataLen = data.length;
    var total = 0.0;
    var main_title = '';
    var i = 0;
    for (var row in data) {

    // add browser data
    browserData.push({
        name: row,
        y: parseFloat(data[row]),
        color: colors[i]
    });
    i++;
  }
  console.log("tweeter dataaa",browserData);

  // Create the chart
  Highcharts.chart({


    chart: {
        renderTo:"tweets_info_chart",
        type: 'pie',
        height:300,
        spacing: [0,0,0,0],


    },

    legend:{
        enabled:false,

    },

    title: {
        text:"Most used hashtags",


    },

    yAxis: {
        title: {
            text: ''
        }
    },
    plotOptions: {
        pie: {
            allowPointSelect: true,
            shadow: false,

        },
         point: {
                    events: {
                        mouseOver: function(event) {
                            this.slice(true);
                        },
                        mouseOut: function(event) {
                            this.slice(false);
                        }
                    }
         }
    },
    tooltip: {
    formatter: function() {
        return '</b><b>' + this.y + '%</b>';

    }
  },
     credits: {
        enabled: false
    },
    series: [{

        name: '',
        data: browserData,

        dataLabels: {
            enabled: true,
            style: {
                width: '80px'
            },
        },
        showInLegend: true





    }]
  });
}

function createSectionMembership(membership,div_class){
    var html = '';

	html +=	 '<div class="'+div_class+'">';
    html += '<div class="eventSec-block">';
				html += '<div class="event-title">';
						html += '<i class="fa fa-users"></i>  BOARD MEMBERSHIPS';
				html += '</div> <!--/event-title-->	';
				html += '<div class="eventSec-block-inner">';
    html += '<ul>';
    for(var member in membership){
        html += '<li><i class="fa fa-caret-right"></i>'+membership[member].position+', at&nbsp;'+membership[member].company+ ' '+ membership[member].year+'</li>';
    }
    html += '</ul>';
    html += '</div> <!--/eventSec-block-inner-->';
	html += '</div> <!--/eventSec-block-->';

	html += '</div> <!--/col-md-6-->';

    return html;
}

function createSectionEducationDetails(education,div_class){
    var html = '';

	html +=	 '<div class="'+div_class+'">';
    html += '<div class="eventSec-block">';
				html += '<div class="event-title">';
						html += '<i class="fa fa-graduation-cap"></i>  Education';
				html += '</div> <!--/event-title-->	';
				html += '<div class="eventSec-block-inner">';
    html += '<ul>';
    for(var edu in education){
        var str = '';
        if(education[edu].degree){
            str = education[edu].degree+',&nbsp;'+education[edu].institute;
        } else {
            str = education[edu].institute;
        }
        html += '<li><i class="fa fa-caret-right"></i>'+str+ ' '+ education[edu].year+'</li>';
    }
    html += '</ul>';
    html += '</div> <!--/eventSec-block-inner-->';
	html += '</div> <!--/eventSec-block-->';

	html += '</div> <!--/col-md-6-->';

    return html;
}


function createSectionTwitterDetails(Info,div_class){
    var html = '';

	html +=	 '<div class="'+div_class+'">';
    html += '<div class="eventSec-block">';
				html += '<div class="event-title">';
						html += '<i class="fa fa-newspaper-o"></i>  TWEETS';
				html += '</div> <!--/event-title-->	';
    if(checkObject(Info.hashtags_most_used)){
            html += '<div class="eventSec-block-inner row" ><div class="col-lg-6 col-md-6 col-sm-6" style="height:350px; overflow:auto">';
        }  else {
             html += '<div class="eventSec-block-inner row" >';
        }

    html += '<ul>';
    if(checkObject(Info.tweets)){
        for(var twit in Info.tweets ){
             html += '<li><i class="fa fa-caret-right"></i>'+Info.tweets[twit].tweet+',&nbsp;'+Info.tweets[twit].time+'</li>';
        }
    }
    html += '</ul>';
    html += '</div> <!--/eventSec-block-inner-->';
     if(checkObject(Info.hashtags_most_used)){
        html += '<div class="col-lg-6 col-md-6 col-sm-6" style="height:350px;" id="tweets_info_chart"></div>';
     }
     if(Info.word_cloud_link){
       if(!checkObject(Info.hashtags_most_used)){
         html += '<div class="col-lg-6 col-md-6 col-sm-6 " style="height:350px;"><div class="center-block"><h4>Word Cloud</h4><img src="'+Info.word_cloud_link+'" style=" height: 95%;"></div></div></div>';
       } else {
         html += '<div class="col-lg-6 col-md-6 col-sm-6 col-md-offset-3" style="height:350px;"><div class="center-block"><h4>Word Cloud</h4><img src="'+Info.word_cloud_link+'" style=" height: 95%;"></div></div></div>';
       }
    } else {
      html+= "</div>";
    }
	html += '</div> <!--/eventSec-block-->';

	html += '</div> <!--/col-md-6-->';

    return html;
}


function createSectionNewsDetails(Info,div_class){
    var html = '';

	html +=	 '<div class="'+div_class+'">';
    html += '<div class="eventSec-block">';
				html += '<div class="event-title">';
						html += '<i class="fa fa-newspaper-o"></i> NEWS';
				html += '</div> <!--/event-title-->	';
				html += '<div class="eventSec-block-inner">';
    html += '<ul>';

    for(var news_row in Info ){
        html += '<li><i class="fa fa-caret-right"></i><a href="'+Info[news_row].link+'" style="cursor:pointer;">'+Info[news_row].heading+'</a></li>';
    }
    html += '</ul>';
    html += '</div> <!--/eventSec-block-inner-->';
	html += '</div> <!--/eventSec-block-->';

	html += '</div> <!--/col-md-6-->';

    return html;
}

function createSectionSkillsDetails(skills,div_class){
    var html = '';

	html +=	 '<div class="'+div_class+'">';
    html += '<div class="eventSec-block">';
				html += '<div class="event-title">';
						html += '<i class="fa fa-graduation-cap"></i>  SKILLS';
				html += '</div> <!--/event-title-->	';
				html += '<div class="eventSec-block-inner">';
    html += '<ul>';
    for(var skill in skills){
        html += '<li><i class="fa fa-caret-right"></i>'+skills[skill]+'</li>';
    }
    html += '</ul>';
    html += '</div> <!--/eventSec-block-inner-->';
	html += '</div> <!--/eventSec-block-->';

	html += '</div> <!--/col-md-6-->';
    return html;
}



function profileInfoHtml(profile){
    html = '';
    html += '<h4>'+ profile.name + '</h4>';
	html += '<p>' + (profile.position ? profile.position : '');
    html += '<span>'+ profile.company + '</span>';
    html += '</p>';
    console.log(html);
    if(profile.exec_summary)
        $('#summary_div').html(profile.exec_summary);
    if(profile.img_url || profile.image_url)
        $('#profile_image').prop('src',profile.image_url ? profile.image_url :profile.img_url);
    $('.directorInfo').html(html);
}


function checkObject(object){
    if(object){
        if(object instanceof Object){
            return $.isEmptyObject(object) ? false : true;
        }
        else if(object instanceof Array)
            return object.length > 0 ? true : false;
    } else {

        return false;
    }
}


function getParameterByName(name, url) {
    if (!url) {
      url = window.location.href;
    }
    name = name.replace(/[\[\]]/g, "\\$&");
    var regex = new RegExp("[?&]" + name + "(=([^&#]*)|&|#|$)"),
        results = regex.exec(url);
    if (!results) return null;
    if (!results[2]) return '';
    return decodeURIComponent(results[2].replace(/\+/g, " "));
}



socket.on('connect', function(){
    var timestmp = new Date().getHours();
    console.log("connect");
    socket.emit('authenticate', {token: username , timestamp : timestmp});
    initial_flag = 1;
});


function showAlert(msg){

    $('#msg').html(msg);
    $('.alert').fadeIn("slow");

}
socket.on('disc_count', function(data) { //connected event
    stats = data.stats;
    changeStats(stats);
});

socket.on('reconnect', function() { //reconnect event
    //socket.emit('authenticate', {token: username , initial_flag : initial_flag });
});

socket.on('cli_connected', function(data) { //connected event
    stats = data.stats;
    changeStats(stats);
});

socket.on('tata_profile_socket_to_ui', function(data) { //connected event
    console.log(data.profile_data,"for mssssggg");
    if(checkObject(data)){

        if(checkObject(data.profile_data)) {
            console.log('jhfjhsafj');
            CreateProfileHtml(data.profile_data);
              $('.loader').hide();
        $('#main_div').show();
        $('#msg').hide();
        }
        else{
             $('.loader').hide();
            showAlert("<strong>No Data Found.</strong>");
        }
    }
    else{
        $('.loader').hide();
        showAlert("<strong>No Data Found.</strong>");

    }


});


socket.on("tata_download_link_to_ui", function(link){
    console.log("tata_download_link_to_ui .data::: ", link);
     if(link){
        createDownloadLink(link);
    }
});


function createDownloadLink(link){
    //link  = "images/bar-graph.png";
    console.log(link);
    link = link.replace("web/","");
    var btn = $('.dwnld-btn');
    btn.show();
    btn.prop('href',link);

}


socket.on('ur_id', function(data) { //connected event
    stats = data.stats;
    changeStats(stats);
    myId = data.conId;
    console.log(getParameterByName('name',window.location));
    var name = getParameterByName('name',window.location);
    var company = getParameterByName('company',window.location);
    var company_id = getParameterByName('id',window.location);
    if(name && company){
          var date = new Date();
                var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
                date = new Date(timestamp);
         var time_stamp = date.getTime();
                time_stamp = time_stamp /1000;
        var dataTosSend = {'name': name, 'company':company, 'timestamp': time_stamp, 'company_id' : company_id };
        socket.emit('get_profile', dataTosSend);
    } else {
        $('.loader').hide();
        showAlert("<strong>No Data Found.</strong>");
    }

});

function changeStats(stats) {
    var status = stats.status;
}

function sendClickData(data){
    var dataTosSend = {"_id":data};
    socket.emit("message",dataTosSend);
}






function getBase64FromImageUrl(url) {
    var img = new Image();

    img.setAttribute('crossOrigin', 'anonymous');

    img.onload = function () {
        var canvas = document.createElement("canvas");
        canvas.width =this.width;
        canvas.height =this.height;

        var ctx = canvas.getContext("2d");
        ctx.drawImage(this, 0, 0);

        var dataURL = canvas.toDataURL("image/png");

        var url= dataURL.replace(/^data:image\/(png|jpg);base64,/, "");
    };
    return url;
}


function exportToPdf(){
    var pdfDoc = new jsPDF('p','px',[580, 630]);
     window.scrollTo(0, 0);
    //pdfDoc.addHTML($('#sec1')[0], 0, 50, {
    //  'background': '#fff',
    //   'margin':5,
    //},function(){});
    //
    pdfDoc.addHTML($('#sec6')[0], 0, 0, {
      'background': '#fff',
       'margin':5,
    },function(){pdfDoc.save('sample.pdf');});





}

jQuery( document ).ready(function() {

  // CreateProfileHtml();
  $('.dwnld-btn').on('click',function(e){

    var source = window.location.href;
    var link = $(this).attr('href');
    socket.emit('log_download',{"page":source, "link": link});

  });


});
