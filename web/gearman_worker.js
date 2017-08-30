var fs = require("fs");
var ui_config = JSON.parse(fs.readFileSync('./ui_config.json', 'utf8'));
var Gearman = require("node-gearman");
var gearmanip = ui_config.gearmanip;  //"127.0.0.1";
var gearmanport = ui_config.gearmanport;  //4730;
var gearman_worker = new Gearman(gearmanip, gearmanport);
var gearman_client = new Gearman(gearmanip, gearmanport);

console.log("\nMain node gearman worker is starting ...\n\n");

gearman_worker.registerWorker("sfb_node_to_main_node",function(data, worker){
	console.log("in gearman worker");
	data_json = JSON.parse(data);
	var date_obj = new Date();
	data_json.timestamp = date_obj.getTime();
	data = JSON.stringify(data_json);
	if (!data){
		worker.error();
		return;
	}
	var job = gearman_client.submitJob("tatacomms_chatworker", data, background = false);
         job.on("data", function(data){
			console.log("data reached node gearman worker from chat worker : ", data);
            var jsonContent = JSON.parse(data);
            console.log("data reached node gearman worker from chat worker : ", jsonContent.response_text);
			job.on("end", function(){
				console.log("job ended");
				if(jsonContent !== undefined && 'response_text' in jsonContent){
					worker.end(JSON.stringify(jsonContent));
				}
			 });
	
			 job.on("error", function(error){
				console.log(error.message);
			 });
        });
});