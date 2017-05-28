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
//    data  = {
//"info": {
//        "profile": {
//            "name": "Dieter Zetsche", 
//            "company": "Daimler AG", 
//            "exec_summary": "We are hiring leaders in Technology, Product, Supply Chain & other areas. If you want to know more about working at Flipkart then visit: http://www.flipkartcareers.com/To apply for a position: http://www.flipkartcareers.com/contact-2/open-positions/", 
//            "influencer": 0, 
//            "position": "Chairman of the Board of Management of Daimler AG / Head of Mercedes-Benz Cars", 
//            "img_url": "https://media.licdn.com/mpr/mpr/shrinknp_400_400/AAEAAQAAAAAAAAzlAAAAJDJjZWQyYTU4LWU3ZWEtNDZiOC05NTA1LTUyZjZjZmFhNzkxNA.jpg"
//        }, 
//        "membership": [
//            {
//                "position": "Member of the Board of Management, Mercedes Car Group", 
//                "company": "DaimlerChrysler AG", 
//                "period": "1 yr", 
//                "year": "2005 \u2013 2006"
//            }, 
//            {
//                "position": "Member of the Board of Management, CEO and President", 
//                "company": "Chrysler Group", 
//                "period": "5 yrs", 
//                "year": "2000 \u2013 2005"
//            }, 
//            {
//                "position": "Member of the Board of Management, Commercial Vehicle Division", 
//                "company": "DaimlerChrysler AG", 
//                "period": "1 yr 1 mo", 
//                "year": "Dec 1998 \u2013 Dec 1999"
//            }, 
//            {
//                "position": "Member of the Board of Management, Sales Division", 
//                "company": "Mercedes-Benz AG", 
//                "period": "3 yrs 6 mos", 
//                "year": "Jul 1995 \u2013 Dec 1998"
//            }
//        ], 
//        "contact": {
//            "website": [
//                "http://d.ai/Provider", 
//                "http://daimler.com/", 
//                "http://mercedes-benz.com/"
//            ], 
//            "linkedin_id": "", 
//            "twitter": [
//                "https://twitter.com/Daimler"
//            ], 
//            "twitter_id": [], 
//            "linkedin": "dieterzetsche", 
//            "email": ""
//        }, 
//        "twitter_details": {
//            "tweets": [
//                {
//                    "tweet": "Dinge, die das Leben versch\u00f6nern? Wellness, Vans, hei\u00dfe Sounds und Surfen #Mercedes https://t.co/SgHgbc8eYJ https://t.co/QLasaylzCm", 
//                    "time": "2017-05-24 14:18:41"
//                }, 
//                {
//                    "tweet": "Ein Hochgef\u00fchl wie nach dem ersten Kuss? Und das auf 'nem Daimler-Business-Event? Wie es dazu kam.\ud83d\udc47\ud83c\udffc#StepIntoChange\u2026 https://t.co/qFUZxwasKH", 
//                    "time": "2017-05-24 09:39:02"
//                }, 
//                {
//                    "tweet": "Kanzlerin Merkel: Ich bin dankbar, dass Daimler so viel in die #emobility investiert. #Accumotive #CASE #EQ https://t.co/k93Nt38dq7", 
//                    "time": "2017-05-22 14:18:52"
//                }, 
//                {
//                    "tweet": "Merkel: die Automobilindustrie ist wichtiger sowie innovativer Arbeitgeber und hat eine strategische Funktion f\u00fcr D\u2026 https://t.co/NRNRJwkbfh", 
//                    "time": "2017-05-22 13:05:11"
//                }, 
//                {
//                    "tweet": "Kanzlerin Angela #Merkel: Eigene Erfahrung ist Weisheit. Und Daimler-Tochter #Accumotive hat einiges davon seit 200\u2026 https://t.co/LBZJkrFJR0", 
//                    "time": "2017-05-22 12:57:13"
//                }
//            ], 
//            "followers_count": 27014, 
//            "location": "Stuttgart, Germany", 
//            "friends_count": 6131, 
//            "twitter_name": "Daimler AG"
//        }, 
//        "existing_customer": true, 
//        "company_overview": {
//                 "overview" : {
//                    "founded" : "",
//                    "class": "",
//                    "headquarter" : "Pune jhdzbasd",
//                    "description" : "test mjhfsdjahf jshf sdjfhsdhf sdhfjsadhf sjhfsdjahfjksda sd sdgfjsdgf sdafgiasgfjf sadgfashfs",
//                    "website" : "",
//                    "address" : "",
//                    "employees" : "20000",
//                    "geographic_presence" : [ ],
//                    "industry_type" : ""
//                },
//                "key_financials" : {
//                "revenue" : "2332432",
//                "gross_profit" : "",
//                "net_income" : "",
//                "fiscal_year_end" : "",
//                "operating_income" : "",
//                "total_assets" : ""
//            },
//            }, 
//        "skills": [], 
//        "news": [
//            {
//                "publish_date": "", 
//                "link": "http://www.autoblog.com/2016/02/17/daimler-mercedes-dieter-zetsche-ceo-2019-official/", 
//                "heading": "Daimler retains Dieter Zetsche as CEO through 2019"
//            }, 
//            {
//                "publish_date": "", 
//                "link": "http://www.autoblog.com/2009/11/15/daimler-ceo-dieter-zetsche-dishes-out-advice-for-chrysler/", 
//                "heading": "Daimler CEO Dieter Zetsche dishes out advice for Chrysler"
//            }
//        ], 
//        "education": [
//            {
//                "institute": "University of Karlsruhe", 
//                "specialization": "", 
//                "degree": "Engineer", 
//                "year": "1971 \u2013 1976"
//            }, 
//            {
//                "institute": "University of Paderborn", 
//                "specialization": "", 
//                "degree": "Doctorate in engineering", 
//                "year": "1982"
//            }
//        ], 
//        "experience": [
//            {
//                "position": "Chairman of the Board of Management of Daimler AG / Head of Mercedes-Benz Cars", 
//                "company": "Daimler AG", 
//                "period": "11 yrs 5 mos",
//                "year": "Jan 2006 \u2013 Present"
//            }, 
//            {
//                "position": "Member of the Board of Management, Mercedes Car Group", 
//                "company": "DaimlerChrysler AG", 
//                "period": "1 yr", 
//                "year": "2005 \u2013 2006"
//            }, 
//            {
//                "position": "Member of the Board of Management, CEO and President", 
//                "company": "Chrysler Group", 
//                "period": "5 yrs", 
//                "year": "2000 \u2013 2005"
//            }, 
//            {
//                "position": "Member of the Board of Management, Commercial Vehicle Division", 
//                "company": "DaimlerChrysler AG", 
//                "period": "1 yr 1 mo", 
//                "year": "Dec 1998 \u2013 Dec 1999"
//            }, 
//            {
//                "position": "Member of the Board of Management, Sales Division", 
//                "company": "Mercedes-Benz AG", 
//                "period": "3 yrs 6 mos", 
//                "year": "Jul 1995 \u2013 Dec 1998"
//            }
//        ]
//    }, 
//    "company": "daimler", 
//    "name": "dieter zetsche"
//};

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
            
    }
    
}

