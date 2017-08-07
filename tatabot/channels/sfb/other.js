var fs = require("fs");
var sfb_config = JSON.parse(fs.readFileSync('./sfb_config.json', 'utf8'));
var net = require('net');
var Gearman = require("node-gearman");
var gearmanip = sfb_config.gearmanip;
var gearmanport = sfb_config.gearmanport;
var serverIp = sfb_config.serverip;
var serverPort = sfb_config.serverport;
var gearman_client = new Gearman(gearmanip, gearmanport);
var StringDecoder = require('string_decoder').StringDecoder;
var decoder = new StringDecoder('utf8');

console.log("\nSFB Node starting at ", serverPort);

var netServer = net.createServer(function(c) {

  console.log('client connected');

	c.on('data', function(data){
    var textChunk = decoder.write(data);
	console.log("data from sfb : ",textChunk, "type : ", typeof(textChunk));
  gearman_client.connect();
	var job = gearman_client.submitJob("sfb_node_to_main_node",textChunk);
  job.on("data", function(data){
    //var reply = data.toString("utf-8");
    var reply = JSON.parse(data);
    console.log("Gearman job result:",JSON.stringify(reply));
    c.write(data);
    job.on("end", function(){
      console.log("Job completed!");
  });
  
  job.on("error", function(error){
      console.log(error.message);
  });
  });
  
 });

  c.on('end', function() {
    console.log('client disconnected');
  });

});

// main service listing to any service connection on port 8124
netServer.listen(serverPort,serverIp);

