function dbConnObj(){
var mysql = arguments[0]
var config = arguments[1]
console.dir('config'+config)
var dbConnectionInfo = {
  host     : config.mysql_ip,
  user     : config.mysql_db_username,
  password : config.mysql_db_pswd,
  database : config.mysql_db
};
return mysql.createConnection(dbConnectionInfo); 

//return dbconnection;
// dbconnection.connect(function(err){

//   if (err) {
//         console.log("MySql Connection Err:",err.code)
//       }
//       else{
//           console.log("MySql Connected")
//           return dbconnection;
//         }
// })



//return dbconnection;

}



module.exports = {dbConnObj};