function getDate(str){
    var sdate =  new Date(Date.parse(str));
    return sdate;
}

function createChartData(experiance){
    var data = [];
    var category = [];
    for(var row in experiance){
        var dur  = experiance[row].year.split('\u2013');
        if(dur){
           
            var from  = getDate(dur[0].trim());
            var to  = new Date();
            if(dur[1].trim().indexOf("Present") === -1)
            {
                to  = getDate(dur[1].trim());
            }
            data.push({'name':experiance[row].company,'intervals':[{ 'from':from,'to':to,'label':experiance[row].position}]});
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
                    height:250
		   	    },

		   	    title: {
		   	        text: ''
		   	    },

		   	    xAxis: {
		   	        type: 'datetime'
		   	    },

		   	    yAxis: {

		            categories: category.reverse(),
		   	        tickInterval: 1,            
		   	        tickPixelInterval: 1,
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
                
                $(".highcharts-data-labels").each(function( index ) {
                   
                    $(this).children()[1].remove();
                 
                });
                
            });		   
	   
}


function createExistingCustomerHtml(exists){
    
    $('#existing_customer').html('<li><i class="fa fa-caret-right"></i> <b>Existing Customer:</b>&nbsp;<span style="text-transform: capitalize">'+exists+'<span></li>');
}


function createOverviewHtml(overview,company){
    $('#overview_div').show();
    if(checkObject(overview.overview)){
        if(company)
            $('#overview_title').html('<span>'+company+'&nbsp;Overview<span>');
        if(overview.overview.description){
            $('#overview_desc').html(overview.overview.description);       
        }
        if(overview.overview.employees){
            $('#overview_employee').text(overview.overview.employees);       
        }
        if(overview.overview.headquarter){
            $('#overview_head').text(overview.overview.headquarter);       
        }
        if(checkObject(overview.key_financials)){
            if(overview.key_financials.revenue){
                $('#overview_revenue').text(overview.key_financials.revenue);    
            }
            
        }
            
    }
    
}

