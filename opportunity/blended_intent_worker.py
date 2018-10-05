import json
import traceback
from pymongo import MongoClient
from datetime import datetime, timedelta
from gearman import GearmanClient, GearmanWorker

class IntentData(object):

    def __init__(self):
        with open("web/config.json","r") as f:
            self.config = json.load(f)
        if self.config["mongo_security_flag"]:
            mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_conn = MongoClient()
        self.blended_intent_collection = mongo_conn["tata_sfdc_data"]["blended_intent"]
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("get_blended_intent",self.main)
        self.gm_worker.register_task("intent_filter_call",self.get_filter_changes)

    def get_blended_intent(self, company_dict):
        blended_intent = {}
        valid_headings = ["Engage","Compete","Increase Awareness","Monitor"]
        partial_name_match = False
        try:
            if company_dict:
                start_date = datetime.today() - timedelta(days=56)
                weekdates = map(lambda x:(x,(start_date-x).days),self.blended_intent_collection.distinct("from_date"))
                weekdates = sorted(filter(lambda x:x[1]>=0, weekdates), key=lambda y:y[1])
                threshold_date = weekdates[0][0] if weekdates else ""
                if company_dict["stripped_url"]:
                    match_condition = {"Domain":company_dict["stripped_url"],"from_date":{"$gte":threshold_date}}
                else:
                    match_condition = {"Account Name":{"$regex":r"|".join(map(lambda x:re.escape(x), company_dict["SFAccounts_Name"].split())),"$options":"i"},"from_date":{"$gte":threshold_date}}
                    partial_name_match = True
                matched_docs = list(self.blended_intent_collection.aggregate([
                    {"$match":match_condition},
                    {"$group":{
                        "_id":"$Intent Topic",
                        "intent_list":{
                            "$push":{
                                "intent_category":{"$ifNull":["$$ROOT.Intent Category",""]},
                                "heading":{"$ifNull":["$$ROOT.Category",""]},
                                # "1st_locations":{"$ifNull":["$$ROOT.1st Locations (city,  state,  country)",""]},
                                # "3rd_locations":{"$ifNull":["$$ROOT.3rd Locations (city,  state,  country)",""]},
                                "f_score":{"$ifNull":["$$ROOT.1st Score",0]},
                                "t_score":{"$ifNull":["$$ROOT.3rd Score",0]},
                                "from_date":{"$dateToString":{"format":"%d-%m-%Y","date":"$$ROOT.from_date"}},
                                "to_date":{"$dateToString":{"format":"%d-%m-%Y","date":"$$ROOT.to_date"}}
                                }
                            }
                        }},
                    {"$project":{"topic_name":"$_id","intent_list":1,"_id":0}}
                    ]))
                # if matched_docs and partial_name_match:
                #     matched_docs = self.get_filter_docs(matched_docs)
                for topic_info in matched_docs:
                    if topic_info["intent_list"]:
                        recent_date_info = max(map(lambda x:(x["heading"],datetime.strptime(x["from_date"],"%d-%m-%Y")), topic_info["intent_list"]),key=lambda y:y[1])
                        heading = recent_date_info[0] if recent_date_info else topic_info[0]["heading"]
                        topic_info["heading"] = heading
                        if heading in valid_headings and len(topic_info["intent_list"])>1:
                            blended_intent.setdefault(heading,[]).append(topic_info)
                blended_intent = {k:sorted(v, key=lambda x:len(x["intent_list"]), reverse=True) for k,v in blended_intent.items()}
        except Exception as e:
            print "Error in get_blended_intent:\n", traceback.format_exc(), e
        return blended_intent

    def get_filter_changes(self, gjob, gdata):
        json_data = json.loads(gdata.data)
        pass

    def main(self, gjob, gdata):
        print "Call received..!!"
        json_data = json.loads(gdata.data)
        json_data["opportunity_data"] = {}
        intent_data = {"Engage":{},"Compete":{},"Increase Awareness":{},"Monitor":{}}
        try:
            company_dict = json_data["company_dict"]
            if company_dict:
                intent_data.update(self.get_blended_intent(company_dict))
        except Exception as e:
            print "Error in main:\n", traceback.format_exc(),e
        json_data["opportunity_data"]["blended_intent"] = intent_data
        self.gm_client.submit_job("opportunity_page_accumulator", json.dumps(json_data), background=True)
        print "Call to opportunity accumulator"
        print "-----"*15
        return json.dumps({})

if __name__ == '__main__':
    obj = IntentData()
    print "Waiting for call.."
    obj.gm_worker.work()
