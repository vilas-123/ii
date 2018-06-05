import json
import gearman
import traceback
from common.platform_redis import PlatfromCacheDb

class HeatmapReceiver():
    def __init__(self):
        print("HEATMAP RECIVER Listining.............!!!")
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["heatmap"]), self.main )
        self.source_names = ["tata_heatmap_excel", "tata_heatmap_sfdc"]
        self.cache_obj = PlatfromCacheDb()


    def main(self, gjob, gdata):
        try:
            data_dict = json.loads(gdata.data)
            company_dict = data_dict.get("company_data",[])
            company_id = company_dict[0]["id"]
            data_dict["receiver_to_sender"] = False

            timestamp = data_dict.get("timestamp","")
            socket_id = data_dict.get("socket_id","")
            unique_id = socket_id + "_" + str(timestamp)
            data_dict["platform_redis_data"] = self.cache_obj.getTabData("heatmap", company_id)
            
            data_dict.update({"unique_id": unique_id,"company_data":company_dict})
            if not data_dict["platform_redis_data"]:
                # data_dict["receiver_to_sender"] = False
                print ":::----- CALL TO CRAWLERS ------:::: ", unique_id
                for worker in self.source_names:
                    print worker + ","
                    self.gm_client.submit_job(worker, json.dumps(data_dict), background= True)
                data_dict['crawler_name'] = 'heatmap_receiver'
                data_dict["data"] = {}
                self.gm_client.submit_job("tata_heatmap_accumulator", json.dumps(data_dict), background= True)


            else:
                print "redis data found"
                data_dict["endmost"] = True
                data_dict["receiver_to_sender"] = True
                print "call sent to sender"
                self.gm_client.submit_job("tata_heatmap_sender", json.dumps(data_dict), background= True)
                data_dict["data"] = data_dict["platform_redis_data"]
                data_dict['crawler_name'] = 'heatmap_receiver'
                print "call sent to accumulator"
                self.gm_client.submit_job("tata_heatmap_accumulator", json.dumps(data_dict), background= True)
                
        except Exception as e:
            print traceback.format_exc()
        return json.dumps({})

if __name__ == '__main__':
    HeatmapReceiver().gm_worker.work()
