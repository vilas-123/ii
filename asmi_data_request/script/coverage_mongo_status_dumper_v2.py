import json
import time
from gearman import GearmanClient, GearmanWorker
import traceback

class CoverageMongoDumper(object):
    def __init__(self):
        print ("Excel Mongo Interface Worker Started..............!")
        self.gm_client = GearmanClient(["localhost:4730"]   )
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("tata_coverage_mongo_operations",self.main)

    def createNewDocument(self,instant):
        document = {}
        document["account_id"] = instant["sfdc_id"]
        document["company_id"] = instant["company_id"]
        document["company_name"] = instant["company_name"]
        document["user_id"] = instant["user_id"]
        document["unique_id"] = instant["coverage_unique_id"]
        document["channel"] = instant["channel"]
        tab_name = instant["tab"]
        document['tab_information'] = {
            'overview':{},
            'finance':{},
            'swot':{},
            'strategy':{},
            'ict':{},
            'people':{},
            'recent_devlopment':{},
            'geography':{},
            'vendor':{},
            'icp_fitment':{}
        }
        document["tab_information"][tab_name] = {"timestamp":instant["timestamp"],"data_status":instant["data_status"]}

        return document

    def readCoverageData(self,instant):
        response = []
        try:
            data_to_send = {
                "operation":"getAsmiCoverageData",
                "account_id": instant["sfdc_id"],
                "collection_name": "company_coverage"
                }

            response = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps(data_to_send),background = False).result)

        except Exception as e:
            print "Exception in mongo interface: ",traceback.format_exc()
        return response

    def updateCoverageData(self, instant, document ={}, response=[]):
        data_to_send = {
                        "operation":"updateAsmiCoverageData",
                        "account_id": instant["sfdc_id"],
                        "collection_name": "company_coverage",
                        "tab_name":instant["tab"],
                        "data_status" : instant["data_status"],
                        "timestamp":instant["timestamp"],
                       }
        if response:
            try:
                data_to_send["update_data"] = True
                stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_send),background = False).result)
                if stored_data:
                    print ("UPDATED TAB DATA FOR {}".format(instant["tab"]))
                else:
                    print ("FAILED TO UPDATE")
            except Exception:
                print traceback.format_exc()
        elif document:
            try:
                data_to_send["update_data"] = False
                data_to_send.update(document)
                if "tab_name" in data_to_send : del data_to_send["tab_name"]
                if "data_status" in data_to_send : del data_to_send["data_status"]
                stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_send),background = False).result)
                if stored_data:
                    print ("INSERTED NEW DOCUMENT FOR {}".format(data_to_send["account_id"]))
                else:
                    print ("FAILED TO INSERT")
            except Exception:
                print traceback.format_exc()

    def updateAsmiExcelData(self, instant):
        try:
            data_to_send = {
                "operation":"setAsmiRequestData",
                "collection_name": "asmi_user_request_collection",
                "account_id": instant["sfdc_id"],
                "user_id" : instant["user_id"],
                "unique_id": instant["coverage_unique_id"],
               }
            print json.dumps(data_to_send,indent =4)
            if instant["channel"] == "excel_interface":
                data_to_send["request_type"] = "update_account_id"
                stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_send),background = False).result)

            elif instant["channel"] == "icp_prediction":
                data_to_send["request_type"] = "update_icp_fitment"
                stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_send),background = False).result)
            # if stored_data:
            #     print ("UPDATED FOR {}".format(instant["user_id"]))
            # else:
            #     print ("FAILED TO UPDATE")
        except Exception:
            print traceback.format_exc()
    
    def updateIcpCoverageData(self,instant):
        try:
            data_to_send = {
                "operation":"setAsmiRequestData",
                "collection_name": "icp_fitment_coverage",
                "unique_id": instant["coverage_unique_id"],
                "account_id": instant["sfdc_id"],
                "account_name": instant["sfdc_name"]
            }
            data_to_send.update(instant)
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_send),background = False).result)
            if stored_data:
                print ("UPDATED FOR {}".format(instant["user_id"]))
            else:
                print ("FAILED TO UPDATE")
        except Exception:
            print traceback.format_exc()

    def main(self,gm_job, gm_data):
        try:
            instant =  json.loads(gm_data.data)
            instant["timestamp"] = str(int(time.time()*1000))
            channel = instant["channel"]
            print ("Name : ",instant["sfdc_name"])
            print ("Id : ",instant["sfdc_id"])
            response = self.readCoverageData(instant)
            if response:
                self.updateCoverageData(instant, response = response)
            else:
                document = self.createNewDocument(instant)
                self.updateCoverageData(instant, document = document)
            if channel in ["icp_prediction", "excel_interface"]:
                self.updateAsmiExcelData(instant)
        except Exception:
            print traceback.format_exc()
        print "DONE WITH THE JOB"
        return ""


if __name__ == "__main__":
    CoverageMongoDumper().gm_worker.work()
