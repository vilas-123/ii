import json
import requests
import time
import os
import urllib
from pymongo import MongoClient
from datetime import date, timedelta


class SFDCMongo(object):

    def __init__(self):
        uri = "mongodb://ASMI:" + urllib.quote("KL5z2VnnfU") + "@35.226.202.12:27003/?authSource=admin"
        self.client = MongoClient(uri)
        self.sfdc_database = self.client.ASMI
        self.proxies = {
            "http":"",
            "https":""
            }
        #self.url = "http://52.163.95.175:5656/syncDB/"
        self.headers = {
            'content-type': "application/json"
            }
        self.collections = ["SFAccounts", "SFDeals", "SFLeads"]


    def getQuery(self, collection_name):
        query = { "LastModifiedDate":{"$gt": "2018-07-07T16:55:04.000+0000"} }
        if os.path.exists("trigger_sfdc/lastUpdateDates/LastModifiedDate_" + collection_name + ".json"):
            with open("trigger_sfdc/lastUpdateDates/LastModifiedDate_" + collection_name + ".json", "r") as data:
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
        if not os.path.exists("trigger_sfdc/lastUpdateDates"):
            os.mkdir("trigger_sfdc/lastUpdateDates")
        with open("trigger_sfdc/lastUpdateDates/LastModifiedDate_" + collection_name + ".json", "w") as dump:
            json.dump(last_record, dump, indent = 4)

    def syncSFCampaign(self):
        print ("Exporting Campaign Collection...")
        os.system('mongoexport --host 35.226.202.12 --port 27003 -u "ASMI" -p "KL5z2VnnfU" --authenticationDatabase "admin" --db ASMI --collection SFCampaigns --out trigger_sfdc/newDocumentsData/SFCampaigns.json')
        print ("Importing Campaign Collection...")
        os.system('mongoimport --host 127.0.0.1 -u light_admin -p 24#XqzjqGmDgxpz_Qhh1!  --authenticationDatabase admin -c SFCampaigns -d tata_sfdc_data --mode upsert --file trigger_sfdc/newDocumentsData/SFCampaigns.json')
        print ("SFCampaign synced")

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
        if not os.path.exists("trigger_sfdc/newDocumentsData"):
            os.mkdir("trigger_sfdc/newDocumentsData")
        print "saving data : ", collection
        with open("trigger_sfdc/newDocumentsData/NewDocs_" + collection + ".json", "w") as dump:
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
        self.syncSFCampaign()
        print "done"


if __name__ == '__main__':
    obj = SFDCMongo()
    obj.main()
    # obj.syncSFCampaign()
