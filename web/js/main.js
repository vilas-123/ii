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
    
    function overview() {
        
        table_json = {"key_people": [{"BoardLevel": "Executive Board", "Age": "31", "FullName": "Mark Zuckerberg", "BoardId": "1", "JobTitle": "Chief Executive Officer, Chairman", "Company": null, "Joined": "2012", "Biography": "Mr. Mark Zuckerberg has been the Chairman and the Chief Executive Officer of the company since 2012. Prior to this, he served as the Chief Executive Officer and a Director of the company since 2004. He is the founder of the company.", "Id": "1353049"}, {"BoardLevel": "Executive Board", "Age": "46", "FullName": "Sheryl k. Sandberg", "BoardId": "1", "JobTitle": "Director, Chief Operating Officer", "Company": null, "Joined": "2012", "Biography": "Ms. Sheryl K. Sandberg has been the Chief Operating Officer and a Director of the company. Prior to this, she served as the Vice President, Global Online Sales & Operations and various other positions with Google Inc. Ms. Sandberg also served as the Chief of Staff of the U.S. Treasury Department and a Consultant with McKinsey & Company. She also serves as a Director of the Walt Disney Co, since December 2009.", "Id": "1470414"}, {"BoardLevel": "Non Executive Board", "Age": "70", "FullName": "Erskine B. Bowles", "BoardId": "2", "JobTitle": "Director", "Company": null, "Joined": "2011", "Biography": null, "Id": "1123080"}, {"BoardLevel": "Non Executive Board", "Age": "44", "FullName": "Marc L. Andreessen", "BoardId": "2", "JobTitle": "Director", "Company": null, "Joined": "2008", "Biography": null, "Id": "1135081"}, {"BoardLevel": "Non Executive Board", "Age": "48", "FullName": "Peter A. Thiel ", "BoardId": "2", "JobTitle": "Director", "Company": null, "Joined": "2005", "Biography": null, "Id": "1186551"}, {"BoardLevel": "Non Executive Board", "Age": "55", "FullName": "Reed Hastings", "BoardId": "2", "JobTitle": "Director", "Company": null, "Joined": "2011", "Biography": null, "Id": "1389640"}, {"BoardLevel": "Non Executive Board", "Age": "58", "FullName": "Susan D. Desmond-Hellmann", "BoardId": "2", "JobTitle": "Director", "Company": null, "Joined": "2013", "Biography": null, "Id": "1474251"}, {"BoardLevel": "Non Executive Board", "Age": "40", "FullName": "Jan Koum", "BoardId": "2", "JobTitle": "Director", "Company": null, "Joined": null, "Biography": null, "Id": "1991140"}, {"BoardLevel": "Senior Management", "Age": "41", "FullName": "Mike Schroepfer", "BoardId": "3", "JobTitle": "Vice President - Engineering, Chief Technology Officer", "Company": null, "Joined": "2013", "Biography": "Mr. Mike Schroepfer has been the Chief Technology Officer and the Vice President of engineering of the company Since 2013. Prior to this, he served as the Vice President of Engineering at Mozilla Corporation. Mr. Schroepfer was a former Chief Technology Officer for Sun Microsystems\' data center automation division and founder, the Chief Architect and a Director of Engineering at CenterRun.  ", "Id": "1179337"}, {"BoardLevel": "Senior Management", "Age": "47", "FullName": "David M. Wehner", "BoardId": "3", "JobTitle": "Chief Financial Officer", "Company": null, "Joined": "2014", "Biography": "Mr. David M. Wehner has been the Chief Financial Officer of the company since 2014. He served as the Vice President of Corporate Finance and Business Planning between 2012 and 2014. Prior to joining Facebook, Mr. Wehner served as the Chief Financial Officer at Zynga Inc. From February 2001 to July 2010, Mr. Wehner served in various positions at Allen & Company, an investment bank, including as the Managing Director from November 2006 to July 2010 and as a Director from December 2005 to November 2006. ", "Id": "1310693"}, {"BoardLevel": "Senior Management", "Age": "33", "FullName": "Christopher K. Cox", "BoardId": "3", "JobTitle": "Chief Product Officer", "Company": null, "Joined": "2014", "Biography": null, "Id": "1991136"}, {"BoardLevel": "Senior Management", "Age": "43", "FullName": "David B. Fischer", "BoardId": "3", "JobTitle": "Vice President - Business and Marketing Partnerships", "Company": null, "Joined": "2010", "Biography": null, "Id": "1991138"}, {"BoardLevel": "Senior Management", "Age": "46", "FullName": "Colin S Stretch", "BoardId": "3", "JobTitle": "Vice President, General Counsel", "Company": null, "Joined": "2013", "Biography": null, "Id": "1991139"}, {"BoardLevel": "Senior Management", "Age": null, "FullName": "Regina Dugan", "BoardId": "3", "JobTitle": "Head - Research and Development Laboratories", "Company": null, "Joined": "2016", "Biography": null, "Id": "2095203"}, {"BoardLevel": "Senior Management", "Age": null, "FullName": "Sandhya Devanathan", "BoardId": "3", "JobTitle": "Country Director-Singapore", "Company": null, "Joined": "2016", "Biography": null, "Id": "2154491"}], "total_ict_spend": {"total": "", "internal budget": "", "external budget": ""}, "overview": {"website": "www.facebook.com", "founded": "", "description": "Facebook, Inc. (Facebook) is a social networking, advertising and business insight solutions provider that offer various products and services for commercial and non-commercial customers. The company through its major products Facebook, Instagram, Messenger, WhatsApp and Oculus connects millions of people with their friends and families the world over, and helps them discover new products and services from local and global businesses. It enables people to share their opinions, ideas, photos and videos, and other activities through mobile devices and personal computers with audiences ranging from their closest friends to the general public. Facebook sells advertising placements to marketers and these ads let marketers reach people based on various factors including age, gender, location, interests, and behaviors. It has data centers in Altoona, Forest City, Lulea, Prineville and Ashburn. The company has offices in the Americas, Europe, the Middle East, Africa and Asia-Pacific. Facebook is headquartered in Menlo Park, California, the US.", "address": "", "geographic_presence": [], "employees": "17,048", "industry_type": "", "headquarter": "", "class": ""}, "sources": ["https://intelligence.kable.co.uk"], "owner": [], "partners": [], "segments": null, "clients": [], "products": "<br /><br />Facebook<br />Messenger<br />Instagram<br />WhatsApp<br />Oculus", "key_financials": {"revenue": "27,638", "operating_income": "", "fiscal_year_end": "December", "gross_profit": "", "net_income": ""}, "key_insights": ""};
        
        table_html = '';
        for(var key in table_json.overview){
            //console.log(key);
            //console.log(table_json.overview[key]);
            if(table_json.overview[key].length < 200) {
                table_html += '<tr><td><strong>'+ key +'</strong></td><td class="text-center">'+ table_json.overview[key] +'</td></tr>';
                
            }else if(table_json.overview[key].length >= 200){
                table_html += '<tr><td><strong>'+ key +'</strong></td><td class="text-center"><span class="more">'+ table_json.overview[key] +'</span></td></tr>';
            }
        }
        final_html = '<table><tbody><br>' + table_html + '<br></tbody></table>';
        $("#overview_table").html(final_html);
       
    } // overview end
    
    // swot analysis
    function swot() {
        
        swot_json = {"sources": ["https://intelligence.kable.co.uk"], "summary": "Facebook, Inc. operates a social networking site that connects people with friends and others who work, study and live around them. The strong operational presence, website\'s popularity, presence of wide applications and ease of use are the major advantages for the company. However, user privacy issues and duplicate and fake accounts are a major cause of concern. The company could capitalize on the strategic acquisitions and collaborations. However, competition, regulations by various countries and foreign currency risks are its major concerns.", "swot": {"weaknesses": [{"Description": "Facebook\\u2019s biggest challenge is to measure the usage of its products across large mobile and online populations across the world. There are individuals who maintain one or more accounts which is against the terms of service of the company. Such duplicate accounts accounted for approximately 5% of its worldwide monthly active users as of FY2015. The company also has false accounts including user-misclassified accounts, where users have created personal profiles for a business, organization, or non-human entity such as a pet and undesirable accounts, which represent user profiles that are intended to be used for purposes that violate the terms of service, such as spamming. As of FY2015, user-misclassified accounts accounted for approximately 2% of its worldwide monthly active users and undesirable accounted for approximately 2% of its worldwide monthly active users. ", "Sequence": "2", "Type": "Weaknesses", "Id": "82951", "Title": "Duplicate and False Accounts"}, {"Description": "Concerned by various privacy issues, many users are now reluctant to use Facebook or any of its apps. It has been revealed that many of the most popular \\'apps\\' have been transmitting identifying information by providing access to people\'s names and, in some cases, their friends\' names to dozens of advertising and Internet tracking companies. The sensitive information that is being passed on ranges from Facebook user ID, age, residence, occupation and photos. The apps were sending Facebook ID numbers to some advertising and data firms, several of which build profiles of Internet users by tracking their online activities. Facebook doesn\\u2019t own most of these apps but makes it available to its users by charging a fee from the independent software developers. The practice breaks Facebook\'s rules, and renews questions about its ability to keep identifiable information about its users\' activities secure. With such revelations, it\\u2019s quite imperative that users would try not use much of these applications with a danger of being spammed and their privacy.", "Sequence": "2", "Type": "Weaknesses", "Id": "99766", "Title": "User Privacy Issues "}], "strengths": [{"Description": "The most important feature for any social networking site or any website for the matter is the user interface and the usage of buttons, search bar, templates and accessibility. The major differentiating factor with Facebook compared to other sites is its level of customization. Facebook has been constantly improving its interface with addition of new applications and enabling its users to choose their own privacy settings and choose who can see specific parts of their profile. Further, of all the social networking sites, Facebook is the sole website which can be accessed easily through user\\u2019s mobile phones. All the leading mobile developers including Apple, Blackberry, Android and Nokia have developed an exclusive Facebook mobile application enabling the users to access Facebook on the go where Orkut and MySpace missed out.", "Sequence": "2", "Type": "Strengths", "Id": "76432", "Title": "User-Friendly Graphic User Interface"}, {"Description": "Through Facebook, users can create profiles with photos, lists of personal interests, contact information, and other personal information. Users can communicate with friends and other users through private or public messages and a chat feature. They can also create and join interest groups and \\'like pages\\'. Further enhancing user experience, the site provided its users the ability to make live voice calls through Facebook Chat. This feature is provided free through T-Mobile\'s new Bobsled service. The website includes various third party applications which have transformed it into a hub for all kinds of activity, from playing games to setting up a family tree. These apps are considered an important way for Facebook to extend the usefulness of its network with 70% of users using these apps each month. Similarly, the website introduced \\u2018Notes\\u2019, a blogging feature that allowed tags and embeddable images and enabled users to import their existing blogs from Xanga, LiveJournal, Blogger, and other blogging services. The site also provides file transfer services. Very recently, the company launched graph search that is used to search users with common interests. Such a range of applications makes Facebook a very attractive choice among socially active virtual users.", "Sequence": "2", "Type": "Strengths", "Id": "78424", "Title": "Variety of Applications  "}, {"Description": "Facebook is a social networking service and website operated and privately owned by Facebook, Inc. The website is one of the most popular social networking sites in the world. According to the recent survey, Facebook was ranked as the most used social networking service by worldwide monthly active users, followed by MySpace. As of June 2016, the company had daily active users of 1.13 billion, an increase of 17% year-over-year.. The company had 1.03 billion daily active users who accessed Facebook through mobile. Facebook had a user base across various countries with over 84.5% users from countries other than the US and Canada. Countries such as Brazil, Japan, India, and Indonesia are major drivers of the company\\u2019s continuously increasing user base. In FY2015, the company\\u2019s average revenue per user (ARPU) was US$11.96, an increase of 27% over FY2014. In FY2015, the ARPU increased by 45% in the US and Canada, followed by Europe (23%), Asia-Pacific (22%) and (15%) by rest of world. The rising popularity of the website gives it the competitive advantage and underlines its superior offerings and other value added services. ", "Sequence": "2", "Type": "Strengths", "Id": "79677", "Title": "Global Popularity"}, {"Description": "The company reported strong growth in its operating performance for the FY2015. The company reported revenues of US$17,928 million for FY2015, indicating an increase of 43.8% over that for FY2014. The increase in revenue was attributed to a 48.6% increase in advertising revenue in FY2015 as compared to FY2014. Also, the company\\u2019s revenue increased due to the increased revenue from ads in News Feed on mobile devices and personal computers. The increase in revenue led to a marginal increase in operating income. The company\\u2019s operating income increased to US$6,225 million in FY2015 from US$4,994 million in FY2014. Such growth in operating income resulted in improvement in the company\'s net income. For the FY2015, the company\'s net income increased to US$3,688 million, reflecting an increase of 26.1% over that in the previous year. The company\\u2019s such strong operational performance increases the investors\\u2019 confidence and provides positive outlook for the future.  ", "Sequence": "3", "Type": "Strengths", "Id": "227436", "Title": "Strong Operating Performance"}], "threats": [{"Description": "The market attractiveness in the Internet space and with more number of people spending increasing time on the internet has prompted many entrepreneurs to start few niche social networking sites. Facebook faces competition from the companies that develop mobile applications such as photo-sharing, messaging, micro-blogging, gaming platforms and raditional and online businesses that provide media for marketers. Some of the competitors of the company include Twitter, LinkedIn, Google, MySpace and other niche sites such as Xuqa.com, Yahoo 360. If the company fails to introduce new features and other social communication relates services, it may lose user base and level of user engagement. This could make the company less attractive to developers and marketers. Intense competition could adversely affect operational and financial performance of the company.", "Sequence": "4", "Type": "Threats", "Id": "125529", "Title": "Competition"}, {"Description": "Facebook operates in many parts of the world and is exposed to fluctuations in foreign exchange rates. The company reports financials in the US Dollar and therefore its revenue is exposed to volatility of the US Dollar against other functional currencies, as it conducts business operations worldwide. Significant part of its revenue is also denominated in other currencies such as British pound, Euro, and Japanese Yen, among others. In FY2015, the company reported a loss of US$66 million from foreign currency translation adjustments. To minimize risks from currency fluctuations, the company involves in foreign exchange hedging activities by entering into foreign exchange forward contracts. However, there may be no assurance that such hedging activities or measures may limit the impact of movements in exchange rates on the company\\u2019s results of operations.", "Sequence": "5", "Type": "Threats", "Id": "129145", "Title": "Foreign Currency Risk"}, {"Description": "Many Asian countries have enacted cybercrime laws to control the harmful effects of social media. These laws impose civil and criminal liability on citizens who propagate online defamation, malicious postings and discriminatory content. Governments rely on these laws to defend national interests and regulate the political atmosphere. The extent of legal and regulatory framework differs from country to country. For instance in Singapore, mainstream media are state controlled while alternative media such as blogs and independent websites are free to publish via a class license scheme. China on the other hand adopts more aggressive filtering policies where domestic providers are required to install internet filtering software and capture information of users\' internet activity from time to time. Facebook has met with controversies. It has been blocked intermittently in several countries including the People\'s Republic of China, Vietnam, Iran, Uzbekistan, Pakistan, Syria, and Bangladesh on the basis of allowed content judged as anti-Islamic and containing religious discrimination. The strong regulations especially by these countries indicate the low accessibility and popularity of Facebook in the Asian regions compared to other regions.", "Sequence": "8", "Type": "Threats", "Id": "139391", "Title": "Regulations by Various Countries"}], "opportunities": [{"Description": "The company implemented certain strategic initiatives that are aimed at enhancing its business and existing product line. In FY2015-FY2016, the company entered into several partnership and collaboration agreements, which would enhance its operations significantly. In May 2016, Facebook entered into an agreement with Microsoft to build a new, state-of-the-art subsea cable across the Atlantic.  The new \\u2018MAREA\\u2019 cable will help meet the growing customer demand for high speed, reliable connections for cloud and online services for Microsoft, Facebook and their customers. The construction of the cable will commence in August 2016 with completion expected in October 2017. Facebook and Microsoft are collaborating on this system to accelerate the development of the next-generation of Internet infrastructure and support the explosion of data consumption and rapid growth of their respective cloud and online services. MAREA will be the highest-capacity subsea cable to ever cross the Atlantic. In October 2015, the company entered into partnership with Eutelsat Communications on a new initiative that will harness satellite technologies to get more Africans online. Under a multi-year agreement with Spacecom, the two companies will utilize the entire broadband payload on the future AMOS-6 satellite and will build a dedicated system comprising satellite capacity, gateways and terminals. This agreement would help Facebook accelerate data connectivity for many users in large parts of Sub-Saharan Africa. Facebook has partnered with Kaspersky Lab ZAO, a Russian developer and licensor of anti-malware technology for Internet-threats, to develop a new malware fighting tool. Facebook and Kaspersky have partnered to protect its users from cybercrime; Facebook recommends a free anti-malware scan to owners of accounts that Facebook\\u2019s team has detected as behaving suspiciously and appears to be infected. ", "Sequence": "1", "Type": "Opportunities", "Id": "286194", "Title": "Strategic Initiatives  "}, {"Description": "The company continues to view acquisitions as a major part of its growth criteria. These acquisitions are intended to supplement Facebook\\u2019s growth, and expand its business, technology platform and geographical reach. In May 2016, Facebook acquired Two Big Ears, a UK-based startup company, which designs immersive and interactive audio applications and tools, with a focus on mobile and emerging technologies. This acquisition would help Face book to to expand its \'virtual reality\' business and to integrate the 3DCeption technology into its own VR projects. In March 2016, Facebook acquired Masquerade Technologies Inc., which specializes in the fields of machine learning, face detection and tracking, facial expression recognition, 3D-graphics and visual effects. Masquerade developed several apps including MSQRD face-swapping selfie app. This acquisition is in line with company\\u2019s strategy to give emphasis on expanding its video features, including its video editing tools to add features like stickers and texts on images. As a part of this initiative the company also acquired video-compression company QuickFire Networks, which quickly convert video formats and allow them to be downloaded with less bandwidth and without a loss in video quality. In FY2015, Facebook acquired Tugboat Yards Inc., a startup company with a tool that publishers and other groups could use to let fans make contributions in exchange for subscriptions and other services. This acquisition would help Facebook to control publishing on the web.  The company acquired personalized shopping search engine TheFind which would help improve its commerce ads. Facebook acquired Wit.ai, a Y Combinator startup, which offers an API for building voice-activated interfaces.", "Sequence": "2", "Type": "Opportunities", "Id": "227437", "Title": "Strategic Acquisitions"}, {"Description": "Many corporate institutions are now turning up to Social media to engage their customers and drive their business in line with their requirements and changing preferences. The usage of social media helps the companies in knowing what are your customers, competitors, and industry insiders potentially saying about their company and can step ahead in protecting their brand image by being in active on those social media websites. For example, Nike has been able to build their brand and establish strong avenues of interactions with their customers through this social network. The hotel industry has gone a tremendous change by using social media to communicate and taking the relationship beyond the booking transaction. The hotel can find out what pillow guests prefer, the drinks they want in the minibar or the type of room they need. Personalized service can keep a guest coming back, and that, in turn, helps hotels hold the line on room prices. With business houses understanding the need of social media marketing, Facebook can see much increase in activities at its site.", "Sequence": "7", "Type": "Opportunities", "Id": "123856", "Title": "The Need of Social Engagement"}]}};
        
        swot_html = '';
        for1_html = '';
        for(var key in swot_json.swot){
            for2_html = '';
            for1_html = '';
            //console.log("\n key = ",key);
            for(var values in swot_json.swot[key]){
                //console.log("\n values = ",swot_json.swot[key][values]);
                //console.log("\n Title = ",swot_json.swot[key][values].Title);
                //console.log("\n Description = ",swot_json.swot[key][values].Description);
                if(swot_json.swot[key][values].Title && swot_json.swot[key][values].Description){
                    for1_html += '<li>'+ swot_json.swot[key][values].Title +'<ul class="swot-child"><li>'+ swot_json.swot[key][values].Description +'</li></ul></li>';
                }
            }
            for2_html += '<ul class="swot-parent">' + for1_html + '</ul>';
            $("#" + key).html(for2_html);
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
     console.log("connect")
    socket.emit('authenticate', {token: username , timestamp : timestmp});
    initial_flag = 1;
});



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

