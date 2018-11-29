import json
import traceback
from python3_gearman import GearmanClient, GearmanWorker

class icpReceiver():
    def __init__(self):
        self.source_names = [
            "blended_intent"]
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("icp_prediction_receiver", self.interface)
        print ("ready to receive ...")
        
    def receptionist(self,instant):
        try:
            if "req_obj_kable" in instant: del instant["req_obj_kable"]
            if "req_obj_iv" in instant: del instant["req_obj_iv"]
            if "req_obj_discover" in instant: del instant["req_obj_discover"]
            if "req_obj_agent3" in instant: del instant["req_obj_agent3"]
            instant["sources"] = self.source_names
            instant["module_name"] = "icp_prediction"
            instant["unique_id"] = str(instant["company_data"][0]["id"]) + "__" + str(instant["company_data"][0]["SFAccounts_Id"]) + "__" + str(instant["timestamp"])
            instant["company_id"] = instant["company_data"][0]["id"]
            instant["company_name"] = instant["company_data"][0]["company_name"]
            instant["sfdc_name"] = instant["company_data"][0]["SFAccounts_Name"]
            instant["sfdc_id"] = instant["company_data"][0]["SFAccounts_Id"]
            print ("Request : ", instant["company_data"][0]["SFAccounts_Name"])
        except Exception:
            print (traceback.format_exc())
            
    def confirm_crawl_status(self,instant):
        crawl = True
        try:
            diary_ = {
                "module_name" : "icp_prediction",
                "operation" : "redis_crawl_status",
                "company_id" : str(instant["company_data"][0]["id"]) + "__" + str(instant["company_data"][0]["SFAccounts_Id"]),
                "company_name" : instant["company_data"][0]["company_name"],
                "sub_write_operation" : False
            }
            crawl = json.loads(self.gm_client.submit_job('redis_handler', json.dumps(diary_),background = False).result)
        except Exception as e:
            print (traceback.format_exc())
            crawl = True
        return crawl
    
    def set_crawl_status(self,instant):
        try:
            diary_ = {
                "module_name" : "icp_prediction",
                "operation" : "redis_crawl_status",
                "company_id" : str(instant["company_data"][0]["id"]) + "__" + str(instant["company_data"][0]["SFAccounts_Id"]),
                "company_name" : instant["company_data"][0]["company_name"],
                "sub_write_operation" : True
            }
            self.gm_client.submit_job('redis_handler', json.dumps(diary_),background = True)
        except Exception as e:
            print (traceback.format_exc())
                   
            
    def mongo_interface(self,instant):
        try:
            instant["icp_prediction"] = {
                "icp_data" : {},
                "sfdeals_data" : [],
                "account_id" : ""
            }
            mongo_status = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                "operation":"getICPData",
                "sfdc_name" : instant["company_data"][0]["SFAccounts_Name"],
                "sfdc_id" : instant["company_data"][0]["SFAccounts_Id"]
                }),background = False).result)
            if mongo_status:
                instant["icp_prediction"].update(mongo_status)
        except Exception as e:
            print (traceback.format_exc())

    def crawler_interface(self,instant):
        self.gm_client.submit_job("get_blended_intent", json.dumps(instant), background= True)
        print (":::-----CALL TO CRAWLER------::::")
    
    def accumulator_interface(self,instant):
        self.gm_client.submit_job("icp_prediction_accumulator", json.dumps(instant), background= True)
        print (":::-----CALL TO ACCUMULATOR------::::")
    
    
    def interface(self, _,gd):
        print ("in interface")
        instant = json.loads(gd.data)
        self.receptionist(instant)
        self.mongo_interface(instant)
        if self.confirm_crawl_status(instant):
            self.crawler_interface(instant)
            self.set_crawl_status(instant)
        else:
            self.accumulator_interface(instant)
        print ("DONE WITH THE JOB")
        return ""

    

if __name__ == '__main__':
    icpReceiver().gm_worker.work()
