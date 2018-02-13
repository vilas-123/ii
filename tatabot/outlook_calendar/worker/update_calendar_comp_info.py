import json
import gearman
from pymongo import MongoClient
# from bson import ObjectId
import time
class UpdateCompanyInfo():
    def __init__(self):
        print ('''Update Company Info Worker Running................
              
        ''')
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        if self.config["mongo_security_flag"]:
            self.mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_obj = MongoClient()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["outlook_company_information_worker"]), self.updateCalendarDB )
        
    def updateCalendarDB(self, gearman_job, gearman_data):
        try:
            print('''
            ''')
            json_data = json.loads(gearman_data.data)
            company_name = json_data.get("company_name","")           
            if company_name:company_name = company_name[0]
            
            update_flag = json_data.get('update_flag',False)
            search_flag = json_data.get('search_flag',False)
            if search_flag :
                company_domian = json_data.get("company_domian","")
                if company_name:
                    self.gm_client.submit_job(str(self.worker_names["search_list_provider"]), json.dumps(json_data),background=True)                
                    print("Call sent to search_list_provider worker.....................: " + company_name )
                elif company_domian:
                    result = self.mongo_obj.tata_company_data.tata_calendar_comp_info.update(
                                {"company_domian": company_domian},
                                {"$set":{"company_details": {},"crawled_timestamp": time.time(),"company_details_flag": False}}
                            )
                    if result["nModified"] > 0 :print ("Update details sucessfully for domain .....................: " + company_domian)
                    else :
                        result = self.mongo_obj.tata_company_data.tata_calendar_comp_info.insert({
                                "company_name": company_name,
                                "company_details": {},
                                "crawled_timestamp": time.time(),
                                "company_details_flag": False,
                                "city" : "",
                                "company_domian" : company_domian,
                                "company_name" : "","country" : ""})
                        print ("Inserted details for domain .....................: " + company_domian)
                else: print("Company name and domain not found to add details")
                    
                             
                        
            if update_flag :
                print ("Recived call from finalizer worker........"),
                company_details = json_data.get("company_details",{})            
                if company_details: company_details = company_details[0]
                if company_name:
                    result = self.mongo_obj.tata_company_data.tata_calendar_comp_info.update(
                                {"company_name": company_name},
                                {"$set":{"company_details": company_details,"crawled_timestamp": time.time(),"company_details_flag": True}}
                            )
                    if result["nModified"] > 0 : print("Inserted Company details to Mongo for .....................:" + company_name ),
                    else : print ("Error occured while updating details")
        except Exception as e:
            print "\n Error in main : ", traceback.format_exc()
            
        return json.dumps({})
    
if __name__ == '__main__':
    UpdateCompanyInfo().gm_worker.work()