socket.on('resp_company', function(data) { //connected event
    console.log(data);
    companySuggetions(data);

});



socket.on('ur_id', function(data) { //connected event
    stats = data.stats;
    changeStats(stats);
    myId = data.conId;
});

function changeStats(stats) {
    var status = stats.status;
}

function sendClickData(data){
    var dataTosSend = {"_id":data};
    socket.emit("message",dataTosSend);
}

function companySuggetions(data)
{
    html = "";
    for(row in data){
        if(data[row]._id &&  data[row].company_name) 
            html += '<li class="ui-li-select"  data-value="'+data[row]._id+'" >'+data[row].company_name+'</li>'; 
    }
    $(".ui-autocomplete").html(html);
    $(".ui-autocomplete").removeClass('ui-helper-hidden-accessible');
    $(".ui-li-select").on('click',function(){
        console.log($(this).attr('data-value'));

        sendClickData($(this).attr('data-value'));
        $(".ui-autocomplete").addClass('ui-helper-hidden-accessible');

    });
    
						
}

jQuery( document ).ready(function() {
    
    
    $(".ui-li-select").on('click',function(){
        console.log($(this).attr('data-value'));
    });
    
    function sendChat() {
        var chatMsg = $("#search_bar").val();
        if (stats.status === true) {
            if (chatMsg.trim() !== '') {

                var date = new Date();
                var timestamp = date.toString("dd MMM yyyy hh:mm:ss");
                date = new Date(timestamp);
                var time_stamp = date.getTime();
                time_stamp = time_stamp /1000;
                var dataTosSend = {'query': chatMsg, 'timestamp': time_stamp };
                
                socket.emit('message', dataTosSend);
                //$("#search_bar").val('');
            }
        } else {
            console.log("\n Communication status is offline!!!");
            //Materialize.toast('Communication status is offline!!!', 3000, 'rounded red');
        }
    }


    $('#search_bar').keypress(function(event) {
        var keycode = event.keyCode || event.which;
        if(keycode == '13') {
            sendChat();
        }
    });
    $('#search_button').click(function() {
        sendChat();
    });

});
