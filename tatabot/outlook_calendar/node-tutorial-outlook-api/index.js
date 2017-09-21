// Copyright (c) Microsoft. All rights reserved. Licensed under the MIT license. See full license at the bottom of this file.
var fs = require('fs');
var server = require('./server');
var router = require('./router');
var pages = require('./pages');
var authHelper = require('./authHelper');
var outlook = require('node-outlook');
var moment = require('moment');
var config = JSON.parse(fs.readFileSync('./config.json', 'utf8'));
console.log("config : ", config);
//var pickle = require('pickle');
var gearmanip = config.gearmanip;
var gearmanport = config.gearmanport;
var Gearman = require("node-gearman");
var gearman_client = new Gearman(gearmanip, gearmanport);
//Replacing writejson with Mongo;
var MongoClient = require('mongodb').MongoClient;
var mongo_url = "mongodb://localhost:27017/tata_company_data";


var handle = {};
handle['/'] = home;
handle['/authorize'] = authorize;
handle['/mail'] = mail;
handle['/calendar'] = calendar;
//handle['/contacts'] = contacts;

server.start(router.route, handle);

function home(response, request) {
  console.log('Request handler \'home\' was called.');
  response.writeHead(200, {'Content-Type': 'text/html'});
  response.write(pages.loginPage(authHelper.getAuthUrl()));
  //response.write('<p>Please <a href="' + authHelper.getAuthUrl() + '">sign in</a> with your Office 365 or Outlook.com account.</p>');
  response.end();
}

var url = require('url');
function authorize(response, request) {
  console.log('Request handler \'authorize\' was called.');

  // The authorization code is passed as a query parameter
  var url_parts = url.parse(request.url, true);
  var code = url_parts.query.code;
  console.log('Code: ' + code);
  authHelper.getTokenFromCode(code, tokenReceived, response);
}

function tokenReceived(response, error, token) {
  console.log('in token received');
  if (error) {
    console.log('Access token error: ', error.message);
    response.writeHead(200, {'Content-Type': 'text/html'});
    response.write('<p>ERROR: ' + error + '</p>');
    response.end();
  } else {
    getUserEmail(token.token.access_token, function(error, email){
      if (error) {
        console.log('getUserEmail returned an error: ' + error);
        response.write('<p>ERROR: ' + error + '</p>');
        response.end();
      } else if (email) {
        console.log('in get user email');
        
        var cookies = ['node-tutorial-token=' + token.token.access_token + ';Max-Age=4000',
                       'node-tutorial-refresh-token=' + token.token.refresh_token + ';Max-Age=4000',
                       'node-tutorial-token-expires=' + token.token.expires_at.getTime() + ';Max-Age=4000',
                       'node-tutorial-email=' + email + ';Max-Age=4000'];
        console.log("cookies  : : \n", cookies);
        cookie_json = convertCookiesToJson(cookies, token.token.expires_at);
        console.log("cookie_json  : : \n", cookie_json);
        //writeJson(cookie_json);
        
        //added mongo db functionality
        //pummel_mongo(cookie_json);
        gearmanCall(cookie_json);
        response.setHeader('Set-Cookie', cookies);
        response.writeHead(302, {'Location': config.webapp_ip + ":" + config.webapp_port + "/calendar"});
        response.end();
      }
    });
  }
}

function convertCookiesToJson(cookies, expiry_date){
  var cookies_json = {"access_token":"","refresh_token":"","expiry_date":"","email":""};
  cookies_json.access_token = cookies[0].split(";")[0].replace("node-tutorial-token=","");
  cookies_json.refresh_token = cookies[1].split(";")[0].replace("node-tutorial-refresh-token=","");
  cookies_json.expiry_date = expiry_date.toString();
  cookies_json.email = cookies[3].split(";")[0].replace("node-tutorial-email=","");
  return cookies_json;
}

