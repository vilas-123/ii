import json
import traceback
from socketIO_client import SocketIO
from common.mongo_get_store import MongoGetStore
from gearman import GearmanWorker, GearmanClient
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class OpportunitySender(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.gm_worker = GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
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
                if crawler_type in ["vendor_landscape"]:
                    for k,v in json_data["opportunity_data"][crawler_type].items():
                        data_to_send["opportunity_data"][k] = v
                else:
                    crawler_data = json_data["opportunity_data"][crawler_type]
                    data_to_send["opportunity_data"][crawler_type] = crawler_data
            self.get_analyst_recommendations(data_to_send["opportunity_data"])
        except Exception as e:
            print "Error in opp_sender:\n", traceback.format_exc(),e
        socketIO.emit('opportunity_page_data', data_to_send)
        print "Emitted to ui..!!", json_data["uId"]
        self.extract_statements(data_to_send["opportunity_data"])
        print "-----"*10
        return json.dumps({})

    def get_analyst_recommendations(self, opp_data):
        try:
            collection = self.mongo_obj.source_db["opportunity_analyst_recommendations"]
            match_condition = {"opportunity_id": opp_data["opportunity_id"]}
            widget_keys = collection.distinct("recommendations.widget_key", match_condition)
            project_query = {key:{"$filter":{'input':'$recommendations','as':'statement','cond':{'$eq':['$$statement.widget_key',key]}}} for key in widget_keys}
            project_query.update({"_id":0})
            mongo_doc = list(collection.aggregate([
                {"$match":match_condition},
                {"$project":project_query}
                ]))
            if mongo_doc:
                recommendations = mongo_doc[0]
                for widget_key, statement_list in recommendations.items():
                    opp_data.setdefault(widget_key,{}).setdefault("analyst_recommendations",[]).extend(statement_list)
        except Exception as e:
            print "Error in get_analyst_recommendations:\n", traceback.format_exc(), e

    def extract_statements(self, opp_data):
        all_statements = {}
        try:
            opportunity_id = opp_data["opportunity_id"]
            statements_mapping = {
                "contacts": ["statement"],
                "contracts_renewal": ["statement"],
                "ict_data": ["statement", "statement_predictive"],
                "relationship_analysis": {
                    "inventory_data":["statement"],
                    "similar_companies":["statement"],
                    "feasible_product_locations":["statement"],
                    "contract_expiry_data":["statement"],
                    }
                }
            for widget_name, key_data in statements_mapping.items():
                if opp_data.get(widget_name,{}):
                    if isinstance(key_data, list):
                        for key in key_data:
                            if opp_data[widget_name].get(key,""):
                                all_statements.setdefault(widget_name,[]).append({
                                    "inner_key":key,
                                    "outer_key":"",
                                    "statement":opp_data[widget_name][key]})
                    elif isinstance(key_data, dict):
                        for outer_key, key_names in key_data.items():
                            for key in key_names:
                                if opp_data[widget_name].get(outer_key,{}).get(key,""):
                                    all_statements.setdefault(widget_name,[]).append({
                                        "inner_key":key,
                                        "outer_key":outer_key,
                                        "statement":opp_data[widget_name][outer_key][key]})
            if all_statements:
                data_to_save = {
                    "opportunity_id": opportunity_id,
                    "statements": all_statements
                    }
                self.mongo_obj.save_asmi_statements(data_to_save)
        except Exception as e:
            print "Error in save_asmi_statements:\n", traceback.format_exc(), e


if __name__ == '__main__':
    obj = OpportunitySender()
    print "Waiting for call..!!"
    obj.gm_worker.work()
