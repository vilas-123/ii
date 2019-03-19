import json
import traceback
from socketIO_client import SocketIO
from gearman import GearmanWorker, GearmanClient
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class PropensitySender(object):

    def __init__(self):
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker.register_task("propensity_page_sender", self.main)

    def main(self, gjob, gdata):
        print "call received..!!"
        json_data = json.loads(gdata.data)
        propensity_data = {}
        data_to_send = {
            "propensity_data":{},
            "sId":json_data["uId"]
            }
        try:
            sfdc_widgets = json_data["propensity_data"].get("sfdc_widgets",{})
            receiver_data = sfdc_widgets.pop("receiver_data")
            propensity_data.update(sfdc_widgets)
            widget_keys = list(set(json_data["propensity_data"].keys()) - set(["sfdc_widgets"]))
            for crawler_type in widget_keys:
                crawler_data = json_data["propensity_data"][crawler_type]
                propensity_data[crawler_type] = crawler_data

            print "\tCall sent to get data requests"
            propensity_data = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                "operation":"getPropensityDataRequests",
                "account_id": receiver_data["account_id"],
                "email_id": receiver_data["email_id"],
                "user_type": receiver_data["user_type"],
                "data_dict": propensity_data,
                }),background=False).result)
        except Exception as e:
            print "Error in main:\n", traceback.format_exc(),e

        data_to_send["propensity_data"] = propensity_data
        socketIO.emit('propensity_page_data', data_to_send)
        print "Emitted to ui..!!", json_data["uId"]
        print "-----"*10
        return json.dumps({})

if __name__ == '__main__':
    obj = PropensitySender()
    print "Waiting for call..!!"
    obj.gm_worker.work()
