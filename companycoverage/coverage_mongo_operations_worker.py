import gearman
from pymongo import MongoClient
import traceback
import json, time, re
import time

class CoverageMongoOperations():
    def __init__(self):
        print ("Coverage Mongo Operations Worker Started..............!")
        with open("./web/config.json") as filename :self.config = json.load(filename)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        if self.config["mongo_security_flag"] :
            uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
            self.client = MongoClient(uri)
        else:self.client = MongoClient()
        self.company_coverage = self.client.tata_company_data.company_coverage
        self.gm_worker.register_task("tata_coverage_mongo_operations",self.main)
        
    def main(self,gm_job, gm_data):
        
        recived_data =  json.loads(gm_data.data)       
        query = str(recived_data.get('query',''))
        company_id = str(recived_data.get('company_id',''))
        company_name = str(recived_data.get('company_name',''))
        tab = str(recived_data.get('tab',''))
        data_status = recived_data.get('data_status',False)
        channel= str(recived_data.get('channel',''))
        source_file_name = str(recived_data.get('source_file_name',''))

        if source_file_name == 'sfdc_accounts_with_open_opportunity_of_last_3_year_recent' :
            self.company_coverage = self.client['tata_company_data'][source_file_name]
            print "collection name :",source_file_name
        else : self.company_coverage = self.client.tata_company_data.company_coverage
        
        resolved_company = False
        if company_id : resolved_company = True
        document={}
        document = self.createDocument(query,channel,resolved_company,company_id,company_name,source_file_name)
        if company_id and document and resolved_company and tab: self.updateTabDetails(company_id,tab,data_status)
        
        return json.dumps('')
        
    def createDocument(self,query,channel,resolved_company,company_id,company_name,source_file_name):
        try:
            document = {}
            update_document={}
            query_in_mongo = {}
            current_time = time.time()
            # if query :
            # query_in_mongo = self.company_coverage.find_one({"query": re.compile(query, re.IGNORECASE)})                
            # document = {"query" : re.compile(query, re.IGNORECASE),'resolved_company':resolved_company,'timestamp':current_time,'channel':channel}
            document = {"query" : [query],'resolved_company':resolved_company,'timestamp':current_time,'channel':channel}
            if company_id :
                query_in_mongo = self.company_coverage.find_one({"company_id": company_id})
                document["company_id"] = company_id
                document["company_name"] = company_name
                document['tab_information'] = {'overview':{},'finance':{},'swot':{},'strategy':{},'ict':{},'people':{},'recent_devlopment':{},'geography':{},'client_relation':{},'vendor':{},'research_product':{},'research_shareholding':{},'research_finance':{},'research_expansion':{},'research_financial_analysis':{},'research_locations':{},'research_technology':{},'heatmap':{},'sharepoint':{}}                
                if source_file_name: document['source_file_name'] = source_file_name
                
            if not query_in_mongo and document :
                query_in_mongo = self.company_coverage.insert(document)
                print('Created Document','------',query,'------',company_id)
            else :
                query_source_file_name = query_in_mongo.get("source_file_name","")
                if source_file_name and (not query_source_file_name or query_source_file_name != source_file_name):
                    update_document["source_file_name"] = source_file_name
                    
                query_list = query_in_mongo.get("query",[])
                if query not in query_list:
                    query_list.append(query)
                    update_document["query"] = query_list
                    
                if update_document and company_id:
                    self.company_coverage.update({'$and':[{"company_id":company_id},{'resolved_company':True}]},{'$set':update_document})
        
        except Exception as e:
            print "ERROR in createDocument : \n", traceback.format_exc()
            # update_tab_detail_flag = False
        return query_in_mongo
            
    def updateTabDetails(self,company_id,tab,data_status):
        # import pdb;pdb.set_trace()
        try:
            update_document = { '$set': {"tab_information."+ tab : {'data_status':data_status,'timestamp':time.time()}} }
            if company_id and update_document:
                self.company_coverage.update({'$and' : [{"company_id" : company_id},{'resolved_company':True}]}, update_document)
                print('Update ','------',company_id,'------', tab,'------',data_status)
        except Exception as e:
            print "ERROR in updateTabDetails : \n", traceback.format_exc()
        return ''   
       

if __name__ == '__main__':
    obj = CoverageMongoOperations()
    obj.gm_worker.work()
