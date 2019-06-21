import re
import json
import time
from gearman import GearmanClient, GearmanWorker
import traceback
from pymongo import MongoClient

class CoverageMongoOperations():
    def __init__(self):
        print ("Coverage Mongo Operations Worker Started..............!")
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
        self.client = MongoClient(uri)
        self.gm_worker.register_task("tata_coverage_mongo_operations",self.main)
    
    def main(self,gm_job, gm_data):
        try:
            print "=========================================="
            recived_data =  json.loads(gm_data.data)       
            query = str(recived_data.get('query',''))
            company_id = str(recived_data.get('company_id',''))
            company_name = str(recived_data.get('company_name',''))
            tab = str(recived_data.get('tab',''))
            data_status = recived_data.get('data_status',False)
            channel= str(recived_data.get('channel',''))
            source_file_name = str(recived_data.get('source_file_name',''))
            if tab in ["heatmap"]:
                print json.dumps({
                    "company_id" : company_id,
                    "company_name" : company_name,
                    "tab" : tab,
                    "source_file_name" : source_file_name,
                    "data_status" : data_status
                },indent =4)
            else:
                print "TAB : ",tab,"------COMPANY_NAME-----",company_name,"--query---",query
            if source_file_name:
                company_coverage = self.client['coverage_status'][source_file_name]
                print "collection name :",source_file_name
            else : company_coverage = self.client.coverage_status.company_coverage
            resolved_company = False
            query_in_mongo = {}
            current_time = time.time()
            document = {
                    "query" : [],
                    'resolved_company':resolved_company,
                    'timestamp':current_time,
                    'channel':channel
            }
            if query:
                document["query"] = [query]
            #else:
            #    import pdb; pdb.set_trace()
            if company_id :
                resolved_company = True
                document['resolved_company'] = resolved_company
                
                document["company_id"] = company_id
                document["company_name"] = company_name
                document['tab_information'] = {
                    'overview':{},
                    'finance':{},
                    'swot':{},
                    'strategy':{},
                    'ict':{},
                    'people':{},
                    'recent_devlopment':{},
                    'geography':{},
                    'client_relation':{},
                    'vendor':{},
                    'research_product':{},
                    'research_shareholding':{},
                    'research_finance':{},
                    'research_expansion':{},
                    'research_financial_analysis':{},
                    'research_locations':{},
                    'research_technology':{},
                    'heatmap':{},
                    'sharepoint':{}
                }                
            document['source_file_name'] = source_file_name
            try:
                if company_id :
                    query_in_mongo = company_coverage.find_one({
                        "company_id": company_id
                    })
                if query_in_mongo:
                    print "FOUND RECORDS IN MONGO"
                    document['tab_information'].update(query_in_mongo.get("tab_information",{}))
                    query_list = query_in_mongo.get("query",[])
                    if query and query not in query_list:
                        query_list.append(query)
                    document["query"] = query_list
            except Exception as e:
                print "ERROR in createDocument : \n", traceback.format_exc()
            
            if company_id:
                document["tab_information"][tab] = {'data_status':data_status,'timestamp':time.time()}
                not_received = filter(lambda k: not document["tab_information"][k],document["tab_information"])
                if not_received:
                    print "LEFT :",json.dumps(not_received)
                else: print "ALL RECEIVED"
                company_coverage.update({"company_id" : company_id}, document, upsert = True)
                print "SAVED IN MONGO"
            elif recived_data.get("operation","") in ["just_sfdc_mapping","propensity_page"]:
                company_coverage.insert({
                    "query" : query,
                    "sfdc_accounts" : recived_data["companies_list"],
                    "sfdc_accounts_count" : len(recived_data["companies_list"]),
                    'timestamp':current_time,
                    "operation" : recived_data["operation"]
                })
                print "WORKER CALL****************************************************"
            else: 
                company_coverage.insert(document)
                print "BLANK****************************************************************"
            print "-------------------------------------------------------------------------"
        except Exception:
            print traceback.format_exc()
        print "DONE WITH THE JOB"
        return ""
if __name__ == '__main__':
    obj = CoverageMongoOperations()
    obj.gm_worker.work()
