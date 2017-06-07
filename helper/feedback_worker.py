from gearman import GearmanWorker
from pymongo import MongoClient
import json

class FeedBackCollection(object):
    
    def __init__(self):
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.client = MongoClient()
        self.source_db = self.client["tata_feedback_data"]
        self.gm_worker.register_task("push_feedback", self.run)
    
    
    # def getTabData(self, collection_name):
    #     result = {}
    #     collection_name = ""
    #     try:
    #         source_collection = self.source_db[collection_name]
    #         records = source_collection.find()
    #         for record  in records:
    #             if record[""] not in result:
    #                 name = str(record[""]).lower()
    #                 result[name] = name
    #     except:
    #         print "\t\t Exception in getTabData: ", traceback.format_exc()
    #     # print "result", result
    #     return result
    
    
    def mongoDump(self, collection_name, data):
        source_collection = self.source_db[str(collection_name)]
        try:
            # if not source_collection.find({"company_name": data["company_name"]}).count():
            source_collection.insert_one(data)
            print "data dumped :  ", data
            print "collection_name :  ", collection_name
            # else: print "Data is already avaliable for: ", collection_name
        except:
            print "\t\t Exception in storeCompanyData: ", traceback.format_exc()
    
    def mongoUpdateDump(self, data , collection_name):
        pass
    
    
    def run(self, gearman_job, gearman_data):
        collection_name_dict = {
            "tata_overview_collection" : ["company_overview"],
            "tata_finance_collection" : ["financial_overview"],
            "tata_swot_collection" : ["swot_opportunities", "swot_strengths", "swot_threats", "swot_weaknesses"],                              
            "tata_ict_collection" : ["ict"],
            "tata_people_collection" : ["key_people"],
            "tata_strategy_collection" : ["strategy_Risk_Factors", "strategy_Business", ],
            "tata_geographic_collection" : ["geographical_presence"],
            "tata_recent_development_collection" : "recent_development_2017"}
        dump_doc = { "company_name" : ""}
        collection_name = ""
        data = json.loads(gearman_data.data)
        if "data" in data:
            data = data["data"]
            # print data
            if "company_name" in data:
                dump_doc["company_name"] = data["company_name"]

            for key in data:
                for coll, names in collection_name_dict.iteritems():
                    if key in names:
                        temp = {}
                        collection_name = coll
                        # print collection_name
                        temp = data[key]
                        del temp["collection_name"]
                        dump_doc[key] = temp
                        break
            if collection_name and dump_doc["company_name"]:
                self.mongoDump(collection_name, dump_doc)
            
                    
                
            
        
        
        # format_dict = {"company_name": "",
        #                "collection_name": "tab_name",
        #                "element_map":{
        #                     "like":"0/1",
        #                     "value_bot": "",
        #                     "value_analyst" : ""
        #                 }
        # }
        # # element_map_example : total annual revenue for 2016 :=
        # format_dict = {"company_name": "oracle",
        #                # "collection_name": "tata_finance_collection",
        #                "yearly__total_revenue__2016":[{
        #                     "collection_name": "tata_finance_collection",
        #                     "like":"0",
        #                     "value_bot": "37047",
        #                     "value_analyst" : "35000",
        #                     "source_link" : ""
        #                 }]
        #                }
        # # element_map_example : recent development
        # format_dict = {"company_name": "oracle",
        #                # "collection_name": "tata_finance_collection",
        #                "2017##0":{
        #                     "collection_name": "tata_recent_development_collection",
        #                     "like":"0",
        #                     "value_bot": "In January, the company signed an agreement to acquire Apiary.  Source:[kable]",
        #                     "value_analyst" : "abc",
        #                     "source_link" : "xyz"
        #                 },
        #                "element_map":{
        #                     "like":"0/1",
        #                     "value_bot": "",
        #                     "value_analyst" : ""
        #                 },
        #                "element_map":{
        #                     "like":"0/1",
        #                     "value_bot": "",
        #                     "value_analyst" : ""
        #                 }
        # }
        # pass
        return "1"    
    
if __name__ == '__main__':
    obj = FeedBackCollection()
    obj.gm_worker.work()