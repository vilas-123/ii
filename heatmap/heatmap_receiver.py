import json
import gearman
from socketIO_client import SocketIO
import traceback
from copy import deepcopy

class HeatmapReceiver():
    def __init__(self):
        print("HEATMAP RECIVER Listining.............!!!")
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        # with open("./common/worker_name.config") as worker_names:
        #     self.worker_names = json.load(worker_names)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_heatmap_reciever", self.main )
        self.source_names = ["tata_heatmap_excel", "tata_heatmap_sfdc"]

    def main(self, gjob, gdata):
        try:
            data_dict = json.loads(gdata.data)
            company_dict = data_dict.get("company_data",[])
            timestamp = data_dict.get("timestamp","")
            socket_id = data_dict.get("socket_id","")
            unique_id = socket_id + "_" + str(timestamp)
            data_dict.update({"unique_id": unique_id,"company_data":company_dict})

            print ":::----- CALL TO CRAWLERS ------:::: ", unique_id
            for worker in self.source_names:
                print worker + ","
                self.gm_client.submit_job(worker, json.dumps(data_dict), background= True)
        except Exception as e:
            print traceback.format_exc()
        return json.dumps({})

if __name__ == '__main__':
    HeatmapReceiver().gm_worker.work()
