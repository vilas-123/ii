import json
import traceback
from socketIO_client import SocketIO
from gearman import GearmanWorker, GearmanClient
from opportunity.ict_insights import generateICTinsights
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class OpportunitySender(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("opportunity_page_sender", self.opp_sender)

    def opp_sender(self, gjob, gdata):
        print "call received..!!"
        json_data = json.loads(gdata.data)
        data_to_send = {
            "opportunity_data":{},
            "sId":json_data["uId"]
            }
        try:
            sfdc_widgets = json_data["opportunity_data"].get("sfdc_widgets",{})
            data_to_send["opportunity_data"].update(sfdc_widgets)

            widget_keys = list(set(json_data["opportunity_data"].keys()) - set(["sfdc_widgets"]))
            for crawler_type in widget_keys:
                crawler_data = json_data["opportunity_data"][crawler_type]
                if crawler_type in ["recent_news","blended_intent"]:
                    data_to_send["opportunity_data"][crawler_type] = crawler_data
                elif crawler_type in ["ict_data"]:
                    lob = sfdc_widgets.get("updated_lob","")
                    insight_present,insight_future,future_dict = generateICTinsights(lob,crawler_data)
                    insights_data = {}
                    insights_data["statement_present"] = insight_present
                    insights_data["statement_predictive"] = insight_future
                    insights_data["data"] = future_dict
                    data_to_send["opportunity_data"][crawler_type] = insights_data
                    
        except Exception as e:
            print "Error in opp_sender:\n", traceback.format_exc(),e
        socketIO.emit('opportunity_page_data', data_to_send)
        print "Emitted to ui..!!", json_data["uId"]
        print "-----"*10
        return json.dumps({})


if __name__ == '__main__':
    obj = OpportunitySender()
    print "Waiting for call..!!"
    obj.gm_worker.work()
