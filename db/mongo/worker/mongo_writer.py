from pymongo import MongoClient, DESCENDING, ASCENDING
import traceback
import json
import time
from python3_gearman import GearmanClient,GearmanWorker

class MongoWriter(object):

    def __init__(self):
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.read_config()
        self.gm_worker.register_task("mongo_writer", self.interface)
        self.source_db = self.client["tata_company_data"]
        self.version_db = self.client["version_data_db"]
        self.sfdc_db = self.client["tata_sfdc_data"]
        self.name_resolve_db = self.client["name_resolution"]
        self.coverage_db = self.client["coverage_status"]
        self.crawlers_db = self.client["tata_crawlers_data"]
        self.asmi_intro_data_collection = self.client["User_db"]["asmi_intro_data"]
        self.operation_function_mapper = {
            "setRecentBlacklist":self.setRecentBlacklist,
            "storeRecentDev":self.storeRecentDev,
            "storeVersionData" : self.storeVersionData,
            "storeCrawlerDataStatus" :self.storeCrawlerDataStatus,
            "storeSSData" : self.storeSSData,
            "storeIcpData" : self.storeIcpData,
            "storeNameResolution" : self.storeNameResolution,
            "storeCompanyData":self.storeCompanyData,
            "setAnnualReport" : self.setAnnualReport,
            "specificActivities" : self.specificActivities,
            "setAsmiRequestData" : self.setAsmiRequestData,
            "updateAsmiCoverageData" : self.updateAsmiCoverageData,
            "setIcpFitmentCoverageData" : self.setIcpFitmentCoverageData,
            "ICTKableDataOperations" : self.ICTKableDataOperations,
            "ICTKableCompanyDataOps" : self.ICTKableCompanyDataOps,
            "storeAsmiIntroData" : self.storeAsmiIntroData
        }
        print ("LOADED")


    def log_traceback(self,ex,ex_traceback = None):
        alert = {
            "alert": " :: MONGO WRITER ERROR :: ",
            "recipients" : ["vishwvir@lightinfosys.com"]
        }
        if ex_traceback is None:
            ex_traceback = ex.__traceback__
        alert["alert"] = alert["alert"] + "".join(traceback.format_exception(ex.__class__, ex, ex_traceback))
        self.gm_client.submit_job("alert_about_issues", json.dumps(alert), background= True)

    def read_config(self):
        try:
            config = json.loads(self.gm_client.submit_job("config_reader",json.dumps({"config_name":"web_config"}) ).result)
            if config["mongo_security_flag"]:
                self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            else:
                self.client = MongoClient()
        except Exception as e:
            self.log_traceback(e)

    def setRecentBlacklist(self,parameter_dict):
        blacklisted_urls = list(map(lambda d: d["link"],parameter_dict.get("blacklisted_news",[])))
        source_collection = self.source_db["tata_recent_development_blacklist"]
        dump_status  = False
        try:
            source_collection.update(
                       {"company_id" : parameter_dict.get("company_id","")},
                       {"$setOnInsert":{"company_name":parameter_dict.get("company_name","")},
                        "$addToSet": { "blacklisted_urls": { "$each": blacklisted_urls },
                        "blacklisted_news" : { "$each": parameter_dict.get("blacklisted_news") } } },
                       True
                     )
            dump_status = True
        except Exception as e:
            self.log_traceback(e)
        return dump_status

    def storeCompanyData(self, resp_obj):
        company_id = resp_obj["company_id"]
        collection_name = resp_obj["collection_name"]
        source_collection = self.source_db[str(collection_name)]
        query_dict = {"source_name": resp_obj["source_name"], "company_id": resp_obj["company_id"]}
        dump_status = False
        try:
            # if not source_collection.find({"company_name": company_name}).count():
            # source_collection.insert_one(resp_obj)
            source_collection.update(query_dict, resp_obj, upsert = True)
            dump_status = True
            print(resp_obj["company_id"], ":==>> data inserted in mongo!")
            # else: print "Data is already avaliable for: ", collection_name
        except:
            print("\t\t Exception in storeCompanyData: ", traceback.format_exc())

        return dump_status

    def storeRecentDev(self, mongo_data):
        collection_name = mongo_data["collection_name"]
        source_collection = self.source_db[str(collection_name)]
        search_by = {"company_id": mongo_data["company_id"]}
        dump_status = False
        try:
            if "operation" in mongo_data:
                del mongo_data["operation"]
            if "collection_name" in mongo_data:
                del mongo_data["collection_name"]
            source_collection.update(search_by, mongo_data, upsert = True)
            dump_status = True
        except Exception as e:
            self.log_traceback(e)
        return dump_status

    def storeVersionData(self, resp_obj):
        company_id = resp_obj["company_id"]
        collection_name = resp_obj["collection_name"]
        source_collection = self.version_db[str(collection_name)]
        dump_status = False
        try:
            if "operation" in resp_obj:
                del resp_obj["operation"]
            if "collection_name" in resp_obj:
                del resp_obj["collection_name"]
            source_collection.insert_one(resp_obj)
            dump_status = True
        except Exception as e:
            self.log_traceback(e)
        return dump_status

    def storeCrawlerDataStatus(self, data):
        source_collection = self.source_db[str(data["collection_name"])]
        dump_status = False
        try:
            if "operation" in data:
                del data["operation"]
            if data["collection_name"] in ["tata_crawler_failed_status"]:
                source_collection.insert_one(data)
                print(":==>> Saved in Mongo's Blank Collection!")
                dump_status = True
            else:
                source_collection.update({"company_id" : data["company_id"], "source_name" : data["source_name"]},data,upsert = True)
                print( ":==>> Saved in Mongo!!!")
                dump_status = True
        except Exception as e:
            self.log_traceback(e)
        return dump_status

    def storeSSData(self, resp_obj):
        company_id = resp_obj["company_id"]
        collection_name = resp_obj["collection_name"]
        source_collection = self.source_db[str(collection_name)]
        dump_status = False
        try:
            if "operation" in resp_obj:
                del resp_obj["operation"]
            if "collection_name" in resp_obj:
                del resp_obj["collection_name"]
            source_collection.update({"company_id": resp_obj["company_id"]}, resp_obj, upsert = True)
            print (resp_obj["company_id"], ":==>> data inserted in mongo!")
            dump_status = True
        except Exception as e:
            self.log_traceback(e)
        return dump_status

    def storeIcpData(self, resp_obj):
        collection_name = resp_obj["collection_name"]
        dump_status = False
        try:
            if "operation" in resp_obj:del resp_obj["operation"]
            if "collection_name" in resp_obj:del resp_obj["collection_name"]
            if not isinstance(collection_name,list):
                collection_name = [collection_name]
            for each in collection_name:
                source_collection = self.sfdc_db[str(each)]
                if "sfdc_id" in resp_obj:
                    source_collection.update({"sfdc_id": resp_obj["sfdc_id"]}, resp_obj, upsert = True)
                    print (resp_obj["sfdc_id"], ":==>> data inserted in mongo!")
                elif "account_id" in resp_obj:
                    source_collection.update({"account_id": resp_obj["account_id"]}, resp_obj, upsert = True)
                    print (resp_obj["account_id"], ":==>> data inserted in mongo!")
            dump_status = True
        except Exception as e:
            self.log_traceback(e)
        return dump_status

    def storeNameResolution(self, resp_obj):
        collection_name = resp_obj["collection_name"]
        source_collection = self.name_resolve_db[str(collection_name)]
        dump_status = False
        try:
            if "operation" in resp_obj:
                del resp_obj["operation"]
            if "collection_name" in resp_obj:
                del resp_obj["collection_name"]
            # source_collection.insert(resp_obj)
            source_collection.update(
                       {
                        "SFAccounts_Id" : resp_obj["SFAccounts_Id"]
                       },
                       {
                        "$setOnInsert":{"SFAccounts_Name":resp_obj["SFAccounts_Name"]},
                        "$addToSet": { "source_name": resp_obj["source_name"] },
                        "$set": {"crawl_timestamp" : resp_obj["crawl_timestamp"]}
                       },
                       True
                     )
            print (resp_obj["SFAccounts_Id"], ":==>> data inserted in mongo!")
            dump_status = True
        except Exception as e:
            self.log_traceback(e)
        return dump_status

    def setAnnualReport(self,event_data):
        response = {}
        try:
            if event_data["task"] in ["write"]:
                self.source_db["annual_report_links"].update({"company_id": event_data["company_id"]}, event_data, upsert = True)

            elif event_data["task"] in ["delete"]:
                self.source_db["annual_report_links"].remove({"company_id": event_data["company_id"]})

            elif event_data["operation"] in ["analyst_delete"]:
                self.source_db["analyst_annual_report_source"].remove({"company_id": event_data["company_id"]})

        except Exception as e:
            self.log_traceback(e)
        return response

    def specificActivities(self,event_data):
        status = False
        try:
            collection_name =  event_data["collection_name"]
            database_name = event_data["database_name"]
            if event_data["task"] in ["delete_record"]:
                status = self.client[database_name][collection_name].remove(event_data["remove_by"])
            elif event_data["task"] in ["drop_collection"]:
                print ("collection dropped : ",collection_name)
                status = self.client[database_name][collection_name].drop()
            elif event_data["task"] in ["rename_collection"]:
                print (collection_name, " : collection name changed to : ", event_data["new_collection_name"])
                status = self.client[database_name][collection_name].rename(event_data["new_collection_name"])
        except Exception as e:
            self.log_traceback(e)
        return status

    def setAsmiRequestData(self,resp_obj):
        dump_status = False
        try:
            user_id = resp_obj["user_id"]
            unique_id = resp_obj["unique_id"]
            collection_name = resp_obj["collection_name"]
            source_collection = self.coverage_db[str(collection_name)]
            request_type = resp_obj["request_type"]
            search_by = {"user_id":user_id,"unique_id":unique_id}
            if "operation" in resp_obj : del resp_obj["operation"]
            if "collection_name" in resp_obj : del resp_obj["collection_name"]
            if "request_type" in resp_obj : del resp_obj["request_type"]
            if request_type == "save_initial_status":
                source_collection.insert(resp_obj)
                print(resp_obj["user_id"], ":==>> data inserted in mongo!")
            elif request_type == "update_data":
                source_collection.update(search_by,{
                    "$set":
                        # {"recipient_email" : resp_obj["update_data"]["recipient_email"],
                        # "ASMIAccounts" : resp_obj["update_data"]["ASMIAccounts"],
                        # "SFAccounts"   : resp_obj["update_data"]["SFAccounts"],
                        # "Non_SFAccounts":resp_obj["update_data"]["Non_SFAccounts"],
                        # "task_status" : resp_obj["update_data"]["task_status"],
                        # "sheets_in_report": resp_obj["update_data"]["sheets_in_report"]}
                        resp_obj["update_data"]
                        })
                print("DATA UPDATED FOR --->>>",json.dumps(search_by))
            elif request_type == "update_account_id":
                source_collection.update(search_by,{
                    "$addToSet": {"SFAccounts_mapped": resp_obj["account_id"]}})
                print("ACCOUNT ID INSERTED --->>>",json.dumps(search_by))
            elif request_type == "add_excel_path":
                source_collection.update(search_by,{
                      "$set":{"asmi_report_path":resp_obj["update_data"]["asmi_report_path"],
                              "task_status" : resp_obj["update_data"]["task_status"],
                              "asmi_report_name" : resp_obj["update_data"]["asmi_report_name"]
                              }})
            elif request_type == "update_job_status":
                source_collection.update(search_by,{
                      "$set":{"task_status":resp_obj["update_data"]["status"]}})
            elif request_type == "update_icp_fitment":
                source_collection.update(search_by,{
                    "$addToSet": {"ICP_Fitment_accounts": resp_obj["account_id"]}})
                print("ACCOUNT ID INSERTED IN ICP FITMENT DATA--->>>",json.dumps(search_by))
            dump_status = True
        except Exception as e:
            self.log_traceback(e)
        return dump_status

    def updateAsmiCoverageData(self,resp_obj):
        dump_status = False
        collection_name = resp_obj["collection_name"]
        account_id = resp_obj["account_id"]
        search_by = {"account_id" : account_id}
        try:
            if resp_obj["update_data"]:
                tab_name = resp_obj["tab_name"]
                self.coverage_db[str(collection_name)].update(search_by,{
                    "$set":{
                        "timestamp":resp_obj["timestamp"],
                        "tab_information."+tab_name:{"timestamp":resp_obj["timestamp"],"data_status":resp_obj["data_status"]}
                        }
                    },True)
                print("DATA UPDATED FOR --->>>",json.dumps(resp_obj["account_id"]))
            else:
                if "operation" in resp_obj : del resp_obj["operation"]
                if "collection_name" in resp_obj : del resp_obj["collection_name"]
                if "update_data" in resp_obj : del resp_obj["update_data"]
                self.coverage_db[str(collection_name)].insert(resp_obj)
                print("DATA INSERTED FOR --->>>",json.dumps(resp_obj["account_id"]))
            dump_status = True
        except Exception:
            self.log_traceback(e)
        return dump_status

    def setIcpFitmentCoverageData(self, resp_obj):
        dump_status = False
        collection_name = resp_obj["collection_name"]
        account_id = resp_obj["account_id"]
        source_collection = self.coverage_db[str(collection_name)]
        search_by = {"account_id" : account_id}
        try:
            if "operation" in resp_obj : del resp_obj["operation"]
            if "collection_name" in resp_obj : del resp_obj["collection_name"]
            source_collection.update(search_by, resp_obj, upsert = True)
            dump_status = True
        except Exception as e:
            self.log_traceback(e)
        return dump_status

    def ICTKableDataOperations(self, resp_obj):
        dump_status = False
        collection_name = resp_obj["collection_name"]
        try:
            if collection_name == "kable_ict":
                pid = resp_obj["update_data"]["pid"]
                data_to_update = resp_obj["update_data"]
                self.crawlers_db["kable_ict"].update({"pid":pid}, data_to_update, upsert=True)
                dump_status = True
                print("Data Updated in craler db - kable_ict")
            if collection_name  == "kable_ict_data":
                data_to_update = resp_obj["update_data"]
                company_id = resp_obj["update_data"]["company_id"]
                self.source_db["kable_ict_data"].update({"company_id": company_id}, data_to_update, upsert=True)
                dump_status = True
                print("Data updated in Kable ICT Data")
        except Exception as e:
            self.log_traceback(e)
        return dump_status

    def ICTKableCompanyDataOps(self, resp_obj):
        dump_status = False
        search_by = {"company_id" : resp_obj["company_id"]}
        tab_name = resp_obj["tab"]
        data_status = resp_obj["data_status"]
        data_request_id = resp_obj["data_request_id"]
        if "tab" in resp_obj:del resp_obj["tab"]
        if "operation" in resp_obj: del resp_obj["operation"]
        if "data_status" in resp_obj:del resp_obj["data_status"]
        if "data_request_id" in resp_obj : del resp_obj["data_request_id"]
        try:
            resp_obj["tab_information"][tab_name] = {"timestamp":resp_obj["timestamp"],"data_status":data_status}
            self.coverage_db["kable_company_coverage"].update(search_by,resp_obj,upsert = True)
            ######## Updating Company Id in Kable Data Request Collection ########
            if data_status:
                self.coverage_db["kable_data_request_collection"].update({"data_request_id":data_request_id},{"$addToSet":{"ICT_data_exists":resp_obj["company_id"]}})
            dump_status = True
            print("DATA UPDATED IN Kable Company Data")
        except Exception as e:
            self.log_traceback(e)
        return dump_status

    def storeAsmiIntroData(self, resp_obj):
        print("call received to store asmi intro")
        response = {}
        response['dump'] = False
        try:
            self.asmi_intro_data_collection.update({"user_id" : resp_obj.get("user_id","")}, {"$set": {"received_ans":resp_obj.get("received_ans",{})}})
            response['dump'] = True
        except Exception as e:
            self.log_traceback(e)
        return response


    def interface(self,_,g_d):
        print("CALL RECEIVED...")
        try:
            instant = json.loads(g_d.data)
            print ("OPERATION : ",instant["operation"])
            response = self.operation_function_mapper[instant['operation']](instant)
        except Exception as e:
            self.log_traceback(e)
        print("DONE WITH THE JOB...")
        return json.dumps(response)

if __name__ == '__main__':
    MongoWriter().gm_worker.work()
