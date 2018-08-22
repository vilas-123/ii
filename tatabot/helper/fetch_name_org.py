from gearman import GearmanClient
from nltk.stem import PorterStemmer
from tatabot.extract_person_name.person_name_classifier_query import ClassifierQueryPerson
import itertools
from nltk import pos_tag, word_tokenize
from copy import deepcopy
import traceback
import re
#testing
from tatabot.extractor.company_identifier import CompanyIdentifier
# sentence = "Exl Pvt Ltd this Year Analysis"

class Organisation(object):
    def __init__(self, comp_identifier):
        self.stm = PorterStemmer()
        self.debug = 1
        # self.prsn_org_regex_obj = CompanyExtractor()
        self.comp_identifier = comp_identifier
        self.person_class_obj = ClassifierQueryPerson(comp_identifier)
        # with open("extract_company_name/blacklist_file.json") as blacklistedfile:
        #     self.black_list = json.load(blacklistedfile)
        self.exclude_words = [ "key peoples","key people", "key executives", "reports", "analysis", "financial","information", "results", "strategy", "year", "data", "analytic", "analyse", "details", "ict", "spendings", "merger","acquisition", "expenditure", "expense", "budget", "income", "revenue", "profit", "swot", "strength", "weakness", "opportunity", "threat", "risk", "overview", "headquarter"]

    def findOrgPrsn(self, query, redis_data):
        print "\n","*-"*15, "\n", query, "\n", "*-"*15

        # exclude_phrases = [singularize(i) for i in self.exclude_words]
        # singularize_query = " ".join([singularize(i) for i in query.split()])
        # query = re.sub(r'\b('+'|'.join(exclude_phrases)+')\b',' ', singularize_query)
        # #patch.. need to remove this
        # query = re.sub(r'\b('+'|'.join(self.exclude_words)+')\b',' ', query)
        # query = re.sub(r'\s+', ' ', query)
        #
        # print "!!==!!==>",query
        intermediate_org, intermediate_person = [],[]
        found_org_dict = self.comp_identifier.getCompany(query, "SFB")

        if found_org_dict:
            intermediate_org.extend(list(itertools.chain.from_iterable(found_org_dict.values())))

        if not intermediate_person:
            redis_data["current_comp_found"] = intermediate_org
            intermediate_person = self.person_class_obj.run(query, redis_data)

        final_person, final_org = self.returnValidator(intermediate_person, found_org_dict,query)
        print "final_person ------>", final_person
        print "final_org-------------->", final_org

        ############# TESTING ###############
        # companylist = list(itertools.chain.from_iterable(final_org.values()))
        # json_data = {'customer_info':"", 'query': query, 'user': 'customer', "qid":1, 'timestamp':time.time(), "uId": "QWERTYASDFGH", "channel": "SFB", "sessionId": "QWERTYASDFGH","remote_ip":"QWERTYUIOIP" ,"user_id":"4"}
        # data_for_processor = {
        #     "redis_data":redis_data,
        #     "user_query": query,
        #     "query_id": json_data["qid"],
        #     "user_id": json_data["user_id"],
        #     "response": {},
        #     "company_name": "TESTING_COMPANY",
        #     "current_person_name": "TESTING_PERSON",
        #     "comp_search_flag": True
        # }
        # # import pdb; pdb.set_trace()
        # new_json_data = deepcopy(json_data)
        # previous_company_name = ""
        # previous_company_dict = {}
        # redis_data["resolved_company_names"] = companylist
        # new_json_data["query"] = data_for_processor["user_query"]
        # new_json_data["company_name"] = companylist
        # data_for_processor["redis_data"] = redis_data
        # data_for_processor["previous_company_name"] = previous_company_name
        # data_for_processor["previous_company_dict"] = previous_company_dict
        # new_json_data["processor_data"] = data_for_processor
        # self.gm_client = GearmanClient(["localhost:4730"])
        # company_results = self.gm_client.submit_job("tata_chat_worker", json.dumps(new_json_data), background= True)
        # print "Calling platform worker...", companylist
        # print "-------"*25
        return final_person, final_org

    def returnValidator(self,name_list,org_mapping,query):
        comp_remove_list = []
        name_found = "".join(name_list)
        matched_from_mapping = False
        company_name = list(itertools.chain.from_iterable(org_mapping.values()))
        initial_company_names = deepcopy(company_name)
        company_mapped = org_mapping.keys()
        if name_found and company_name:
            comp_remove_list, name_found = self.getCompNameToRemove(query, name_found, company_name)
        if name_found and not comp_remove_list and company_mapped:
            comp_remove_list, name_found = self.getCompNameToRemove(query, name_found, company_mapped)
            matched_from_mapping = True
        # elif company_name:
            # company_name = [val for val in company_name if not self.nameValidator(query, company_name[0])]
        elif name_found and self.nameValidator(query, name_found):
            name_found = ""
        company_name = filter(lambda x: x not in comp_remove_list, company_name)
        if company_name and company_mapped and matched_from_mapping:
            company_name = filter(lambda x: x not in comp_remove_list, company_mapped)
            # if company_name:
            #     company_name = [org_mapping[company_name[0]]]

        if company_name and name_found:
            company_name, name_found = self.check_name_conflicts(query, company_name, name_found)

        if not company_name: company_name = []
        if not name_found: name_list = []
        removed_comp_names = list(set(initial_company_names) - set(company_name))
        for focus_word, companies in org_mapping.items():
            common_comp = list(set(removed_comp_names).intersection(set(companies)))
            if common_comp:
                del org_mapping[focus_word]
        return name_list, org_mapping

    def check_name_conflicts(self, query, company_name_list, name_found):
        try:
            name_found = name_found.strip().lower()
            for index, company in enumerate(company_name_list):
                company = company.strip().lower()
                c_indexes = self.substring_index_range(query,company)
                n_indexes = self.substring_index_range(query,name_found)
                if set(name_found.split()).intersection(company.split()) and company != name_found:
                    if len(name_found) > len(company) and re.search(r'\b' + company + r'\b',name_found,flags=re.I) and set(c_indexes) < set(n_indexes):
                        company_name_list.pop(index)
                    if len(name_found) < len(company) and re.search(r'\b' + name_found + r'\b',company,flags=re.I) and set(n_indexes) < set(c_indexes):
                        name_found = ""
        except Exception as e:
            print "Error in check_name_conflicts:\n", traceback.format_exc(), e
        return company_name_list, name_found

    def substring_index_range(self,string, substring):
        indexes = []
        for i in re.finditer(re.escape(substring), string, flags=re.I):
            indexes.extend(range(i.start(), i.end()))
        return indexes

    def getCompNameToRemove(self, query, name_found, company_name):
        query = query.strip().lower()
        temp_remove_list = []
        if len(company_name) > 1:
            for val in company_name:
                if val in name_found or (val not in name_found and self.nameValidator(query, val)):
                    temp_remove_list.append(val)
        else:
            if company_name[0] in name_found and query.split().count(company_name[0]) > 1:
                pass
            elif company_name[0] in name_found and len(name_found.split()) == 1:
                name_found = ""
                if self.nameValidator(query, company_name[0]):
                    company_name = []
            elif company_name[0] not in name_found and len(name_found.split()) == 1:
                if self.nameValidator(query, company_name[0]):
                    company_name = []
                if self.nameValidator(query, name_found):
                    name_found = ""
            elif company_name[0] in name_found and query.split().count(company_name[0]) == 1:
                temp_remove_list.append(company_name[0])
            elif company_name and name_found and company_name[0] == name_found:
                temp_remove_list.append(company_name[0])
        return temp_remove_list, name_found

    def nameValidator(self, query, to_check_name):
        return_flag = False
        tagged_list = pos_tag(word_tokenize(query))
        words = [each[0] for each in tagged_list]
        if to_check_name:
            check_name = to_check_name.strip().split()[0]
            if check_name in words and to_check_name.strip() in query and len(query.split())>1:
                i = words.index(check_name)
                if i != 0:
                    for val in tagged_list[i-1::-1]:
                        if val[1] in [ "NN", "NNS", "NNP", "JJ"]:
                            return_flag = True
                            break
                        else:
                            break
                # for val in tagged_list[i+1:]:
                #     if val[1] in [ "NN", "NNS", "NNP" , "JJ"]:
                #         right_temp_list.append(val[0])
                #     else:
                #         break
        return return_flag

