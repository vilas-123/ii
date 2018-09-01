import json
import pdb
from pymongo import MongoClient
import gearman


class SyncDbCollections(object):
    
    def __init__(self):
        # with open("./web/config.json") as filename :
            # self.config = json.load(filename)
        # if self.config["mongo_security_flag"] :
            # uri = "mongodb://asmi:" + urllib.quote("6@62MmkgS") + "@115.110.89.124:27003/?authSource=admin"
        uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
        self.client = MongoClient(uri)

        self.sfdc_database = self.client.tata_sfdc_data
        self.sfdc_database_weekly = self.client.tata_sfdc_data_weekly
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_worker.register_task("syncDbCollections",self.run)
        
    def insertDocuments(self, collection, data):
        print "in insertDocuments"
        result = self.sfdc_database_weekly[collection].insert_many(data)
        print "data inserted"
    
    def deleteDB(self, collections):
        print "deleting weekly db"
        for collection in collections:
            self.sfdc_database_weekly.drop_collection(collection)
    
    def run(self, gearman_job, job):
        print "in SyncDbCollections run"
        payload =  json.loads(job.data)
        if payload["type"] == "delete":
            self.deleteDB(payload["collection"])
        else:
            self.insertDocuments(payload["collection"], payload["data"])
        print "done"
        return json.dumps({ "status" : "Sync successfully", "statusCode" : 200})
        
if __name__ == '__main__':
    SyncDbCollections().gm_worker.work()
    