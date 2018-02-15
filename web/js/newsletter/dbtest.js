var mysql      = require('mysql');
var connection = mysql.createConnection({
  host     : '192.168.1.131',
  // host     : '127.0.0.1',
  user     : 'root',
  password : 'punit',
  database : 'askHR'
});
 
console.log('DB Connection started!!!');
connection.on('connection', function (connection) {
  
  console.log('DB Connection established!!!');
  // Below never get called
  connection.on('error', function (err) {
    console.error(new Date(), 'MySQL error', err.code);
  });
  connection.on('close', function (err) {
    console.error(new Date(), 'MySQL close', err);
  });
  connection.on('end', function (err) {
    console.error(new Date(), 'MySQL end', err);
  });
});


var params = {
                AD_ID: 1,
                SURVEY_NAME: 'asdfasdf',            
                STATUS: '0',
                TIMESTAMP: 'sdfasd'
            };

connection.query('INSERT INTO SURVEY SET ?', params, function (error, results, fields) {
                        if (error) {
                            console.log("error ocurred while inserting data into tenant_documents ", error);                            
                           
                        } else {

                            console.log("SUCCESS ", results);
                        }
                      });

connection.end();