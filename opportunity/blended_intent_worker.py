import re
import json
import traceback
from pymongo import MongoClient
from unidecode import unidecode
from datetime import datetime, timedelta
from gearman import GearmanClient, GearmanWorker
from tatabot.extractor.add_new_sfdc_companies import AddResolution

class IntentData(object):

    def __init__(self):
        with open("web/config.json","r") as f:
            self.config = json.load(f)
        if self.config["mongo_security_flag"]:
            mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_conn = MongoClient()
        self.resolution_obj = AddResolution()
        self.blended_intent_collection = mongo_conn["tata_sfdc_data"]["blended_intent"]
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("get_blended_intent",self.main)

    def get_blended_intent(self, company_dict):
        blended_intent = {}
        intent_categories = ["Cloud & Hosting","Security","Digital","UCC","Network","Mobility"]
        valid_headings = ["Engage","Compete","Increase Awareness","Monitor"]
        try:
            if company_dict and company_dict["stripped_url"]:
                all_dates = self.blended_intent_collection.distinct("from_date")
                # start_date = datetime.today() - timedelta(days=28)
                start_date = max(all_dates) - timedelta(days=28)
                print "Start date: ", start_date
                weekdates = map(lambda x:(x,(start_date-x).days),all_dates)
                weekdates = sorted(filter(lambda x:x[1]>=0, weekdates), key=lambda y:y[1])
                threshold_date = weekdates[0][0] if weekdates else ""
                date_range = map(lambda x:datetime.strftime(x,"%d-%m-%Y"),filter(lambda y:y >= threshold_date,all_dates))
                print "Date Range: ", date_range
                match_condition = {"Domain":company_dict["stripped_url"],"from_date":{"$gte":threshold_date}}
                matched_docs = self.get_mongo_results(match_condition)
                if not matched_docs:
                    comp_name = self.get_matched_company_name(company_dict)
                    if comp_name:
                        print "\tMatched Name: ", comp_name
                        match_condition = {"Account Name": {"$regex": r"^" + re.escape(comp_name) + r"$", "$options":"i"}, "from_date":{"$gte":threshold_date}}
                        matched_docs = self.get_mongo_results(match_condition)

                for intent_cat_info in matched_docs:
                    category_name = intent_cat_info["category_name"]
                    for topic_info in intent_cat_info["intent_data"]:
                        if topic_info["intent_list"]:
                            list_of_dates = map(lambda x:x["from_date"],topic_info["intent_list"])
                            topic_info["intent_list"].extend(self.add_missing_data(list(set(date_range)-set(list_of_dates))))
                            recent_date_info = max(map(lambda x:(x["heading"],datetime.strptime(x["from_date"],"%d-%m-%Y")), topic_info["intent_list"]),key=lambda y:y[1])
                            heading = recent_date_info[0] if recent_date_info else topic_info[0]["heading"]
                            topic_info["heading"] = heading
                            topic_info["intent_list"] = sorted(topic_info["intent_list"], key=lambda x:datetime.strptime(x["from_date"],"%d-%m-%Y"))
                            topic_info["intent_list"] = self.update_date_format(topic_info["intent_list"])
                            if category_name in intent_categories and heading in valid_headings and len(topic_info["intent_list"])>=1:
                                blended_intent.setdefault(category_name,{}).setdefault(heading,[]).append(topic_info)
                    if category_name in blended_intent:
                        for i in valid_headings:
                            if i not in blended_intent[category_name]:
                                blended_intent[category_name][i] = []
                if blended_intent:
                    for cat_name in intent_categories:
                        if cat_name not in blended_intent:
                            blended_intent[cat_name] = {}
        except Exception as e:
            print "Error in get_blended_intent:\n", traceback.format_exc(), e
        return blended_intent

    def get_mongo_results(self, match_condition):
        matched_docs = []
        try:
            matched_docs = list(self.blended_intent_collection.aggregate([
                {"$match":match_condition},
                {"$group":{
                    "_id":{"category_name":"$Intent Category","topic_name":"$Intent Topic"},
                    "intent_data":{
                        "$push":{

                            "heading":{"$ifNull":["$$ROOT.Category",""]},
                            "f_score":{"$ifNull":["$$ROOT.1st Score",0]},
                            "t_score":{"$ifNull":["$$ROOT.3rd Score",0]},
                            "from_date":{"$dateToString":{"format":"%d-%m-%Y","date":"$$ROOT.from_date"}},
                            "to_date":{"$dateToString":{"format":"%d-%m-%Y","date":"$$ROOT.to_date"}}
                            }
                        }
                    }},
                {"$project":{"category_name":"$_id.category_name","topic_name":"$_id.topic_name","intent_data":1,"_id":0}},
                {"$group":{
                    "_id":{"category_name":"$category_name"},
                    "intent_data":{
                        "$push":{
                            "intent_list":"$intent_data",
                            "topic_name":"$topic_name"
                            }}
                    }},
                {"$project":{"category_name":"$_id.category_name","intent_data":1,"_id":0}},
                ]))
        except Exception as e:
            print "Error in get_mongo_results:\n", traceback.format_exc(), e
        return matched_docs

    def get_matched_company_name(self, company_dict):
        valid_name = ""
        try:
            sfdc_name = company_dict["SFAccounts_Name"].strip().lower()
            company_name = company_dict["company_name"].strip().lower()
            stripped_name = company_dict["stripped_name"].strip().lower()
            all_account_names = self.blended_intent_collection.distinct("Account Name")
            priority_order = ["direct_match", "company_match","stripped_match","loose_match"]
            priority_dict = {
                "direct_match": [],
                "company_match": [],
                "stripped_match": [],
            }
            for account_name in all_account_names:
                if re.search(r'^' + re.escape(sfdc_name) + r'$', account_name, flags=re.I):
                    priority_dict["direct_match"].append(account_name)

                if re.search(r'^' + re.escape(company_name) + r'$', account_name, flags=re.I):
                    priority_dict["company_match"].append(account_name)

                if re.search(r'^' + re.escape(stripped_name) + r'$', account_name, flags=re.I):
                    priority_dict["stripped_match"].append(account_name)

            for match_type in priority_order:
                if priority_dict.get(match_type):
                    valid_name = priority_dict[match_type][0]
                    break

            if not valid_name:
                loose_match = filter(lambda x:re.search(re.escape(stripped_name),x, flags=re.I), all_account_names)
                if not loose_match:
                    loose_match = filter(lambda x:re.search(re.escape(company_name),x, flags=re.I), all_account_names)
                for comp in loose_match:
                    cleaned_name, _ = self.resolution_obj.process_bracket_text(unidecode(comp))
                    cleaned_name = re.sub("\'s", " ", cleaned_name).strip()
                    cleaned_name = self.resolution_obj.cleaner_obj.synonymsMatch(cleaned_name)
                    stripped_name = self.resolution_obj.cleaner_obj.synonymsMatch(cleaned_name, True)
                    if set([cleaned_name,stripped_name]).intersection([company_name, sfdc_name]):
                        valid_name = comp
                        break
        except Exception as e:
            print "Error in get_matched_company_name:\n", traceback.format_exc(), e
        return valid_name

    def update_date_format(self, data_list):
        for i in data_list:
            i["from_date"] = datetime.strftime(datetime.strptime(i["from_date"],"%d-%m-%Y"), "%d %b")
            i["to_date"] = datetime.strftime(datetime.strptime(i["to_date"],"%d-%m-%Y"), "%d %b")
        return data_list

    def add_missing_data(self, date_range):
        default_data = []
        for start_date in date_range:
            try:
                data_dict = {
                    "from_date": start_date,
                    "to_date": datetime.strftime(datetime.strptime(start_date,"%d-%m-%Y") + timedelta(days=6),"%d-%m-%Y"),
                    "heading":"Monitor",
                    "f_score": 0,
                    "t_score": 0
                }
                default_data.append(data_dict)
            except Exception as e:
                print "Error in add_missing_data:\n", traceback.format_exc(),e
        return default_data

    def main(self, gjob, gdata):
        print "Call received..!!"
        json_data = json.loads(gdata.data)
        intent_data = {}
        try:
            company_dict = json_data["company_data"][0]
            if company_dict:
                intent_data = self.get_blended_intent(company_dict)
        except Exception as e:
            print "Error in main:\n", traceback.format_exc(),e
        data_for_opportunity = {
            "timestamp": json_data["timestamp"],
            "uId":json_data['socket_id'],
            "opportunity_data":{"blended_intent":intent_data}
            }
        self.gm_client.submit_job("opportunity_page_accumulator", json.dumps(data_for_opportunity), background=True)
        print "Call to opportunity accumulator"
        print "-----"*15
        return json.dumps({})

if __name__ == '__main__':
    obj = IntentData()
    print "Waiting for call.."
    obj.gm_worker.work()
    # obj.get_blended_intent({"stripped_url":"starbucks.com"})
