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
            "campaign_builder": "campaign_builder_call",
            "campaign_history": "campaign_history_call",
            "campaign_analyzer": "campaign_analyzer_call"
            }

    def main(self, gjob, gdata):
        self.logger.info("Call received..!!")
        json_data = json.loads(gdata.data)
        marketing_view_data = {}
        socket_id = json_data["uId"]
        data_to_send = {
            "marketing_view_data":{},
            "sId":socket_id
            }
        print json.dumps(json_data, indent=4)
        flow_key = json_data.get("flow_key", "campaign_builder")
        email = json_data["email"]
        valid_mail_ids = [
            "sanjeev.nair2@contractor.tatacommunications.com",
            "raunaq.bathija@tatacommunications.com",
            "narendra.singh3@tatacommunications.com",
            "jimit.goradia@tatacommunications.com",
            "sharma.amit@tatacommunications.com",
            "padmanabhan.nammalwar@tatacommunications.com",
            "shernia.sawhney@tatacommunications.com",
            "amit.sinharoy@tatacommunications.com",
            "stafford.trinidade@tatacommunications.com",
            "vipin.kumar2@tatacommunications.com"
            ]
        try:
            if json_data.get("get_flow_questions", False):
                if email in valid_mail_ids:
                    marketing_view_data["flow_questions"]=[
                        {
                            "question": "Build campaign TML from scratch",
                            "flow_key": "campaign_builder"
                        },
                        {
                            "question": "Find the best TML for an upcoming marketing tactic",
                            "flow_key": "campaign_analyzer"
                        }
                    ]
                else : marketing_view_data=[]
                marketing_view_data["flow_questions"].append({
                    "question": "Enrich and analyze a list of uploaded accounts",
                    "flow_key": "account_enrichment"
                })
                
                if email in valid_mail_ids and self.campaigns_metadata.find_one({"email": email,'flow_key':'campaign_builder'}):
                    marketing_view_data["flow_questions"].append({
                    "question": "Analyze performance of past campaigns",
                    "flow_key": "campaign_history"
                    })
                    

                data_to_send["marketing_view_data"] = marketing_view_data
                socketIO.emit("campaign_flow_questions", data_to_send)
                self.logger.info("Data send to ui")
            else:
                self.gm_client.submit_job(self.flow_mapper[flow_key], json.dumps(json_data), background=True)
                self.logger.info("Gearman call to: " + self.flow_mapper[flow_key])
                
            # elif flow_key == "campaign_builder":
            #     self.gm_client.submit_job(self.flow_mapper[flow_key], json.dumps(json_data), background=True)
            #     self.logger.info("Gearman call to: " + self.flow_mapper[flow_key])
            # elif flow_key == "campaign_history":
            #     self.gm_client.submit_job(self.flow_mapper[flow_key], json.dumps(json_data), background=True)
            #     self.logger.info("Gearman call to: " + self.flow_mapper[flow_key])
            
        except Exception as e:
            self.logger.exception("Error in main: {}".format(e), exc_info=1)

        print "----"*30
        return json.dumps({})

if __name__ == '__main__':
    obj = CampaignReceiver()
    obj.logger.info("Waiting for call...")
    obj.gm_worker.work()