if __name__ == '__main__':
    obj = Organisation(CompanyIdentifier())
    # sentences = [
    #                 "want to know education details of mark zuckerberg from facebook",
    #                 "give me details of previous experience of mark zuckerberg from facebook",
    #                 "will you please give me info about mark zuckerberg of facebook",
    #                 "i want to know details of mark zuckerberg from facebook.",
    #                 "can you give me details about mark zuckerberg of facebook",
    #                 "who is mark zuckerberg from oracle",
    #                 "give me information of mark sunday of oracle",
    #                 "tell me info of mark sunday from oracle",
    #                 "show me detailed information of mark zuckerberg from oracle inc",
    #                 "tell me about mark zuckerberg from oracle inc",
    #                 "show me profile of mark sunday of oracle",
    #                 "what do you know about tata aig plans in 2017",
    #                 "i want to know about tata exlsi",
    #                 "Give me info about Sheryl Sandberg and Mark Zuckerberg of facebook?",
    #                 "give me description of microsoft corporation",
    #                 "what are the inmarsat india strategies this year",
    #                 "analysis report of inmarsat india",
    #                 "show the exl light systems results",
    #                 "Give me details of exl light systems",
    #                 "analysis of tata chemicals",
    #                 "Give me details of Mircosoft light systems",
    #                 "Give me detailed information for Mircosoft light systems",
    #                 "Show me detailed information for Oracle systems",
    #                 "Can you show me information for Oracle systems",
    #                 "show microsoft private ltd analysis report",
    #                 "Give me details of exl light systems",
    #                 "show the exl light systems results",
    #                 "Give me details of Mircosoft",
    #                 "Give me detailed information for Mircosoft",
    #                 "Show me detailed information for Oracle",
    #                 "Can you show me information for Oracle",
    #                 "show microsoft analysis report",
    #                 "microsoft analysis report",
    #                 "give the microsoft analysis report for this year",
    #                 "i want to see results for microsoft",
    #                 "results for microsoft",
    #                 "swot analysis for micosoft",
    #                 "swot analysis of microsoft",
    #                 "do you have information of genpact global",
    #                 "do you have information on strategies of genpact global"]
    # try:
    #     for sent in sentences[::-1]:
    # while True:
    #     obj.findOrgPrsn(raw_input("Query: "),{})
    # from nltk.stem import WordNetLemmatizer
    # obj.lemmatizer = WordNetLemmatizer()
    # with open("tatabot/helper/pre_classifier_keys.json", "r") as fr1:
    #     obj.pre_classifier_keys = json.load(fr1)
    # with open("tatabot/helper/syn2.json", "r") as fr2:
    #     obj.designation_keys = json.load(fr2)

    # with open("Accenture/query_list_with_company.json") as fr:
    #     query_dict = json.load(fr)
    # with open("Accenture/queries_31Oct.json") as fr1:
    #     query_dict_31Oct = json.load(fr1)
    # query_dict.update(query_dict_31Oct)
    # with open("Accenture/combined_queries.json") as fr1:
    #     query_dict = json.load(fr1)
    # counter = 0
    # obj.mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
    # obj.mongo_db = obj.mongo_client["tata_company_data"]
    # obj.testing_collection = obj.mongo_db["new_algo_in_flow_January_NEW_DB_2"]
    # try:
    #     # while True:
    #     #     query = raw_input("Query: ")
    #     for query in query_dict.keys():
    #         counter += 1
    #         print counter
    #         # import pdb;pdb.set_trace()
    #         cursor = obj.testing_collection.find({"query":query})
    #         if not cursor.count():
    #         # if 1:
    #             redis_data = {}
    #             redis_data["classifier_label"] = ""
    #             user_query = re.sub('@sharepoint','',query, flags=re.IGNORECASE)
    #             # user_query = re.sub(' +',' ', re.sub('[^A-Za-z0-9 &\-\']', '', user_query))
    #             to_check_query = " ".join([ obj.lemmatizer.lemmatize(word) for word in user_query.lower().split() ])
    #             matched_keyword = ""
    #             to_check_desgn = [ each.strip().lower() for key in obj.designation_keys.keys() for each in obj.designation_keys[key] if key.strip().lower() != "president"]
    #             if re.findall(r'\b(' + '|'.join(to_check_desgn) + r')\b', to_check_query):
    #                 redis_data["classifier_label"] = "people"
    #             if not redis_data["classifier_label"]:
    #                 for topic, keywords in obj.pre_classifier_keys.items():
    #                     keywords = sorted(keywords, key = lambda x: len(x.split()), reverse = True)
    #                     if keywords:
    #                         matched_keyword = re.search(r'(\b'+'|'.join(keywords)+r'\b)', to_check_query)
    #                         if matched_keyword:
    #                             matched_keyword = matched_keyword.groups()[0]
    #                             redis_data["classifier_label"] = topic
    #                             break
    #             if redis_data["classifier_label"] != "people":
    #                 person_name_list, company_name_dict = obj.findOrgPrsn(user_query, redis_data)
    #             elif redis_data["classifier_label"] == "people":
    #                 if matched_keyword:
    #                     user_query = re.sub(r'\b'+matched_keyword+r'\b',"PEOPLESECTIONKEYWORD",user_query)
    #                 person_name_list, company_name_dict = obj.findOrgPrsn(user_query, redis_data)
    #             if user_query != query:
    #                 with open("changed_query_mapping.json","r") as fr:
    #                     query_mapping = json.load(fr)
    #                 query_mapping[user_query] = query
    #                 with open("changed_query_mapping.json","w") as fw:
    #                     json.dump(query_mapping, fw, indent=4)
    # except Exception as e:
    #     print "\n Error in fetch name : ", traceback.format_exc(), e
