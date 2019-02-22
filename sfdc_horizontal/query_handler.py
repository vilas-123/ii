import re
import json
import traceback
from nltk import ngrams
from copy import deepcopy
from pymongo import MongoClient
from unidecode import unidecode
from gearman import GearmanWorker, GearmanClient
from sfdc_horizontal.feature_extractor import FeatureExtractor
from tatabot.extractor.company_identifier import CompanyIdentifier
from tatabot.extract_person_name.get_person import PersonFinder
from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class QueryHandler(object):

    def __init__(self):
        with open("sfdc_horizontal/db/diary_structure.json") as diary_json:
            self.diary = json.load(diary_json)
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_client = GearmanClient(["localhost:4730"])
        self.mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.sfdeals_collection = self.mongo_obj["tata_sfdc_data"]["SFDeals"]
        self.get_features = FeatureExtractor()
        self.comp_identifier = CompanyIdentifier()
        self.person_identifier = PersonFinder(self.comp_identifier)
        self.gm_worker.register_task("get_horizontal_results", self.main)

    def main(self, gjob, gdata):
        print "call received"
        data_dict = json.loads(gdata.data)        
        socketIO.emit('alexa_loader', {"socket_id":data_dict['socket_id']})        
        try:
            response_dict = {
            "query": "",
            "text": "",
            "extracted_entities":{},
            "response_table": [],
            "excel_path": ""
            }
            user_query = data_dict["query"]
            response_dict["query"] = user_query
            feature_found = self.extract_names(user_query, data_dict)
            data_dict["diary"] = deepcopy(self.diary)
            data_dict["diary"]["ngrams"] = self.get_grams(user_query)
            response_dict = self.get_features.feature_executor(user_query, feature_found)
        except Exception as e:
            print "Error in feature_exctraction:\n", traceback.format_exc(), e
        print "call completed.."
        socketIO.emit('alexa_results', {"socket_id":data_dict["socket_id"],"data":json.dumps(response_dict)})
        print "-------" * 15
        return json.dumps(response_dict)

    def get_grams(self, query):
        q_grams = {}
        words_num = len(query.split())
        g_limit = words_num + 1
        q_grams = dict(map(lambda grams: (grams, map(lambda ngram: " ".join(ngram), ngrams(query.split(), grams))), range(1, g_limit, 1)))
        return q_grams

    def extract_names(self, query, data_dict):
        company_name, person_name, account_id = "", "", ""
        try:
            cleaned_query = re.sub(r'\s+',' ',re.sub('[^a-z0-9 ]',' ',query.strip().lower()))
            splitted_query = [re.escape(i.lower()) for i in query.split()]
            query_grams = self.person_identifier.get_req_grams(query)
            if query_grams:
                account_owners = self.sfdeals_collection.distinct("Account_Owner__c",{"Account_Owner__c":{"$regex":"\\b(" + "|".join(splitted_query) + ")\\b","$options":"i"}})
                opportunity_owners = self.sfdeals_collection.distinct("Opportunity_Owner_Name__c",{"Opportunity_Owner_Name__c":{"$regex":"\\b(" + "|".join(splitted_query) + ")\\b","$options":"i"}})
                all_person_names = account_owners + opportunity_owners
                all_person_names = list(set(map(lambda x: re.sub(r"^x*|\(.*?\)x*", "", unidecode(x)).strip().lower(), all_person_names)))
                if all_person_names:
                    sfdc_names = map(lambda x: {"name": x}, all_person_names)
                    person_name = self.person_identifier.matchPersonName(sfdc_names, query_grams, cleaned_query)

            found_comp_dict = {i["SFAccounts_Id"]:i["SFAccounts_Name"] for i in sum(self.comp_identifier.getCompany({"query":query}).values(),[])}
            for f_acc_id, f_comp_name in found_comp_dict.items():
                if f_comp_name.strip().lower() == person_name.strip().lower():
                    del found_comp_dict[f_acc_id]

            if found_comp_dict:
                account_id, company_name = found_comp_dict.items()[0]
            print "person_name: ", person_name
            print "company_name: ", company_name, account_id
        except Exception as e:
            print "Error in extract_names:\n", traceback.format_exc(), e
        return {"AccountId":account_id, "person_name": person_name, "company_name": company_name}

if __name__ == '__main__':
    obj = QueryHandler()
    print "Waiting for call..."
    obj.gm_worker.work()
    #qq = obj.extract_names("tell me about mark sunday from oracle corp",{})
    #print "===>", qq
