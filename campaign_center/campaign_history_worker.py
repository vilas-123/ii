import os
import json
import shutil
import traceback
from datetime import datetime
from common.logger import Logger
from socketIO_client import SocketIO
from gearman import GearmanWorker, GearmanClient
from campaign_center.campaign_builder_worker import CampaignBuilder
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class CampaignHistory():

    def __init__(self):
        self.campaign_builder_obj = CampaignBuilder()
        self.logger = Logger.init_logger(self.__class__.__name__)
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("campaign_history_call", self.main)

    def main(self, gjob, gdata):
        self.logger.info("Call received..!!")
        json_data = json.loads(gdata.data)
        print json.dumps(json_data, indent=4)
        socket_id = json_data["uId"]
        email_id = json_data.get("email")
        action = json_data.get("action","")
        marketing_view_data = {}
        if action == "export_excel":
            marketing_view_data["excel_path"] = self.download_excel(json_data)
        elif action == "delete":
            self.delete_campaign_data(json_data)
        else:
            marketing_view_data["campaign_history"] = self.get_campaign_history(email_id)

        data_to_send = {
            "marketing_view_data": marketing_view_data,
            "sId":socket_id
            }
        socketIO.emit("campaign_history_data", data_to_send)
        self.logger.info("Data send to ui")
        print "----"*30
        return json.dumps({})

    def get_campaign_history(self, email_id):
        campaign_history = []
        old_campaigns = list(self.campaign_builder_obj.campaigns_metadata.aggregate([
            {"$match":{"email": email_id,'flow_key':'campaign_builder'}},
            {"$project":{
                "_id":0,
                "accounts_count": {"$ifNull": ["$count_dist.accounts", 0]},
                "contacts_count": {"$ifNull": ["$count_dist.contacts", 0]},
                "asmi_campaign_id": "$asmi_campaign_id",
                "campaign_name":{"$ifNull":["$campaign_name","-"]},
                "tactic": {"$ifNull":["$tactic","-"]},
                "created_date": "$insert_date",
                "tracking_status":{"$switch": {
                    "branches": [
                        {"case": {"$ifNull":["$campaign_name",False]}, "then": "in progress"},
                        {"case": {"$or":[{"$eq":["$tracking",True]}, {"$eq":["$tracking",False]}]}, "then": "track"}
                        ],
                    "default": "incomplete"
                    }}
                }},
            {"$sort":{"created_date":-1}}
            ]))
        for each in old_campaigns:
            try:
                each["created_date"] = datetime.strftime(each["created_date"], "%d-%b-%Y %I:%M %p")
                campaign_history.append(each)
            except Exception as e:
                self.logger.error("Error in get_campaign_history: {0}\n{1}".format(e, each))
        return campaign_history

    def delete_campaign_data(self, json_data):
        email = json_data.get("email","")
        asmi_campaign_id = json_data.get("asmi_campaign_id","")
        identifier_dict = {"email": email,"asmi_campaign_id": asmi_campaign_id}
        try:
            self.campaign_builder_obj.campaigns_metadata.delete_one(identifier_dict)
            excel_dir_path = self.campaign_builder_obj.directory + email + "/" + asmi_campaign_id + "/"
            if os.path.exists(excel_dir_path):
                shutil.rmtree(excel_dir_path)
            self.logger.info("Deleted all campaign data of {}".format(asmi_campaign_id))
        except Exception as e:
            self.logger.error("Error in delete_campaign_data: {0}\n{1}".format(traceback.format_exc(), e))

    def download_excel(self, json_data):
        excel_path = ""
        try:
            socket_id = json_data["uId"]
            section = json_data.get("section","")
            email = json_data.get("email","")
            asmi_campaign_id = json_data.get("asmi_campaign_id","")
            key_to_save = self.campaign_builder_obj.prefix_name + "_" + socket_id + "history"
            identifier_dict = {"email": email,"asmi_campaign_id": asmi_campaign_id}
            campaign_doc = self.campaign_builder_obj.campaigns_metadata.find_one(identifier_dict)
            if campaign_doc:
                json_data["filtes"] = campaign_doc.get("selected_values",{}).get("accounts",{})
                json_data = self.campaign_builder_obj.get_stepwise_filters(json_data, section, identifier_dict)
                json_data["step"] = 3
                box_values = json_data.get("accounts_view", {})
                if section == "accounts":
                    self.campaign_builder_obj.get_accounts(json_data, box_values, key_to_save, identifier_dict)
                    json_data["export"] = True
                    resp = self.campaign_builder_obj.get_accounts(json_data, box_values, key_to_save, identifier_dict)
                    excel_path = resp.get("excel_path","")
                elif section == "contacts":
                    json_data["export"] = True
                    resp = self.campaign_builder_obj.get_contacts(json_data, box_values, key_to_save, identifier_dict)
                    excel_path = resp.get("excel_path","")
        except Exception as e:
            self.logger.error("Error in download_excel: {0}\n{1}".format(traceback.format_exc(), e))
        return excel_path


if __name__ == '__main__':
    obj = CampaignHistory()
    obj.logger.info("Waiting for call...")
    obj.gm_worker.work()
    # json_data = {
    #     "username": "sanjeev",
    #     "uId": "UIv_rxgkId-EOMStAADS",
    #     "userId": 4,
    #     "section": "contacts",
    #     "flow_key": "campaign_builder",
    #     "step": 0,
    #     "filters": {},
    #     "offset": 0,
    #     "accounts_view": [],
    #     "email": "sanjeev.nair2@contractor.tatacommunications.com"
    # }
    # obj.download_excel(json_data)
