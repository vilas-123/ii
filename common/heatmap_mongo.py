from pymongo import MongoClient
import traceback
import json, time, re
import traceback
class HeatmapMongo(object):
    def __init__(self):
        with open("./web/config.json") as filename :
            self.config = json.load(filename)
        self.client = MongoClient()
        if self.config["mongo_security_flag"] :
            self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.excel_collections = self.client.tata_company_data.tata_heatmap_excel_collection
        self.sfdc_database = self.client.tata_sfdc_data
        self.projection = {"_id" : 0}       # exclude "_id" from result

    def companyExcelDataByKey(self,**kwargs):
        try:
            query = {};result= []
            if kwargs is not None:
                if kwargs.get('customer_names') : query = {"customer_names" : re.compile(kwargs.get('customer_names'), re.IGNORECASE)}
                if kwargs.get('sfdc_name') : query = {"sfdc_name" : re.compile(kwargs.get('sfdc_name'), re.IGNORECASE)}     #case-insensitive
            if query:
                cursor = self.excel_collections.find(query,self.projection)
                result = [document for document in cursor]
        except Exception as e:
            print "ERROR in Excel Mongo : \n", traceback.format_exc()
        print len(result)
        return result

    def companySfdcAccountDataByKey(self,**kwargs):
        try :
            query = {};result= []
            if kwargs is not None:
                if kwargs.get('sfdc_name') : query = {"Name" : re.compile(kwargs.get('sfdc_name'), re.IGNORECASE)}
            if query:
                cursor = self.sfdc_database.SFAccounts.find(query,self.projection)
                result = [document for document in cursor]
        except Exception as e:
            print "ERROR in SFDC Mongo : \n", traceback.format_exc()
        print len(result)
        return result

    def companySfdcDealsDataByKey(self, AccountId):
        try :
            query = {};result= []
            query = {"AccountId" : AccountId}
            if query:
                cursor = self.sfdc_database.Deals.find(query,self.projection)
                result = [document for document in cursor]
        except Exception as e:
            print "ERROR in SFDC Mongo : \n", traceback.format_exc()
        print len(result)
        return result


if __name__ == '__main__':
    #print json.dumps(HeatmapMongo().companyDataByKey(sfdc_name = 'Tata Consultancy Services'),indent = 4)
    obj = HeatmapMongo()