function profileSection(info){
    
    
    
    var html  = '';
    var cnt = 0;
     var div_class = 'col-lg-6 col-md-6 col-sm-6';
    html+= '<div class="row row-eq-height">';
        if(checkObject(info.membership)) {
            if((!checkObject(info.twitter_details) || !checkObject(info.news)) && !checkObject(info.education) && !checkObject(info.skills)){
                div_class = 'col-lg-12 col-md-12 col-sm-12';
            }
            html += createSectionMembership(info.membership, div_class);
            cnt++;
        }
        if(checkObject(info.twitter_details) || checkObject(info.news)){
            if(cnt==0 && !checkObject(info.education) && !checkObject(info.skills)){
                div_class = 'col-lg-12 col-md-12 col-sm-12';
            }
            html += createSectionTwitterDetails(info, div_class);
            cnt++;
        }
    if(cnt == 2){
        html+= '</div><div class="row row-eq-height">'; 
    }
        if(checkObject(info.education)){
            console.log("cnnt",cnt);
            if((cnt==1 || cnt==0) || !checkObject(info.skills)){
                div_class = 'col-lg-12 col-md-12 col-sm-12';
            }
            html += createSectionEducationDetails(info.education, div_class);
            cnt++;
        }
        if(checkObject(info.skills)){
            var div_class = 'col-lg-6 col-md-6 col-sm-6';
            if(cnt==0){
                div_class = 'col-lg-12 col-md-12 col-sm-12';
            }
            html += createSectionSkillsDetails(info.skills, div_class);
            cn++;
        }
    html += '</div>';
    $('#sec_div').html(html);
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
        html += '<li><i class="fa fa-caret-right"></i>'+membership[member].position+', at&nbsp;'+membership[member].position+ ' '+ membership[member].year+'</li>';		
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
        html += '<li><i class="fa fa-caret-right"></i>'+education[edu].degree+',&nbsp;'+education[edu].institute+ ' '+ education[edu].year+'</li>';		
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
						html += '<i class="fa fa-newspaper-o"></i>  TWEETS AND NEWS';
				html += '</div> <!--/event-title-->	';
				html += '<div class="eventSec-block-inner">';
    html += '<ul>';
    if(checkObject(Info.twitter_details.tweets)){
        for(var twit in Info.twitter_details.tweets ){
             html += '<li><i class="fa fa-caret-right"></i>'+Info.twitter_details.tweets[twit].tweet+',&nbsp;'+Info.twitter_details.tweets[twit].time+'</li>';		
        }    
    }
    for(var news_row in Info.news ){
        html += '<li><i class="fa fa-caret-right"></i><a href="'+Info.news[news_row].link+'" style="cursor:pointer;">'+Info.news[news_row].heading+'</a></li>';		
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
    if(profile.image_url)
        $('#profile_image').prop('src',profile.image_url);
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
    console.log(data,"for mssssggg");
    if(checkObject(data)){
        CreateProfileHtml(data);
    }
    else{
        showAlert("<strong>Warning!</strong>&nbsp;No Data Found.");
        
    }


});








socket.on('ur_id', function(data) { //connected event
    stats = data.stats;
    changeStats(stats);
    myId = data.conId;
    console.log(getParameterByName('name',window.location));
    var name = getParameterByName('name',window.location);
    var company = getParameterByName('company',window.location);
    if(name && company){
        var dataTosSend = {'name': name, 'company':company 'timestamp': time_stamp };
        socket.emit('get_profile', dataTosSend);    
    } else {
        showAlert("<strong>Warning!</strong>&nbsp;No Data Found.");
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
    
     //html2canvas($("#sec1")[0], {
     //       allowTaint: true,
     //       onrendered: function(canvas) {
     //           var ctx = canvas.getContext('2d');
     //           var imgData = canvas.toDataURL("image/png", 1.0);
     //           var htmlH = $("#sec1").height() + 100;
     //           var width = canvas.width;
     //           var height = canvas.clientHeight;
     //           
     //           pdfDoc.addImage(imgData, 'PNG', 20, 20, (530), (height));
     //       }
     //   });
    //html2canvas($("#sec6")[0], {
    //    allowTaint: true,
    //       onrendered: function(canvas) {
    //    var svgString = new XMLSerializer().serializeToString(document.querySelector('svg'));
    //
    //    var ctx = canvas.getContext("2d");
    //    var DOMURL = self.URL || self.webkitURL || self;
    //    var img = new Image();
    //    var svg = new Blob([svgString], {type: "image/svg+xml;charset=utf-8"});
    //    var url = DOMURL.createObjectURL(svg);
    //    img.onload = function() {
    //        ctx.drawImage(img, 0, 0);
    //        var png = canvas.toDataURL("image/png");
    //        document.querySelector('#png-container').innerHTML = '<img src="'+png+'"/>';
    //        DOMURL.revokeObjectURL(png);
    //    };
    //    img.src = url;
    //       }
    //});      
    // 
    // console.log($("#sec6")[0]);
    // setTimeout(function(){
    //     html2canvas($("#sec6")[0], {
    //        allowTaint: false,
    //        onrendered: function(canvas) {
    //            var ctx = canvas.getContext('2d');
    //            var imgData = canvas.toDataURL("image/png", 1.0);
    //           
    //            var htmlH = $("#sec6").height() + 100;
    //            var width = canvas.width;
    //            var height = canvas.clientHeight;
    //            
    //            pdfDoc.addImage(imgData, 'PNG', 20, 20, (530), (height));
    //        }
    //    });
    //},3000);
    // 
    //
    //  
    //setTimeout(function(){ pdfDoc.save('sample.pdf');  },5000);  
    //
     
    
   
}

jQuery( document ).ready(function() {

CreateProfileHtml();
    

});