function writeJson(json){
  fs.exists('cookies.json', function(exists){
    if(exists){
        console.log("yes cookies file exists");
        fs.readFile('cookies.json', function readFileCallback(err, data){
        if (err){
            console.log(err);
        } else {
        obj = JSON.parse(data);
        obj[json.email] = json;
        var added_data = JSON.stringify(obj, null, space=4);
        console.log("to be written :: ", added_data);
        fs.writeFile('cookies.json', added_data);
        }});
    } else {
        console.log("file not exists");
        var obj = {};
        obj[json.email] = json;
        var added_data = JSON.stringify(obj, null,space=4);
        fs.writeFile('cookies.json', added_data);
        }
    });
  //console.log(fs.readFileSync('cookies.json', 'utf8'));
}
/*
function writePickle(json){
  fs.exists('cookies.pkl', function(exists){
    if(exists){
        console.log("yes cookies file exists");
        fs.readFile('cookies.pkl', function readFileCallback(err, data){
        if (err){
            console.log(err);
        } else {
        obj = pickle.loads(data);
        obj[json.email] = json;
        var added_data = pickle.dumps(obj);
        fs.writeFile('cookies.pkl', added_data);
        }});
    } else {
        console.log("file not exists");
        var obj = {};
        console.log("json : : ",json);
        obj[json.email] = json;
        //var added_data = pickle.dumps(obj);
        pickle.dump('cookies.pkl',obj);
        //fs.writeFile('cookies.pkl', added_data);
        }
    });
}
*/
function getUserEmail(token, callback) {
  // Set the API endpoint to use the v2.0 endpoint
  outlook.base.setApiEndpoint(config.api_endpoint);

  // Set up oData parameters
  var queryParams = {
    '$select': 'DisplayName, EmailAddress',
  };

  outlook.base.getUser({token: token, odataParams: queryParams}, function(error, user){
    if (error) {
      callback(error, null);
    } else {
      callback(null, user.EmailAddress);
    }
  });
}

function getValueFromCookie(valueName, cookie) {
  if (cookie.indexOf(valueName) !== -1) {
    var start = cookie.indexOf(valueName) + valueName.length + 1;
    var end = cookie.indexOf(';', start);
    end = end === -1 ? cookie.length : end;
    return cookie.substring(start, end);
  }
}





gearman_client.registerWorker("check_data_flag", function(payload, worker){
    if(!payload){
        worker.error();
        return;
    }
    var data_from_outlook = JSON.parse(payload);
    console.log("outlook data : ",data_from_outlook);
    //socket.emit('message',JSON.stringify(data_from_outlook));    
    //  function response_outlook(response_outlook_flag) {
    //     return_flag = response_outlook_flag.return_flag;
    //     worker.end(JSON.stringify(response_outlook_flag)); 
    //   }
      //socket.on('resp_message_outlook', response_outlook);
});

gearman_client.registerWorker("test_session", function(payload, worker){
    if(!payload){
        worker.error();
        return;
    }
    var reversed = JSON.parse(payload);
    console.log("payload", reversed);
    //var sess = reversed.sessionId.sessionId;
    ////console.log("\n\n\n sess",sess);
    //  var msg = new builder.Message()
    //     .address(sess)
    //     .text(reversed.response_text);
    //  bot.send(msg);
    //
    //worker.end(reversed);
});










function getAccessToken(request, response, callback) {
  var expiration = new Date(parseFloat(getValueFromCookie('node-tutorial-token-expires', request.headers.cookie)));
  console.log("expiration ====== ", expiration);
  console.log("date ====== ", new Date());
  if (expiration.getTime() <= new Date().getTime()) {
    // refresh token
    console.log('TOKEN EXPIRED, REFRESHING');
    var refresh_token = getValueFromCookie('node-tutorial-refresh-token', request.headers.cookie);
    authHelper.refreshAccessToken(refresh_token, function(error, newToken){
      if (error) {
        callback(error, null);
      } else if (newToken) {
        var cookies = ['node-tutorial-token=' + newToken.token.access_token + ';Max-Age=4000',
                       'node-tutorial-refresh-token=' + newToken.token.refresh_token + ';Max-Age=4000',
                       'node-tutorial-token-expires=' + newToken.token.expires_at.getTime() + ';Max-Age=4000'];
        response.setHeader('Set-Cookie', cookies);
        callback(null, newToken.token.access_token);
      }
    });
  } else {
    // Return cached token
    var access_token = getValueFromCookie('node-tutorial-token', request.headers.cookie);
    callback(null, access_token);
  }
}

