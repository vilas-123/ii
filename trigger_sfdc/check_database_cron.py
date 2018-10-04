import json
import requests
import time
import os
import urllib
from pymongo import MongoClient
from datetime import date, timedelta


class SFDCMongo(object):
    
    def __init__(self):
        # with open("./web/config.json") as filename :
            # self.config = json.load(filename)
        # if self.config["mongo_security_flag"] :
        uri = "mongodb://asmi:" + urllib.quote("6@62MmkgS") + "@115.110.89.124:27003/?authSource=admin"
        # uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
        self.client = MongoClient(uri)
        self.sfdc_database = self.client.predictive
        self.proxies = {
            "http":"",
            "https":""
            }
        self.url = "http://52.163.95.175:5656/syncDB/"
        self.headers = {
            'content-type': "application/json"
            }
        self.collections = ["SFAccounts", "SFLeads", "SFDeals"]

        
    def getQuery(self, collection_name):
        query = { "LastModifiedDate":{"$gt": "2018-07-07T16:55:04.000+0000"} }
        if os.path.exists("lastUpdateDates/LastModifiedDate_" + collection_name + ".json"):
            with open("lastUpdateDates/LastModifiedDate_" + collection_name + ".json", "r") as data:
                temp = json.load(data)
            query = {"LastModifiedDate":{"$gt": temp["LastModifiedDate"]}}
        return query

    def getByCollection(self):
        temp_data = {}
        for collection_name in self.collections:
            
            query = self.getQuery(collection_name)
            
            source_collection = self.sfdc_database[collection_name]
            temp_data[collection_name] = []
            records = source_collection.find(query)
            for record  in records:
                # print "Data retreived for! ", collection_name , "from mongo.",
                del record["_id"]
                temp_data[collection_name].append(record)
            last_record = source_collection.find({},{"LastModifiedDate": 1}).sort([('LastModifiedDate', -1)]).limit(1)
            for a in last_record :
                del a["_id"]
                self.saveLastModifiedDate(a, collection_name)
        return temp_data
    
    
    def saveLastModifiedDate(self, last_record, collection_name):
        if not os.path.exists("lastUpdateDates"):
            os.mkdir("lastUpdateDates")
        with open("lastUpdateDates/LastModifiedDate_" + collection_name + ".json", "w") as dump:
            json.dump(last_record, dump, indent = 4)
        
    
    # def batch(self,iterable, n=1):
    #     l = len(iterable)
    #     for ndx in range(0, l, n):
    #         yield iterable[ndx:min(ndx + n, l)]
    
    # def callApi(self, payload, index , collection):
    #     flag = True
    #     i = 1
    #     while flag:
    #         try:
    #             # , proxies=self.proxies
    #             response = requests.request("POST", self.url, data=json.dumps(payload), headers=self.headers)
    #             response = response.json()
    #             if  response and response["statusCode"] == 200:
    #                 flag = False
    #             else:
    #                 print "iteration: ", i
    #                 i += 1
    #                 time.sleep(1)
    #         except:
    #             print "iteration: ", i
    #             i += 1
    #             time.sleep(1)
    #         if i == 3:
    #             self.saveDataOnError(payload, index, collection)
    #             flag = False
    # 
    # def saveDataOnError(self, data, index, collection):
    #     print "saving batch data on error"
    #     with open(date.today().isoformat()+ "_" + collection + "_"+ str(index) + ".json", "w") as dump:
    #         json.dump(data, dump)
    
    def saveData(self, data, collection):
        if not os.path.exists("newDocumentsData"):
            os.mkdir("newDocumentsData")
        print "saving data : ", collection
        with open("newDocumentsData/NewDocs_" + collection + ".json", "w") as dump:
            json.dump(data, dump, indent = 4)
            
    # def pushApi(self, data):
        # call_type = "sync"
        # for collection, record in data.iteritems():
            # print collection, " : ", len(record) 
            # if collection == "SFDeals":
            #     call_type = "trigger"
            # index = 0
            # for x in self.batch(record, 100):
            #     index += 100
            #     if x:
            #         payload = {
            #             "collection": collection,
            #             "data":x,
            #             "type" : call_type
            #             }
            #         self.callApi(payload, index , collection)
            #     time.sleep(1)
    
    # def pushDeleteCall(self):
    #     payload = {
    #         "collection": self.collections,
    #         "data": [],
    #         "type" : "delete"
    #         }
    #     self.callApi(payload, index="for_db" , collection = "deleteCall")
    #         
    
    def main(self):
        # self.pushDeleteCall()
        data = self.getByCollection()
        for collection, record in data.iteritems():
            self.saveData(record, collection)
        print "done"
        

if __name__ == '__main__':
    obj = SFDCMongo()
    obj.main()
    # obj.pushApi()
    
