import json
from common.logger import Logger
from socketIO_client import SocketIO
from gearman import GearmanWorker, GearmanClient
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class CampaignReceiver():

    def __init__(self):
        self.logger = Logger.init_logger(self.__class__.__name__)
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("propensity_marketing_view", self.main)
        self.flow_mapper = {
            "campaign_builder": "campaign_builder_call"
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
        try:
            if json_data.get("get_flow_questions", False):
                marketing_view_data["flow_questions"] = [
                    {
                        "question": "Would you like to build a Campaign?",
                        "flow_key": "campaign_builder"
                        },
                    {
                        "question": "Do you want to see Campaign history?",
                        "flow_key": "campaign_history"
                        }
                    ]
                data_to_send["marketing_view_data"] = marketing_view_data
                socketIO.emit("marketing_view_data", data_to_send)
                self.logger.info("Data send to ui")
            else:
                self.gm_client.submit_job(self.flow_mapper[flow_key], json.dumps(json_data), background=True)
                self.logger.info("Gearman call to: " + self.flow_mapper[flow_key])
        except Exception as e:
            self.logger.exception("Error in main: {}".format(e), exc_info=1)

        print "----"*30
        return json.dumps({})

    # def get_campaign_history(self)

if __name__ == '__main__':
    obj = CampaignReceiver()
    obj.logger.info("Waiting for call...")
    obj.gm_worker.work()