function mail(response, request) {
  console.log('in mail >>>>>>>>>');
  getAccessToken(request, response, function(error, token) {
    console.log('Token found in cookie: ', token);
    var email = getValueFromCookie('node-tutorial-email', request.headers.cookie);
    console.log('Email found in cookie: ', email);
    if (token) {
      response.writeHead(200, {'Content-Type': 'text/html'});
      response.write('<div><h1>Your inbox</h1></div>');

      var queryParams = {
        '$select': 'Subject,ReceivedDateTime,From,IsRead',
        '$orderby': 'ReceivedDateTime desc',
        '$top': 10
      };

      // Set the API endpoint to use the v2.0 endpoint
      outlook.base.setApiEndpoint(config.api_endpoint);
      // Set the anchor mailbox to the user's SMTP address
      outlook.base.setAnchorMailbox(email);

      outlook.mail.getMessages({token: token, folderId: 'inbox', odataParams: queryParams},
        function(error, result){
          if (error) {
            console.log('getMessages returned an error: ' + error);
            response.write('<p>ERROR: ' + error + '</p>');
            response.end();
          }
          else if (result) {
            console.log('getMessages returned ' + result.value.length + ' messages.');
            response.write('<table><tr><th>From</th><th>Subject</th><th>Received</th></tr>');
            result.value.forEach(function(message) {
              console.log('  Subject: ' + message.Subject);
              var from = message.From ? message.From.EmailAddress.Name : 'NONE';
              response.write('<tr><td>' + from +
                '</td><td>' + (message.IsRead ? '' : '<b>') + message.Subject + (message.IsRead ? '' : '</b>') +
                '</td><td>' + message.ReceivedDateTime.toString() + '</td></tr>');
            });

            response.write('</table>');
            response.end();
          }
        });
    } else {
      response.writeHead(200, {'Content-Type': 'text/html'});
      response.write('<p> No token found in cookie!</p>');
      response.end();
    }
  });
}

function buildAttendeeString(attendees) {

  var attendeeString = 'wut';
  if (attendees) {
    attendeeString = '';

    attendees.forEach(function(attendee) {
      attendeeString += '<p>Name:' + attendee.EmailAddress.Name + '</p>';
      attendeeString += '<p>Email:' + attendee.EmailAddress.Address + '</p>';
      attendeeString += '<p>Type:' + attendee.Type + '</p>';
      attendeeString += '<p>Response:' + attendee.Status.Response + '</p>';
      attendeeString += '<p>Respond time:' + attendee.Status.Time + '</p>';
    });
  }

  return attendeeString;
}


function calendar(response,request){
  //console.log("request.headers  : : ",request.headers);
  getAccessToken(request, response, function(error, token) {
    console.log('Token found in cookie: ', token);
    var email = getValueFromCookie('node-tutorial-email', request.headers.cookie);
    console.log('Email found in cookie: ', email);
  if (token === undefined || email === undefined) {
    console.log('/get events called while not logged in');
    return;
  }

  console.log('>>>>>>>>>email\n',email);
  // Set the endpoint to API v2
  outlook.base.setApiEndpoint(config.api_endpoint);
  // Set the user's email as the anchor mailbox
  outlook.base.setAnchorMailbox(email);
  // Set the preferred time zone
  //outlook.base.setPreferredTimeZone('GMT Standard Time');
  outlook.base.setPreferredTimeZone(config.timezone);
  //requestuestUrl = outlook.base.apiEndpoint() + '/Me/Events';
  requestuestUrl = outlook.base.apiEndpoint() + '/Me/CalendarView';
  //var dt = new Date();
  var startDate = moment();//.utcOffset("+05:30");
  var endDate = moment(startDate).add(1, 'days');
  // The start and end date are passed as query parameters
  console.log("datetime formatted  ",startDate.toISOString()," and ISO ",endDate.toISOString());
  var params = {
    startDateTime: startDate.toISOString(),//formatDate(startDate), //"2017-05-24T05:00:00",
    endDateTime:  endDate.toISOString()//formatDate(endDate) //"2017-05-25T05:00:00"
  };
  var apiOptions = {
    url: requestuestUrl,
    token: token,
    query : params
  };

  outlook.base.makeApiCall(apiOptions, function(error, res) {
    if (error) {
      console.log(JSON.stringify(error));
    }
    else {
      if (res.statusCode !== 200) {
        console.log('API Call returned ' + res.statusCode);
      }
      else {
        var events_json = {};
        if (res.body.value){
          response.writeHead(200, {'Content-Type': 'text/html'});
          response.write(pages.syncPage(email, res.body.value));
          //console.log('>>>>>>>>>>>responseponse.body.value\n',response.body.value);
          events_json.email = email;
          events_json.access_token = token;
          events_json.events = [];
          (res.body.value).forEach(function(val){
            var dict = {};
            dict.subject = val.Subject;
            dict.body = val.BodyPreview;
            dict.is_organizer = val.IsOrganizer;
            dict.start = val.Start;
            dict.created = val.CreatedDateTime;
            dict.original_timezone = val.OriginalStartTimeZone;
            dict.start_date = val.Start.DateTime;
            dict.timezone = val.Start.TimeZone;
            //console.log("start date >>> ",val.Start.DateTime);
            //console.log("start timezone >>> ",val.Start.TimeZone);
            dict.end = val.End;
            dict.organizer_name = val.Organizer.EmailAddress.Name;
            dict.organizer_email = val.Organizer.EmailAddress.Address;
            dict.attendees = val.Attendees;
            dict.id = val.Id;
            //console.log('dictionary ==== ',dict);
            events_json.events.push(dict);
            });
          console.log('events_json ==== \n',events_json);
          //gearmanCall(events_json);
          //console.log('>>>>>>>>>>>>>>>>>>>>>>>>>', JSON.stringify((responseponse.body.value[0]).Organizer.EmailAddresponses));
          }

        //else {
        //  gearmanCall(events_json);
        //}
      }
    }
  });
  });
}


