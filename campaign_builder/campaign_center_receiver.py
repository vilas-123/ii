import json
from datetime import datetime
from pymongo import MongoClient
from common.logger import Logger
from socketIO_client import SocketIO
from gearman import GearmanWorker, GearmanClient
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class CampaignReceiver():

    def __init__(self):
        self.logger = Logger.init_logger(self.__class__.__name__)
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.sfdc_db = mongo_conn["tata_sfdc_data"]
        self.campaigns_metadata = self.sfdc_db["campaigns_metadata"]
        self.gm_worker.register_task("propensity_marketing_view", self.main)
        self.flow_mapper = {
            "campaign_builder": "campaign_builder_call"
            }

    def main(self, gjob, gdata):
        self.logger.info("Call received..!!")
        json_data = json.loads(gdata.data)
        marketing_view_data = {}
        socket_id = json_data["uId"]
        email_id = json_data.get("email")
        data_to_send = {
            "marketing_view_data":{},
            "sId":socket_id
            }
        print json.dumps(json_data, indent=4)
        flow_key = json_data.get("flow_key", "campaign_builder")
        try:
            if json_data.get("get_flow_questions", False):
                marketing_view_data["flow_questions"] = [
                    {
                        "question": "Would you like to build a Campaign?",
                        "flow_key": "campaign_builder"
                        }
                    ]
                if self.campaigns_metadata.find_one({"email": json_data["email"]}):
                    marketing_view_data["flow_questions"].append(
                        {
                            "question": "Do you want to see Campaign history?",
                            "flow_key": "campaign_history"
                        })

                data_to_send["marketing_view_data"] = marketing_view_data
                socketIO.emit("marketing_view_data", data_to_send)
                self.logger.info("Data send to ui")
            elif flow_key == "campaign_builder":
                self.gm_client.submit_job(self.flow_mapper[flow_key], json.dumps(json_data), background=True)
                self.logger.info("Gearman call to: " + self.flow_mapper[flow_key])
            elif flow_key == "campaign_history":
                campaign_history = self.get_campaign_history(email_id)
                data_to_send["marketing_view_data"] = campaign_history
                socketIO.emit("marketing_view_data", data_to_send)
                self.logger.info("Data send to ui")
        except Exception as e:
            self.logger.exception("Error in main: {}".format(e), exc_info=1)

        print "----"*30
        return json.dumps({})

    def get_campaign_history(self, email_id):
        campaign_history = list(self.campaigns_metadata.aggregate([
            {"$match":{"email": email_id}},
            {"$project":{
                "_id":0,
                "asmi_campaign_id": "$asmi_campaign_id",
                "campaign_name":{"$ifNull":["$campaign_name","-"]},
                "tactic": {"$ifNull":["$tactic","-"]},
                "created_date": "$insert_date",
                "tracking_status":{"$switch": {
                    "branches": [
                        {"case": {"$eq":["$tracking",True]}, "then": "in progress"},
                        {"case": {"$ifnull":["$tracking",False]}, "then": "incomplete"},
                        ],
                    "default": "track"
                    }}
                }}]))
        for each in campaign_history:
            each["created_date"] = datetime.strftime(each["created_date"], "%d-%b-%Y")
        from pprint import pprint
        pprint(campaign_history)
        # print json.dumps(campaign_history, indent=4)

if __name__ == '__main__':
    obj = CampaignReceiver()
    obj.logger.info("Waiting for call...")
    obj.gm_worker.work()
