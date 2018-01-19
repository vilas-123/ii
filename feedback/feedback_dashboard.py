import os
import json
import pymongo
import traceback
import time
import datetime
import gearman
import pytz

class FeedbackDashboard(object):

    def __init__(self):
        print "\n Inside FeedbackDashboard Worker....."
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        if self.config["mongo_security_flag"]:
            client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            client = pymongo.MongoClient()
        # client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        source_db = client[str(self.config["mongo_data_dump_db"])]
        self.gearman_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gearman_worker.register_task("feedback_dashboard", self.run)
        self.feedback_collection = source_db["feedback_collection"]
        self.call_functions_dict = {
                                        "by_all" : self.prepareMongoQueryForAll,
                                        "by_userid" : self.prepareMongoQueryForUser
                                    }

    def checkForUserId(self,data_dict, mongo_query_dict):
        try:
            result_list = []
            if "userIds" in data_dict and data_dict["userIds"]:
                data_dict["userIds"] = map(lambda x : int(x), data_dict["userIds"])
                mongo_query_dict["user_id"] = { "$in" : data_dict["userIds"] }
                print "data ---------- ",json.dumps(mongo_query_dict, indent = 4)
            for record in self.feedback_collection.find(mongo_query_dict).skip(data_dict["offset"]).limit(data_dict["limit"]).sort([("created_at", pymongo.DESCENDING)]):
                if "_id" in record:
                    del record["_id"]
                    result_list.append(record)
                # print json.dumps(result_list, indent =4)
        except Exception as e:
            print "\n Error in checkForUserId : ",traceback.format_exc()
        return result_list

    # handle time zone to search
    def convertToUtc(self, timezone, date, call_from):
       local = pytz.timezone (timezone)
       naive = datetime.datetime.strptime (date, "%d/%m/%Y")
       local_dt = local.localize(naive, is_dst=None)
       utc_dt = local_dt.astimezone (pytz.utc)
       if call_from == "fromDate":
           timestamp = time.mktime(utc_dt.timetuple())
       else:
           timestamp = time.mktime(utc_dt.replace(hour=23, minute=59).timetuple())
       return timestamp

    def prepareMongoQueryForAll(self, data_dict):
        try:
            result_list = []
            mongo_query_dict = {}
            if "company" in data_dict and data_dict["company"]:
                mongo_query_dict["company_name"] = {'$regex': data_dict["company"]}
            else:
                mongo_query_dict["company_name"] = {"$regex" : "."}
            if "fromDate" in data_dict and data_dict["fromDate"] and "toDate" in data_dict and data_dict["toDate"]:
                print time.mktime(datetime.datetime.strptime(data_dict["fromDate"], "%d/%m/%Y").timetuple())
                # mongo_query_dict["created_at"] = {
                #                                     "$gte" : time.mktime(datetime.datetime.strptime(data_dict["fromDate"], "%d/%m/%Y").utctimetuple()),
                #                                     "$lte" : time.mktime(datetime.datetime.strptime(data_dict["toDate"], "%d/%m/%Y").replace(hour=23, minute=59).utctimetuple())
                #                                 }
                mongo_query_dict["created_at"] = {
                                                    "$gte" : convertToUtc(data_dict['timezone'],data_dict['fromDate'], 'fromDate'),
                                                    "$lte" : convertToUtc(data_dict['timezone'],data_dict['toDate'], 'toDate'),
                                                }
                result_list = self.checkForUserId(data_dict, mongo_query_dict)
            else:
                result_list = self.checkForUserId(data_dict, mongo_query_dict)
            # self.feedback_collection.find(mongo_query_dict)
            # result_list = map(lambda x : datetime.datetime.fromtimestamp(x["created_at"]), result_list)

            # for result_dict in result_list:
                # result_dict["date"] = pytz.utc.localize(datetime.datetime.utcfromtimestamp(time.time()), is_dst=None).astimezone(pytz.timezone(data_dict["timezone"])).strftime("%d/%m/%Y")
                # result_dict["time"] = pytz.utc.localize(datetime.datetime.utcfromtimestamp(time.time()), is_dst=None).astimezone(pytz.timezone(data_dict["timezone"])).strftime("%I:%M %p")

        except Exception as e:
            print "\n Error in prepareMongoQueryForAll : ", traceback.format_exc()
        return result_list


    def prepareMongoQueryForUser(self, data_dict):
        try:
            result_dict = {"no_of_positive" : 0 , "no_of_negative" : 0, "total_no_of_feedback" : 0}
            mongo_query_dict = {}
            if "userId" in data_dict and data_dict["userId"]:
                mongo_query_dict["user_id"] = int(data_dict["userId"])
                result_dict["total_no_of_feedback"] = self.feedback_collection.find(mongo_query_dict).count()
                mongo_query_dict["sentiment"] = -1
                result_dict["no_of_negative"] = self.feedback_collection.find(mongo_query_dict).count()
                mongo_query_dict["sentiment"] = 1
                result_dict["no_of_positive"] = self.feedback_collection.find(mongo_query_dict).count()
        except Exception as e:
            print "\n Error in prepareMongoQueryForUser : ", traceback.format_exc()
        return result_dict

    def run(self, gearman_job, gearman_data):
        try:
            # a =
            result = []
            # a = {company:" ", userIds:[], fromDate:"", Todate:"" , socketId:"", limit:0, offset:0}
            data_to_send = {
                             "socketId" : "",
                             "data" : []
                             }
            print "\n received call inside feedback_dashboard : "
            data_dict = json.loads(gearman_data.data)
            print "\n received data : ", json.dumps(data_dict, indent = 4)

            if data_dict["flag"] in self.call_functions_dict:
                result = self.call_functions_dict[data_dict["flag"]](data_dict)

            data_to_send["socketId"] = data_dict["socketId"]
            data_to_send["data"] = result
            print "\n data to send : ", json.dumps(data_to_send, indent = 4)
        except Exception as e:
            print "\n Error in FeedbackDashboard : ", traceback.format_exc()
        return json.dumps(data_to_send)

if __name__ == "__main__":
    obj = FeedbackDashboard()
    obj.gearman_worker.work()
