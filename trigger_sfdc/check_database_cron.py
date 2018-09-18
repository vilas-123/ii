import json
import requests
import time
from pymongo import MongoClient
from datetime import date, timedelta


class SFDCMongo(object):
    
    def __init__(self):
        # with open("./web/config.json") as filename :
            # self.config = json.load(filename)
        # if self.config["mongo_security_flag"] :
            # uri = "mongodb://asmi:" + urllib.quote("6@62MmkgS") + "@115.110.89.124:27003/?authSource=admin"
        uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
        self.client = MongoClient(uri)
        self.sfdc_database = self.client.tata_sfdc_data
        self.proxies = {
            "http":"",
            "https":""
            }
        self.url = "http://52.163.95.175:5656/syncDB/"
        self.headers = {
            'content-type': "application/json"
            }
        self.collections = ["SFAccounts", "SFLeads", "SFDeals"]

        
    def getQuery(self):
        start_date = date.today() - timedelta(8)
        start_date = start_date.isoformat()
        end_date = date.today() - timedelta(1)
        end_date = end_date.isoformat()
        start_date = "2018-06-29"
        # SFAccounts
        # MD : 2018-09-03T14:04:30.000+0000
        # CD : 2018-09-03T10:52:22.000+0000
        {'$or': [
            {'CreatedDate':
             {
                '$lte': '2018-09-07T23:59:59.999+0000',
                '$gt': '2018-09-03T10:52:22.000+0000'
                }
             },
            {'LastModifiedDate':
             {
                '$lte': '2018-09-07T23:59:59.999+0000',
                '$gt': '2018-09-03T14:04:30.000+0000'
                }
             }
            ]
         }
        # SFDeals
        # MD : 2018-09-03T14:04:30.000+0000
        # CD : 2018-09-03T14:03:44.000+0000
        {'$or': [
            {'CreatedDate':
             {
                '$lte': '2018-09-07T23:59:59.999+0000',
                '$gt': '2018-09-03T14:03:44.000+0000'
                }
             },
            {'LastModifiedDate':
             {
                '$lte': '2018-09-07T23:59:59.999+0000',
                '$gt': '2018-09-03T14:04:30.000+0000'
                }
             }
            ]
         }
        # SFLeads
        # MD : 2018-09-03T14:03:44.000+0000
        # CD : 2018-09-03T13:28:49.000+0000
        {'$or': [
            {'CreatedDate':
             {
                '$lte': '2018-09-07T23:59:59.999+0000',
                '$gt': '2018-09-03T13:28:49.000+0000'
                }
             },
            {'LastModifiedDate':
             {
                '$lte': '2018-09-07T23:59:59.999+0000',
                '$gt': '2018-09-03T14:03:44.000+0000'
                }
             }
            ]
         }

        
        
        
        end_date = "2018-09-09"
        query = {
            "$and":[
                {"Segment__c":{"$in":["Enterprise","Service Provider","MES","Next - Gen","GVS","Enterprise;SMB","GMS","Enterprise;Internal","Enterprise;MES","Next - Gen;MES"]}},
                {"$or":[
                    {"Total_TCV_Closed__c":{"$gt":0}},
                    {"Count_Opportunity__c":{"$gt":3}}
                    ]
                 },
                {'$or': [
                    {"CreatedDate":{"$gt": start_date + "T00:00:00.000+0000", "$lte": end_date + "T23:59:59.999+0000"}},
                    {"LastModifiedDate":{"$gt": start_date + "T00:00:00.000+0000", "$lte": end_date + "T23:59:59.999+0000"}}
                    ]
                 }
                ]
            }
        query = {'$or': [
                    {"CreatedDate":{"$gt": "2018-09-03T10:52:22.000+0000", "$lte": end_date + "T23:59:59.999+0000"}},
                    {"LastModifiedDate":{"$gt": "2018-09-03T14:04:30.000+0000", "$lte": end_date + "T23:59:59.999+0000"}}
                    ]
                 }
        return query

    def getByCollection(self,query):
        temp_data = {}
        for collection_name in self.collections:
            source_collection = self.sfdc_database[collection_name]
            temp_data[collection_name] = []
            records = source_collection.find(query)
            for record  in records:
                # print "Data retreived for! ", collection_name , "from mongo.",
                del record["_id"]
                temp_data[collection_name].append(record)
        return temp_data
    
    def saveDataOnError(self, data, index, collection):
        print "saving batch data on error"
        with open(date.today().isoformat()+ "_" + collection + "_"+ str(index) + ".json", "w") as dump:
            json.dump(data, dump)
    
    def batch(self,iterable, n=1):
        l = len(iterable)
        for ndx in range(0, l, n):
            yield iterable[ndx:min(ndx + n, l)]
    
    def callApi(self, payload, index , collection):
        flag = True
        i = 1
        while flag:
            try:
                # , proxies=self.proxies
                response = requests.request("POST", self.url, data=json.dumps(payload), headers=self.headers)
                response = response.json()
                if  response and response["statusCode"] == 200:
                    flag = False
                else:
                    print "iteration: ", i
                    i += 1
                    time.sleep(1)
            except:
                print "iteration: ", i
                i += 1
                time.sleep(1)
            if i == 3:
                self.saveDataOnError(payload, index, collection)
                flag = False
            
    def pushApi(self, data):
        call_type = "sync"
        for collection, record in data.iteritems():
            print collection, " : ", len(record) 
            if collection == "SFDeals":
                call_type = "trigger"
            index = 0
            for x in self.batch(record, 100):
                index += 100
                if x:
                    payload = {
                        "collection": collection,
                        "data":x,
                        "type" : call_type
                        }
                    self.callApi(payload, index , collection)
                time.sleep(1)
    
    def pushDeleteCall(self):
        payload = {
            "collection": self.collections,
            "data": [],
            "type" : "delete"
            }
        self.callApi(payload, index="for_db" , collection = "deleteCall")
            
    
    def main(self):
        # self.pushDeleteCall()
        query = self.getQuery()
        print query
        data = self.getByCollection(query)
        print data
        # self.pushApi(data)
        print "done"
        

if __name__ == '__main__':
    obj = SFDCMongo()
    obj.main()
    # obj.pushApi()
    
