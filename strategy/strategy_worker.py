import requests
import json
import pdb
import sys
import gearman
# from copy import deepcopy
import pickle
from socketIO_client import SocketIO
import time
from time import sleep
import traceback

# socketIO = SocketIO('localhost', 8054, transports=['websocket'])
socketIO = SocketIO('localhost', 8054)

class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()
        
class OverviewStrategyCaller():
    def __init__(self):
        # with open("./web/config.json") as filename:
        #     self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./web/ui_config.json") as ui_file:
            self.ui_config = json.load(ui_file)
        
        self.overview_obj = OverviewScrapper()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task(str(self.worker_names["overview_swot"]), self.getStrategyMain)
        
    def getStrategyMain(self, gearman_job, gearman_data):
        data_Visualize_dict = []
        try:
            print "inside main ..........."
            page_number = ""
            company_name = ""
            json_data = json.loads(gearman_data.data)
            # self.login()
            print "\n inside main...", json.dumps(json_data, indent = 4)
            if "company_data" in json_data:
                company_dict = json_data["company_data"]
                if company_dict and company_dict[0]:
                    page_number = str(company_dict[0]['result_page']).lower().strip()
                    company_name = str(company_dict[0]['search_term']).lower().strip()
                    company_id = str(company_dict[0]['pid']).lower().strip()
                
                self.req_obj = pickle.loads(json_data["req_obj_kable"])
                self.scrap(page_number, company_name, company_id)
                
                # if os.path.isfile("./data/" + company_id +".json"):
                #     self.ict_data_transformation.main()
                # self.display_data.main()
                try:
                    with open("./data/" + company_id +".json", "r") as dj:
                        data_Visualize_dict = json.load(dj)
                except:
                    print "File not found for strategy"
                print data_Visualize_dict
                if data_Visualize_dict:
                    socketIO.emit('tata_strategy', {'strategy_data': data_Visualize_dict, "sId" : json_data["socket_id"]})
        except Exception as e:
            print "\n Error in Strategy main : ", traceback.format_exc()
        print "Response send"
        return json.dumps(data_Visualize_dict)
        
        
if __name__ == '__main__':
    print "waiting for request:\n"
    try:
        SocketConnection().connect()
        OverviewStrategyCaller().gm_worker.work()
    except:
        # pass
        SocketConnection().disconnect()
            

