import json
import os
import time
import urllib
from datetime import date, datetime, timedelta

import requests
from pymongo import MongoClient


class SFDCMongo(object):

    def __init__(self):
        uri = "mongodb://ASMI_SFDC:" + urllib.quote("Inception") + "@34.93.118.101:27017/?authSource=users_db"
        self.client = MongoClient(uri)
        self.sfdc_database = self.client.ASMI

        local_uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
        self.local_client = MongoClient(local_uri)
        self.local_sfdc_database = self.local_client.tata_sfdc_data
        self.proxies = {
            "http":"",
            "https":""
            }
        #self.url = "http://52.163.95.175:5656/syncDB/"
        self.headers = {
            'content-type': "application/json"
            }
        self.collections = ["SFAccounts", "SFDeals", "SFLeads", "SFCampaigns"]
        #self.collections = ["SFCampaigns"]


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
            print "START FETCHING: ", collection_name
            if collection_name not in ["SFCampaigns"]:
                query = self.getQuery(collection_name)
                #print query
            else:
                query = {}
            source_collection = self.sfdc_database[collection_name]
            temp_data[collection_name] = []
            records = source_collection.find(query)
            for record  in records:
                # print "Data retreived for! ", collection_name , "from mongo.",
                del record["_id"]
                temp_data[collection_name].append(record)
            print "LENGHT: ", len(temp_data[collection_name])
            if collection_name not in ["SFCampaigns"]:
                last_record = source_collection.find({},{"LastModifiedDate": 1}).sort([('LastModifiedDate', -1)]).limit(1)
                for a in last_record :
                    del a["_id"]
                    self.saveLastModifiedDate(a, collection_name)
            print "DONE FETCHING: ", collection_name
            self.saveData(temp_data[collection_name], collection_name)
            del temp_data[collection_name]
            print "DONE WITH FILE SAVING: ", collection_name
        return temp_data


    def saveLastModifiedDate(self, last_record, collection_name):
        if not os.path.exists("trigger_sfdc/lastUpdateDates"):
            os.mkdir("trigger_sfdc/lastUpdateDates")
        with open("trigger_sfdc/lastUpdateDates/LastModifiedDate_" + collection_name + ".json", "w") as dump:
            json.dump(last_record, dump, indent = 4)

    #def syncSFCampaign(self):
    #    print ("Exporting Campaign Collection...")
    #    os.system('mongoexport --host 34.93.118.101 --port 27017 -u "ASMI_SFDC" -p "Inception" --authenticationDatabase users_db --db ASMI --collection SFCampaigns --out trigger_sfdc/newDocumentsData/SFCampaigns.json')
    #    print ("Importing Campaign Collection...")
    #    os.system('mongoimport --host 127.0.0.1 -u light_admin -p 24#XqzjqGmDgxpz_Qhh1!  --authenticationDatabase admin -c SFCampaigns -d tata_sfdc_data --upsertFields Id --file trigger_sfdc/newDocumentsData/SFCampaigns.json')
    #    print ("SFCampaign synced")

    #def syncMaroonData(self):
    #    print ("Exporting maroonScore_New Collection From Maroon DB...")
    #    if not os.path.exists("trigger_sfdc/newDocumentsData"):
    #        os.mkdir("trigger_sfdc/newDocumentsData")
    #    os.system('mongoexport --host 34.93.118.101 --port 27017 -u "ASMI_SFDC" -p "Inception" --authenticationDatabase "users_db" --db ASMI --collection predictive --out trigger_sfdc/newDocumentsData/NewDocs_maroonScore.json')
    #    if not os.path.exists("trigger_sfdc/maroonScore_backup"):
    #        os.mkdir("trigger_sfdc/maroonScore_backup")
    #    print ("Creating backup maroonScore Collection...")
    #    maroon_file_name = 'maroonScore_' + str(datetime.strftime(datetime.now(),"%d_%m_%Y"))
    #    os.system('mongoexport --host 127.0.0.1 -u light_admin -p 24#XqzjqGmDgxpz_Qhh1!  --authenticationDatabase admin --db tata_sfdc_data --collection maroonScore --out trigger_sfdc/maroonScore_backup/' + maroon_file_name  + '.json')
    #    print ("Importing maroonScore_New Collection...")
    #    os.system('mongoimport --host 127.0.0.1 -u light_admin -p 24#XqzjqGmDgxpz_Qhh1!  --authenticationDatabase admin -c maroonScore_New -d tata_sfdc_data --file trigger_sfdc/newDocumentsData/NewDocs_maroonScore.json')
    #    print ("Renaming maroonScore Collection to " + maroon_file_name)
    #    self.local_sfdc_database.get_collection("maroonScore").rename(maroon_file_name)
    #    print ("Renaming maroonScore_New Collection to maroonScore")
    #    self.local_sfdc_database.get_collection("maroonScore_New").rename("maroonScore")
    #    print ("maroonScore synced")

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
        self.getByCollection()
        #data = self.getByCollection()
        #for collection, record in data.iteritems():
        #    self.saveData(record, collection)
        #self.syncMaroonData()
        #self.syncSFCampaign()
        print ("Done ::: Check Database Cron")


if __name__ == '__main__':
    obj = SFDCMongo()
    obj.main()
    # obj.syncSFCampaign()
