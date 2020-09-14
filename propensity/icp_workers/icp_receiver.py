import json
import traceback
import time
# from gearman import GearmanClient, GearmanWorker
from python3_gearman import GearmanClient, GearmanWorker

class icpReceiver():
    def __init__(self):
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("icp_prediction_receiver", self.interface)
        self.default_icp_data = {
            'account_id': '',
            'account_name': '',
            'account_owner_region': '',
            'account_rtm': '',
            'employees': '',
            'et500_yes_no': '',
            'global_250': '',
            'hq_country': '',
            'hq_region': '',
            'ict_spending__mn': '',
            'industry': '',
            'americas_region_presence_no_of_offices': '',
            'apac_region_presence_no_of_offices': '',
            'europe_region_presence_no_of_offices': '',
            'no_of_countries': '',
            'no_of_offices_in_australia': '',
            'no_of_offices_in_france': '',
            'no_of_offices_in_germany': '',
            'no_of_offices_in_hongkong': '',
            'no_of_offices_in_india': '',
            'no_of_offices_in_japan': '',
            'no_of_offices_in_mecaa_region': '',
            'no_of_offices_in_nordics': '',
            'no_of_offices_in_north_america': '',
            'no_of_offices_in_rest_of_apac': '',
            'no_of_offices_in_rest_of_europe': '',
            'no_of_offices_in_singapore': '',
            'no_of_offices_in_south_america': '',
            'no_of_offices_in_uk': '',
            'total_no_of_offices': '',
            'remarks': '',
            'turnover_mn': '',
            'segment': '',
            'default_structure' : True
        }
        self.sources = [
            "blended_intent",
            "finance",
            "overview",
            "vendor_data",
            "geography"
        ]
        print ("ready to receive ...")

    def receptionist(self,instant):
        try:
            if "req_obj_kable" in instant: del instant["req_obj_kable"]
            if "req_obj_iv" in instant: del instant["req_obj_iv"]
            if "req_obj_discover" in instant: del instant["req_obj_discover"]
            if "req_obj_agent3" in instant: del instant["req_obj_agent3"]
            instant["channel"] = "icp_prediction"
            instant["module_name"] = "icp_prediction"
            instant["unique_id"] = str(instant["company_data"][0]["id"]) + "__" + str(instant["company_data"][0]["SFAccounts_Id"]) + "__" + str(instant["timestamp"])
            instant["company_id"] = instant["company_data"][0]["id"]
            instant["company_name"] = instant["company_data"][0]["company_name"]
            instant["sfdc_name"] = instant["company_data"][0]["SFAccounts_Name"]
            instant["sfdc_id"] = instant["company_data"][0]["SFAccounts_Id"]
            instant["coverage_task"] = instant.get("coverage_task",False)
            instant["coverage_unique_id"] = instant.get("coverage_unique_id","")
            instant["user_id"] = instant.get("user_id",1)
            instant["email_id"] = instant.get("email_id",1)
            instant["sources"] = self.sources
            instant["inessential"] = []
            instant["timestamp"] = int(time.time()*1000)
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

    def check_crawl_timestamp(self,mongo_status):
        crawl_status = False
        try:
            crawl_timestamp = int(mongo_status["calculated_icp"]["crawl_timestamp"])
            min_timestamp = int(mongo_status["recrawl_status"]["min_timestamp"])
            recrawl_threshold = int(mongo_status["recrawl_status"]["recrawl_threshold"])
            current_time = int(time.time()*1000)
            # print ("min_timestamp >= crawl_timestamp : ",bool(min_timestamp >= crawl_timestamp))
            # print ("current_time - crawl_timestamp >= recrawl_threshold : ",bool(current_time - crawl_timestamp >= recrawl_threshold))
            if current_time - crawl_timestamp >= recrawl_threshold or min_timestamp >= crawl_timestamp:
                crawl_status = True
        except Exception:
            print (traceback.format_exc())
        return crawl_status

    def mongo_interface(self,instant):
        try:
            mongo_status = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                "operation":"getICPData",
                "sfdc_name" : instant["company_data"][0]["SFAccounts_Name"],
                "sfdc_id" : instant["company_data"][0]["SFAccounts_Id"],
                "saved_data_check" : True
                }),background = False).result)


            # if mongo_status and mongo_status["calculated_icp"] :  # For Dev Purpose
            if mongo_status and mongo_status["calculated_icp"] and not self.check_crawl_timestamp(mongo_status):
                instant["icp_prediction"] = {
                    "calculated_icp" :mongo_status["calculated_icp"]["response"],
                    "score_sheet" : mongo_status["calculated_icp"].get("score_sheet",{})
                }
                if instant.get("ui_operation",None) == "icp_product_content_ui": # TODO: confirm
                    instant["sfdc_name"]= mongo_status["calculated_icp"]["sfdc_name"]
                    instant["sfdc_id"] = mongo_status["calculated_icp"]["sfdc_id"]
                    instant["company_data"][0]["SFAccounts_Name"] = instant["sfdc_name"]
            else:
                instant["icp_prediction"] = {
                    "icp_data" : {},
                    "sfdeals_data" : [],
                    "account_id" : "",
                    "maroon_data":{},
                    "leads": []
                }
                mongo_status = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                    "operation":"getICPData",
                    "sfdc_name" : instant["company_data"][0]["SFAccounts_Name"],
                    "sfdc_id" : instant["company_data"][0]["SFAccounts_Id"]
                    }),background = False).result)
                if mongo_status:
                    instant["icp_prediction"].update(mongo_status)
                if not instant["icp_prediction"].get("icp_data"):
                    instant["icp_prediction"]["icp_data"] = dict(self.default_icp_data)
                    instant["icp_prediction"]["icp_data"]["account_id"] = instant["icp_prediction"]["account_id"]
                    instant["icp_prediction"]["icp_data"]["account_name"] = instant["company_data"][0]["SFAccounts_Name"]
        except Exception as e:
            print (traceback.format_exc())

    def crawler_interface(self,instant):
        self.gm_client.submit_job("vendor_insights", json.dumps(instant), background=True)
        self.gm_client.submit_job("get_blended_intent", json.dumps(instant), background=True)
        self.gm_client.submit_job("tata_finance", json.dumps(instant), background=True)
        self.gm_client.submit_job("tata_overview", json.dumps(instant), background=True)
        self.gm_client.submit_job("tata_geographic", json.dumps(instant), background=True)
        print (":::-----CALL TO CRAWLER------::::")

    def authority(self,instant):
        present_no_of_officess = bool(float(instant["icp_prediction"]["icp_data"]["total_no_of_offices"].replace("+","") or 0))
        present_no_of_countries = bool(float(instant["icp_prediction"]["icp_data"]["no_of_countries"].replace("+","") or 0))
        present_employees = bool(instant["icp_prediction"]["icp_data"]["employees"])
        present_hq_region = bool(instant["icp_prediction"]["icp_data"].get("hq_region"))
        present_hq_country = bool(instant["icp_prediction"]["icp_data"].get("hq_country"))
        present_industry = bool(instant["icp_prediction"]["icp_data"]["industry"])
        present_revenue = bool(instant["icp_prediction"]["icp_data"]["turnover_mn"])
        if present_no_of_countries and present_no_of_officess:
            instant["inessential"].append("geography")
        if present_revenue:
            instant["inessential"].append("finance")
        # if present_employees and present_hq_region and present_hq_country and present_industry:
        #     instant["inessential"].append("overview")
        # instant['inessential'] = ["geography","finance","overview"]   #REMOVE AFTER CHANGES
        print ("INESSENTIALS :",instant["inessential"])

    def accumulator_interface(self,instant):
        self.gm_client.submit_job("icp_prediction_accumulator", json.dumps(instant), background= True)
        print (":::-----CALL TO ACCUMULATOR------::::")

    def sender_interface(self,instant):
        self.gm_client.submit_job("icp_prediction_sender", json.dumps(instant), background= True)
        print (":::-----CALL TO SENDER------::::")


    def interface(self, _,gd):
        print ("in interface")
        instant = json.loads(gd.data)
        if instant.get("ui_operation") == "icp_product_content_ui":
            instant["coverage_task"] = False
            instant["company_data"] = [{"SFAccounts_Id":"","SFAccounts_Name":""}]
            instant["company_data"][0]["SFAccounts_Id"] = instant["account_id"]
            instant["company_data"][0]["SFAccounts_Name"] = ""
            self.mongo_interface(instant)
            self.sender_interface(instant)
        else:
            self.receptionist(instant)
            # print(json.dumps(instant,indent=4))
            self.mongo_interface(instant)
            if not instant["icp_prediction"].get("calculated_icp"):
                self.authority(instant)
                if self.confirm_crawl_status(instant):
                    self.crawler_interface(instant)
                    self.set_crawl_status(instant)
                self.accumulator_interface(instant)
            else:
                self.sender_interface(instant)
        print ("DONE WITH THE JOB")
        return ""



if __name__ == '__main__':
    icpReceiver().gm_worker.work()
