import json
# from gearman import GearmanClient, GearmanWorker
# from pymongo import MongoClient
# from helper.cleaner import Cleaner
import traceback
import gearman
# from socketIO_client import SocketIO
# from financial.fin import GeneratePattern
# socketIO = SocketIO('localhost', 8054, transports=['websocket'])

class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()


class GetMongoData(object):

    def __init__(self):
        # self.client = MongoClient()
        # self.cln_obj = Cleaner()
        # self.generate_pattern_obj = GeneratePattern()
        # self.source_db = self.client["tata_company_data"]
        # self.collection_dict = {"tata_people_collection": { "event": "tata_people", "key": "people_data"},
        #                         "tata_finance_collection": { "event": "tata_finance", "key": "finance"},
        #                         "tata_geographic_collection": { "event": "tata_geographic_presence", "key": "geographic_presence_data"},
        #                         "tata_ict_collection": { "event": "tata_ict", "key": "ict_data"},
        #                         "tata_overview_collection": { "event": "tata_overview", "key": "overview_data"},
        #                         "tata_recent_development_collection": { "event": "tata_recent_development", "key": "recent_development_data"},
        #                         "tata_strategy_collection": { "event": "tata_strategy", "key": "strategy_data"},
        #                         "tata_swot_collection": { "event": "tata_swot", "key": "swot_data"}
        #                         }
        print "\n Inside get from mongo (Refresh call) : "
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("refill_tabs", self.run)
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])


    # def getAllData(self, company_name , collection_name):
    #     result = {}
    #     try:
    #         source_collection = self.source_db[collection_name]
    #         records = source_collection.find({"company_name": company_name})
    #         for record  in records:
    #             result = record["company_data"]
    #             break
    #     except:
    #         print "\t\t Exception in getAllData: ", traceback.format_exc()
    #     return result
    #
    # def makeFinanceData(self, data_to_send):
    #     filled_list = []
    #     flag_flush1 = False
    #     flag_flush2 = False
    #
    #     if "yearly" in data_to_send and data_to_send["yearly"] :
    #         for key,value in data_to_send["yearly"].items():
    #             if value:
    #                filled_list.append(key)
    #             else:
    #                 del data_to_send["yearly"][key]
    #         if not filled_list:
    #             data_to_send["yearly"] = {}
    #             flag_flush1 = True
    #     else:
    #         flag_flush1 = True
    #     if "quarterly" in data_to_send and data_to_send["quarterly"] :
    #         for key,value in data_to_send["quarterly"].items():
    #             if value:
    #                filled_list.append(key)
    #             else:
    #                 del data_to_send["quarterly"][key]
    #         if not filled_list:
    #             data_to_send["quarterly"] = {}
    #             flag_flush2 = True
    #     else:
    #         flag_flush2 = True
    #
    #     if (flag_flush1 and flag_flush2):
    #         data_to_send = {}
    #
    #     if data_to_send:
    #         data_to_send = self.generate_pattern_obj.startProcess(data_to_send)
    #     return data_to_send

    # def run(self, job , jobData):
    #     print "in job-----"
    #     req_data =  json.loads(jobData.data);
    #     company_name = req_data["company"]
    #     company_name = self.cln_obj.synonymsMatch(company_name, True)
    #     socket_id = req_data["socket_id"]
    #     flag = True
    #     for collection_name in self.collection_dict:
    #         data = self.getAllData(str(company_name), collection_name)
    #         if collection_name == "tata_finance_collection" and data:
    #             data = self.makeFinanceData(data)
    #         if collection_name == "tata_people_collection" and data:
    #             data = json.dumps(data)
    #         if data:
    #             flag = False
    #             socketIO.emit(self.collection_dict[collection_name]["event"], {self.collection_dict[collection_name]["key"]: data, "sId" : socket_id})
    #
    #     if flag:
    #         socketIO.emit("data_not_found", {"notfound":"notfound", "sId" : socket_id})
    #
    #     return "done"

    def run(self, job, jobData):
        try:
            data_dict =  json.loads(jobData.data)
            print "\n Received Data : ", json.dumps(data_dict, indent = 4)
            data_to_send = {'query':"",
                            'user': 'customer',
                            "channel": "ui",
                            "remote_ip": data_dict["remote_ip"],
                            "_id" : data_dict["_id"],
                            "uId" : data_dict["socket_id"],
                            "timestamp" : data_dict["timestamp"],
                            "url_id" : data_dict["url_id"],
                            "user_id": data_dict["user_id"]
                            }
            print "\n data to send : ", json.dumps(data_to_send)
            self.gm_client.submit_job(str(self.config["refresh_call"]), json.dumps(data_to_send), background = True)
        except Exception as e:
            print "\n error in refill all tabs run : ", traceback
        return json.dumps({})

if __name__ == '__main__':
    GetMongoData().gm_worker.work()
