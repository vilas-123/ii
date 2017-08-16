import os
import json
from pymongo import MongoClient
import traceback
import time
import datetime
import gearman

class FeedbackDashboard(object):

    def __init__(self):
        print "\n Inside FeedbackDashboard Worker....."
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        client = MongoClient()
        source_db = client[str(self.config["mongo_data_dump_db"])]
        self.gearman_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gearman_worker.register_task("feedback_dashboard", self.run)
        self.feedback_collection = source_db["feedback_collection"]

    def checkForUserId(self,data_dict, mongo_query_dict):
        try:
            result_list = []
            if "userIds" in data_dict and data_dict["userIds"]:
                mongo_query_dict["user_id"] = { "$in" : data_dict["userIds"] }
                # print json.dumps(mongo_query_dict, indent = 4)
                for record in self.feedback_collection.find(mongo_query_dict).skip(data_dict["offset"]).limit(data_dict["limit"]).sort([("number", -1)]):
                    if "_id" in record:
                        del record["_id"]
                        result_list.append(record)
                # print json.dumps(result_list, indent =4)
            else:
                # result_list = self.feedback_collection.find(mongo_query_dict).sort({"created_at" : 1}).skip(data_dict["offset"]).limit(data_dict["limit"])
                for record in self.feedback_collection.find(mongo_query_dict).skip(data_dict["offset"]).limit(data_dict["limit"]).sort([("number", -1)]):
                    if "_id" in record:
                        del record["_id"]
                        result_list.append(record)
                # print json.dumps(result_list, indent =4)
        except Exception as e:
            print "\n Error in checkForUserId : ",traceback.format_exc()
        return result_list

    def prepareMongoQuery(self, data_dict):
        try:
            result_list = []
            mongo_query_dict = {}
            if "company" in data_dict and data_dict["company"]:
                mongo_query_dict["company_name"] = {'$regex': data_dict["company"]}
            else:
                mongo_query_dict["company_name"] = {"$regex" : "."}
            if "fromDate" in data_dict and data_dict["fromDate"] and "toDate" in data_dict and data_dict["toDate"]:
                print time.mktime(datetime.datetime.strptime(data_dict["fromDate"], "%d/%m/%Y").timetuple())
                mongo_query_dict["created_at"] = {"$gte" : time.mktime(datetime.datetime.strptime(data_dict["fromDate"], "%d/%m/%Y").timetuple()), "$lte" : time.mktime(datetime.datetime.strptime(data_dict["toDate"], "%d/%m/%Y").timetuple())}
                result_list = self.checkForUserId(data_dict, mongo_query_dict)
            else:
                result_list = self.checkForUserId(data_dict, mongo_query_dict)
            # self.feedback_collection.find(mongo_query_dict)
        except Exception as e:
            print "\n Error in prepareMongoQuery : ", traceback.format_exc()
        return result_list

    def run(self, gearman_job, gearman_data):
        try:
            # a =
            result_list = []
            final_list = {}
            # a = {company:" ", userIds:[], fromDate:"", Todate:"" , socketId:"", limit:0, offset:0}
            print "\n received call inside feedback_dashboard : "
            data_dict = json.loads(gearman_data.data)
            if data_dict['socketId']:
                final_list["socketId"] = data_dict['socketId']
            print "\n received data : ", json.dumps(data_dict, indent = 4)
            # mongo_query_dict["user_id"] = data_dict["userIds"]
            result_list = self.prepareMongoQuery(data_dict)
            final_list["data"] = result_list

        except Exception as e:
            print "\n Error in FeedbackDashboard : ", traceback.format_exc()
        return json.dumps(final_list)

if __name__ == "__main__":
    obj = FeedbackDashboard()
    obj.gearman_worker.work()
