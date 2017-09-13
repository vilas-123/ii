import traceback
import gearman
import json

class StrategyFormatMaker(object):
    def __init__(self):
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./web/ui_config.json") as ui_file:
            self.ui_config = json.load(ui_file)
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("make_strategy_data", self.prepareStrategyData)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])

    def prepareStrategyData(self, gjob, gdata):
        try:
            print "getting Strategy...!!!"
            json_data = json.loads(gdata.data)
            output_data = {}
            output_data["text"] = "Annual Report@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(json_data["timestamp"])+"_"+ str(1) +"_"+str(json_data["crawler_name"])
            output_data["subtext"] = {
                                        "sub_heading" : "",
                                        "subtext" : [{
                                                    "subtext" : [],
                                                    "heading" : ""
                                                    }],

                                    }
            if "strategy_output" in json_data:
                strategy_data = map(lambda x: x[0], json_data["strategy_output"])
                output_data["subtext"]["subtext"][0]["subtext"].extend(strategy_data)
            if "data" in json_data:
                json_data["data"]["data"] = []
                if output_data["subtext"]["subtext"][0]["subtext"]:
                    json_data["data"]["data"].append(output_data)
            self.gm_client.submit_job(str(self.worker_names["strategy_accumulator"]), json.dumps(json_data), background = True)
            print "data is send=====>"
        except Exception as e:
            print traceback.format_exc()
        return json.dumps({})

if __name__ == "__main__":
    fm_obj = StrategyFormatMaker()
    fm_obj.gm_worker.work()
