from pymongo import MongoClient
import traceback
import json
from gearman import GearmanClient,GearmanWorker

class MongoReader(object):

    def __init__(self):
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("mongo_reader", self.interface)
        self.read_config()
        if self.config["mongo_security_flag"]:
            self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.client = MongoClient()
        self.source_db = self.client["tata_company_data"]
        self.operation_function_mapper = {
          "getCompanyData":self.getCompanyData,
          "readRecentBlacklist":self.readRecentBlacklist,
          "getRDCrawledTimestamp":self.getRDCrawledTimestamp,
          "getSSCrawledTimestamp" : self.getSSCrawledTimestamp
        }
        print ("LOADED")
    
    def log_traceback(self,ex,ex_traceback = None):
        alert = {
            "alert": " :: MONGO READER ERROR :: ",
            "recipients" : ["vishwvir@lightinfosys.com"]
        }
        if ex_traceback is None:
            ex_traceback = ex.__traceback__
        alert["alert"] = alert["alert"] + "".join(traceback.format_exception(ex.__class__, ex, ex_traceback))
        self.gm_client.submit_job("alert_about_issues", json.dumps(alert), background= True)

    def read_config(self):
        config = {}
        print ("READING CONFIG")
        try:
            config = json.loads(self.gm_client.submit_job("config_reader",json.dumps({"config_name":"web_config"}) ).result)
        except Exception as e:
            print("Error in read_config function", traceback.format_exc())
        self.config = {
            "mongo_security_flag" : config.get("mongo_security_flag",True),
        }

    def getCompanyData(self, req_obj):
        result = []
        company_id = req_obj["company_id"]
        collection_name = req_obj["collection_name"]
        try:
            source_collection = self.source_db[str(collection_name)]
            records = source_collection.find({"company_id": company_id})
            for record  in records:
                del record["_id"]
                result.append(record)
        except Exception as e:
            self.log_traceback(e)
        return result

    def getRDCrawledTimestamp(self, parameter_dict):
        record = {}
        try:
            records = list(self.source_db["recent_development_collection"].aggregate([
                {
                    "$match" : {
                        '$and':[
                            { 
                                "company_id":parameter_dict["company_id"]
                            },
                            # {
                            #     "company_data":{"$exists":True,"$ne":{}}
                            # },
                            # {
                            #     '$or' : [
                            #         {"company_data.intent_data.intent_data_graph":{"$exists":True,"$ne":{}}},
                            #         {"company_data.intent_data.intent_data":{"$exists":True,"$ne":[]}},
                            #         {"company_data.data":{"$exists":True,"$ne":[]}}
                            #     ]
                            # },
                        ]
                      }
                },
                { "$project": {
                    "crawled_timestamp_dict": 1, 
                    "_id":0,
                    "relevancy_checked" : 1
                    }
                }  
            ]))
            if records:
                record = records[0]
        except Exception as e:
            self.log_traceback(e)
        return record
    
    def getSSCrawledTimestamp(self, parameter_dict):
        record = {}
        try:
            records = list(self.source_db[parameter_dict["collection_name"]].aggregate([
                {
                    "$match" : {
                        '$and':[
                            { 
                                "company_id":parameter_dict["company_id"]
                            },
                            # {
                            #     "company_data":{"$exists":True,"$ne":{}}
                            # },
                            # {
                            #     '$or' : [
                            #         {"company_data.strategy":{"$exists":True,"$ne":[]}},
                            #         {"company_data.swot":{"$exists":True,"$ne":[]}},
                            #     ]
                            # },
                        ]
                      }
                },
                { "$project": {
                    "crawled_timestamp_dict": 1, 
                    "_id":0,
                    "relevancy_checked" : 1
                    }
                }  
            ]))
            if records:
                record = records[0]
        except Exception as e:
            self.log_traceback(e)
        return record

    def readRecentBlacklist(self, parameter_dict):
        source_collection = self.source_db["tata_recent_development_blacklist"]
        resp =[]
        try:
            resp = list(source_collection.aggregate(
                [
                  { "$match" : { "company_id" : parameter_dict["company_id"]}} ,
                  { "$project": { "permitted_urls": { "$setDifference": [parameter_dict["permitted_urls"],"$blacklisted_urls"] }, "_id": 0 } }
                ]
             ))
            resp = resp[0]["permitted_urls"] if resp else parameter_dict.get("permitted_urls")
        except Exception as e:
            self.log_traceback(e)
        return resp

    def interface(self,_,g_d):
        print("CALL RECEIVED...")
        try:
            instant = json.loads(g_d.data)
            response = self.operation_function_mapper[instant['operation']](instant)
        except Exception as e:
            self.log_traceback(e)
        print("DONE WITH THE JOB...")
        return json.dumps(response)


if __name__ == '__main__':
    MongoReader().gm_worker.work()