function gearmanCall(events_json){
  var job = gearman_client.submitJob('tcs_calendar', JSON.stringify(events_json));
  job.on("data", function(data){
      //var jsonContent = JSON.parse(data);
      console.log('return of gearman == ',data);
  });
  job.on("end", function(){
      console.log("Job completed!");
  });
  job.on("error", function(error){
      console.log(error.message);
  });
}

function contacts(response, request) {
  var token = getValueFromCookie('node-tutorial-token', request.headers.cookie);
  console.log('Token found in cookie: ', token);
  var email = getValueFromCookie('node-tutorial-email', request.headers.cookie);
  console.log('Email found in cookie: ', email);
  if (token) {
    response.writeHead(200, {'Content-Type': 'text/html'});
    response.write('<div><h1>Your contacts</h1></div>');

    var queryParams = {
      '$select': 'GivenName,Surname,EmailAddresses',
      '$orderby': 'GivenName asc',
      '$top': 5
    };

    // Set the API endpoint to use the v2.0 endpoint
    outlook.base.setApiEndpoint(config.api_endpoint);
    // Set the anchor mailbox to the user's SMTP address
    outlook.base.setAnchorMailbox(email);

    outlook.contacts.getContacts({token: token, odataParams: queryParams},
      function(error, result){
        if (error) {
          console.log('getContacts returned an error: ' + error);
          response.write('<p>ERROR: ' + error + '</p>');
          response.end();
        } else if (result) {
          console.log('getContacts returned ' + result.value.length + ' contacts.');
          response.write('<table><tr><th>First name</th><th>Last name</th><th>Email</th></tr>');
          result.value.forEach(function(contact) {
            var email = contact.EmailAddresses[0] ? contact.EmailAddresses[0].Address : 'NONE';
            response.write('<tr><td>' + contact.GivenName +
              '</td><td>' + contact.Surname +
              '</td><td>' + email + '</td></tr>');
          });

          response.write('</table>');
          response.end();
        }
      });
  } else {
    response.writeHead(200, {'Content-Type': 'text/html'});
    response.write('<p> No token found in cookie!</p>');
    response.end();
  }
}


function pummel_mongo(cookies_json){
  console.log("====================++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++======================");
  console.log(cookies_json);
  console.log("====================++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++======================");

  MongoClient.connect(mongo_url, function(err, db) {
    if (err) throw err;
    
    //db.createCollection("calender", function(err, res) {
    //if (err) throw err;
    //console.log("Collection created!++++++++++++++++++++++++++++++++++++++++++++");
    //});
    
    //db.collection("calender").drop(function(err, delOK) {
    //  if (err) throw err;
    //  if (delOK) console.log("Collection deleted++++++++++++++++++++++++++++++++++++++++++++++++");
    //  db.close();
    //});
    
  //  db.collection("calender").insertMany([cookies_json], function(err, res) {
  //  if (err) throw err;
  //  console.log("Number of documents inserted: " + res.insertedCount);
  //  db.close();
  //});
  //                                   
                                     
  db.collection('tata_calendar_credentials').update(
  {email: cookies_json.email }, // query
  cookies_json, // replacement, replaces only the field "hi"
  {upsert : true} // options
  );
  db.close();                                   
  });
}
  
  




/*
  MIT License:

  Permission is hereby granted, free of charge, to any person obtaining
  a copy of this software and associated documentation files (the
  ""Software""), to deal in the Software without restriction, including
  without limitation the rights to use, copy, modify, merge, publish,
  distribute, sublicense, and/or sell copies of the Software, and to
  permit persons to whom the Software is furnished to do so, subject to
  the following conditions:

  The above copyright notice and this permission notice shall be
  included in all copies or substantial portions of the Software.

  THE SOFTWARE IS PROVIDED ""AS IS"", WITHOUT WARRANTY OF ANY KIND,
  EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
  MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
  NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE
  LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
  OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
  WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
*/
