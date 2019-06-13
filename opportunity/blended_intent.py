import re
import json
import traceback
import itertools
from pymongo import MongoClient
from unidecode import unidecode
from helper.cleaner import Cleaner
from collections import OrderedDict
from socketIO_client import SocketIO
from datetime import datetime, timedelta
from gearman import GearmanClient, GearmanWorker
from opportunity.agent3_intent import Agent3Intent
from tatabot.extractor.add_new_sfdc_companies import AddResolution
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class IntentData(object):

    def __init__(self):
        with open("web/config.json","r") as f:
            self.config = json.load(f)
        if self.config["mongo_security_flag"]:
            mongo_conn = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_conn = MongoClient()
        self.resolution_obj = AddResolution()
        self.agent3_intent_obj = Agent3Intent()
        #for getting company_stripped_name
        self.cleaner_obj = Cleaner()
        self.sfaccounts_collection = mongo_conn["tata_sfdc_data"]["SFAccounts"]
        self.blended_intent_collection = mongo_conn["tata_sfdc_data"]["blended_intent"]
        self.sfdc_db = mongo_conn["tata_sfdc_data"]
        self.tata_company_search_sfdc = mongo_conn["tata_company_data"]["tata_company_search_sfdc"]
        self.gm_client = GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("get_blended_intent",self.main)


    def get_matched_company_name(self, company_dict):
        valid_name = ""
        try:
            sfdc_name = company_dict["SFAccounts_Name"].strip().lower()
            company_name = company_dict["company_name"].strip().lower()
            stripped_name = company_dict["stripped_name"].strip().lower()
            all_account_names = self.blended_intent_collection.distinct("Account_Name")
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

    def delId(self,record,mongo_list):
        if '_id' in record:
            del record['_id']
        mongo_list.append(record)
        return mongo_list
    
    def save_icp_backend_data(self,json_data,blended_intent):
        try:
            collection_name = json_data["collection_name"]
            instant = json_data["instant"]
            instant["icp_prediction"]["blended_intent"] = blended_intent["blended_intent"]
            instant["inserted_from"] = "blended_intent"
            self.sfdc_db[collection_name].update(
                {'account_id': instant["icp_prediction"]["icp_data"]["account_id"]},
                instant,
                True
            )
        except Exception:
            print traceback.format_exc()

    def main(self, gjob, gdata):
        print "Call received..!!"
        json_data = json.loads(gdata.data)
        intent_data = {}
        sorted_dates = []
        lob_mapping_dict = {
            "Cloud & MHS": "Cloud & Hosting",
            "NWS": "Network",
            "UCC": "UCC",
            "Mobility": "Mobility",
            "Security": "Security",
            "Voice": "Media"
        }
        try:
            blended_dict = {}
            if json_data.get("icp_sender_call",False):
                company_dict = self.tata_company_search_sfdc.find_one({"SFAccounts_Id": json_data["sfdc_id"]}, {"_id":0})
                if not company_dict:
                    company_dict = {
                        "SFAccounts_Id": json_data["sfdc_id"],
                        "SFAccounts_Name": json_data["account_name"],
                        "company_name": json_data["account_name"],
                        "stripped_name": self.cleaner_obj.synonymsMatch(json_data["account_name"], True),
                        "stripped_url" : ""
                        }
                    company_dict["search_term"] = company_dict["stripped_name"]
            else:
                company_dict = json_data["company_data"][0]
            if company_dict:
                print "\tAccount ID:", company_dict["SFAccounts_Id"]
                matched_docs = []
                mongo_list = []
                account_id_c = self.sfaccounts_collection.find_one({"Id": company_dict["SFAccounts_Id"]},{"Account_ID__c":1,"_id":0})["Account_ID__c"]
                group_condition = [
                    {"$group":{
                        "_id": "$end_date",
                        "intent_data":{"$push":"$$ROOT"}
                        }},
                    {"$project":{
                        "_id":0,
                        "end_date":"$_id",
                        "intent_data":1
                        }}]
                match_cond_dict = OrderedDict({})
                # Insertion order is Important
                match_cond_dict["Account_ID__c"] = {"ID": account_id_c}
                match_cond_dict["SFAccounts_Name"] = {"Account_Name": {"$regex": r"^" + re.escape(company_dict['SFAccounts_Name']) + r"$", "$options":"i"}}
                comp_name = self.get_matched_company_name(company_dict)
                if comp_name:
                    match_cond_dict["company_name"] = {"Account_Name": {"$regex": r"^" + re.escape(comp_name) + r"$", "$options":"i"}}
                if company_dict["stripped_url"]:
                    match_cond_dict["stripped_url"] = {"Domain": {"$regex": r"^" + re.escape(company_dict["stripped_url"]) + r"$", "$options":"i"}}

                result_dict = {}
                for match_type, match_cond in match_cond_dict.items():
                    mongo_pipe = [{"$match": match_cond}] + group_condition
                    mongo_response = list(self.blended_intent_collection.aggregate(mongo_pipe))
                    for each in mongo_response:
                        result_dict.setdefault(each["end_date"],{}).setdefault(match_type,[]).extend(each["intent_data"])

                if result_dict:
                    latest_doc_date = sorted(result_dict.keys(), key=lambda x:datetime.strptime(x,"%d-%b-%Y"), reverse=True)[0]
                    print "\tMatched Date: ", latest_doc_date
                    print "\tMatching Counts: ", dict(map(lambda x:(x[0],len(x[1])),result_dict[latest_doc_date].items()))
                    for match_type in match_cond_dict.keys():
                        if result_dict[latest_doc_date].get(match_type,[]):
                            matched_docs = result_dict[latest_doc_date][match_type]
                            print "\tMatched by ==>", match_type, "==>", match_cond_dict[match_type]
                            break

                if matched_docs:
                    map(lambda d: self.delId(d,mongo_list),matched_docs)
                    sorted_dates = sorted(map(lambda x:x.split(" to ")[1], matched_docs[0]['Weekly_Status'].keys()), key=lambda x:datetime.strptime(x,"%d-%b-%Y"))
                    first_date = datetime.strftime(datetime.strptime(sorted_dates[0],"%d-%b-%Y") - timedelta(days=7),"%d-%b-%Y")
                    sorted_dates.insert(0,first_date)
                    sorted_dates = map(lambda x: datetime.strftime(datetime.strptime(x,"%d-%b-%Y"),"%d-%b-%y"), sorted_dates)
                    result = [a[0] for a in itertools.groupby(mongo_list)]
                    for d in result:
                        d = self.agent3_intent_obj.dates_to_week(d)
                        d["sorted_dates"] = sorted_dates
                        if d['Intent_Topic'].strip():
                            intent_category = d['Intent_Category'].strip() if d['Intent_Category'] else "Other"
                            blended_dict.setdefault(intent_category,{}).setdefault(d['Intent_Topic'],[]).append(d)

                if not blended_dict:
                    print "#"*10,"Getting intent data from Agent3","#"*10
                    blended_dict = self.agent3_intent_obj.add_agent3_intent(company_dict)
            if "TCS Europe" in blended_dict: del blended_dict["TCS Europe"]
        except Exception as e:
            print "Error in main:\n", traceback.format_exc(),e

        intent_data['intent_data'] = blended_dict
        updated_lob = lob_mapping_dict.get(json_data.get('redirect_page_data',{}).get('updated_lob',""),"")
        if blended_dict and updated_lob and updated_lob in blended_dict:
            intent_data["default_filter_value"] = lob_mapping_dict[json_data['redirect_page_data']['updated_lob']]

        if "icp_prediction" in json_data and json_data["icp_prediction"]:
            json_data["source_data"] = intent_data
            json_data["source_name"] = "blended_intent"
            self.gm_client.submit_job("icp_prediction_accumulator", json.dumps(json_data), background=True)
            print "Call to icp_prediction accumulator"
        
        elif json_data.get("icp_backend_job",False):
            print "ICP BACKEND CALL"
            self.save_icp_backend_data(json_data, {"blended_intent":intent_data} if intent_data else {"blended_intent":{"intent_data":{}}})

        elif json_data.get("icp_sender_call",False):
            print "Data To ICP SENDER"
            return json.dumps({"blended_intent":intent_data}) if intent_data else json.dumps({"blended_intent":{"intent_data":{}}})

        elif json_data.get("salesforce_call", False):
            data_to_send = {
                "sId":json_data["socket_id"],
                "blended_intent": intent_data
                }
            socketIO.emit('salesforce_intent_data', data_to_send)
        else:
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
