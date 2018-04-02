import re
import json
import redis
import itertools
import traceback
from pymongo import MongoClient

class SetDefaultCompany(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open('tatabot/extractor/company_abbreviations.json') as fr:
            self.company_abbreviations = json.load(fr)
        if self.config["mongo_security_flag"]:
            mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            mongo_obj = MongoClient()
        self.suggestion_collection = mongo_obj["tata_company_data"]["tata_company_suggestion_collection"]
        self.user_collection = mongo_obj["tata_company_data"]["tata_user_details"]

    # remaining_companies = filter(lambda each_dict: each_dict["id"] != selected_company_id,company_options
    #to filter out companies name when user clicks the "Not this company" button

    def setDefaultCompany(self, user_query, company_names, redis_data):
        user_id = redis_data.get("query_details",{}).get("user_id",0)
        all_options = redis_data["searched_company"]
        sfdc_priority_companies = filter(lambda x:x['site_link'].get("sfdc"),all_options)
        matched_comp_id = self.getCompanySuggestions(company_names, user_id)
        matched_comp = [comp for comp in all_options if comp["id"] == matched_comp_id] if matched_comp_id else []
        if not matched_comp:
            best_company_match = self.getBestCompanyMatch(sfdc_priority_companies, user_query)
            if not best_company_match:
                best_company_match = self.getBestCompanyMatch(all_options, user_query)
        if matched_comp:
            redis_data["company_dict"] = matched_comp[:1]
            redis_data["company_name"] = matched_comp[0]["company_name"]
        elif best_company_match:
            redis_data["company_dict"] = best_company_match
            redis_data["company_name"] = best_company_match[0]["company_name"]
            self.saveCompanySuggestions(company_names, redis_data["company_dict"][0], user_id)
        elif sfdc_priority_companies:
            redis_data["company_dict"] = sfdc_priority_companies[:1]
            redis_data["company_name"] = sfdc_priority_companies[0]["company_name"]
            self.saveCompanySuggestions(company_names, redis_data["company_dict"][0], user_id)
        else:
            redis_data["company_dict"] = all_options[:1]
            redis_data["company_name"] = all_options[0]["company_name"]
            self.saveCompanySuggestions(company_names, redis_data["company_dict"][0], user_id)
        # return redis_data, matched_comp_name
        return redis_data


    def createNgrams(self, splitted_data, n):
        z = (itertools.islice(splitted_data, i, None) for i in range(n))
        return zip(*z)

    def matchedCompanyByGrams(self, all_options, user_query_list, n):
        matched_comp = []
        for user_query in user_query_list:
            user_query = re.sub(r'\s+', ' ', re.sub(r'[^A-Za-z ]', ' ',user_query))
            query_split = user_query.lower().strip().split()
            query_ngrams = self.createNgrams(query_split,n)
            for each_company in all_options:
                company = re.sub(r'\s+', ' ', re.sub(r'[^A-Za-z ]', ' ',each_company["company_name"]))
                company_split = company.lower().strip().split()
                company_ngrams = self.createNgrams(company_split,n)
                if set(query_ngrams) & set(company_ngrams):
                    matched_comp.append(each_company)
                    break
            if matched_comp:
                break
        # print "matchedCompanyBy "+str(n)+" Grams:\n",matched_comp
        return matched_comp


    def getBestCompanyMatch(self, all_options, user_query):
        matched_company = self.matchedCompanyByGrams(all_options, user_query,3)
        if not matched_company:
            matched_company = self.matchedCompanyByGrams(all_options, user_query,2)
        return matched_company

    def getCompanySuggestions(self, company_names, user_id):
        resolved_company_name = company_names[0]
        suggested_comp_id = ""
        found_frm_userdb = False
        comp_res = {}
        try:
            if user_id:
                user_mongo_res = self.user_collection.find_one({"user_id":user_id,"company_suggestions.company":resolved_company_name},{"company_suggestions":1,"_id":0})
                user_mongo_res = filter(lambda x:x['company'] == resolved_company_name,user_mongo_res.get('company_suggestions',[])) if user_mongo_res else []
                if user_mongo_res:
                    comp_res = user_mongo_res[0]
                    found_frm_userdb = True
                    # print "======^^^=======suggestions found_frm_userdb"
            if not found_frm_userdb:
                cursor = self.suggestion_collection.find({"company": resolved_company_name})
                if cursor.count():
                    comp_res = list(cursor)[0]
                    if user_id: self.saveUserMongo(user_id, comp_res, resolved_company_name)
            if comp_res:
                if "suggestion_comp_id" not in comp_res:
                    self.suggestion_collection.delete_many({"company": resolved_company_name})
                else:
                    suggested_comp_id = comp_res["suggestion_comp_id"]
        except Exception, e:
            print "Error in getCompanySuggestions:\n", traceback.format_exc(),e
        return suggested_comp_id

    def saveCompanySuggestions(self, company_names, comp_suggestion_dict, user_id=0):
        try:
            resolved_company_name = ""
            if comp_suggestion_dict["search_term"] in company_names:
                resolved_company_name = comp_suggestion_dict["search_term"]
                abbr_found = filter(lambda x: set(x).intersection(company_names),self.company_abbreviations.items())
                if abbr_found:
                    resolved_company_name = "".join(set(company_names).intersection(self.company_abbreviations.keys()))

            # if len(company_names)>1:
            #     company_names = [{"company_name": each} for each in company_names]
            #     resolved_company_name = ""
            #     resolved_company_info = self.getBestCompanyMatch(company_names, [company_suggestion])
            #     if resolved_company_info:
            #         resolved_company_name = resolved_company_info[0].get("company_name","")
            # else:
            #     resolved_company_name = company_names[0]
            if resolved_company_name:
                company_suggestion_name = ", ".join(filter(None,[comp_suggestion_dict["company_name"],comp_suggestion_dict["city"],comp_suggestion_dict["country"]]))
                company_id = comp_suggestion_dict["id"]
                data = { "company" : resolved_company_name, "suggestion" : company_suggestion_name, "suggestion_comp_id": company_id }
                if user_id:
                    self.saveUserMongo(user_id, data, resolved_company_name)
                else:
                    #platform user
                    self.suggestion_collection.update({"company": resolved_company_name}, data, upsert=True)
                # cursor = self.suggestion_collection.find({"company": resolved_company_name})
                # if not cursor.count():
                #     self.suggestion_collection.insert_one(data)
                #     print "=====> Suggestion saved in mongo"
                # elif update:
                #     self.suggestion_collection.delete_many({"company": resolved_company_name})
                #     self.suggestion_collection.insert_one(data)

        except Exception as e:
            print "Error in saveCompanySuggestions:\n", traceback.format_exc()

    def saveUserMongo(self, user_id, suggestion_data, resolved_company_name):
        #To save company suggestions in tata_user_details
        try:
            if "_id" in suggestion_data: del suggestion_data["_id"]
            user_details = self.user_collection.find_one({"user_id":user_id})
            if user_details:
                comp_suggestion_data = user_details.get("company_suggestions",[])
                comp_sugg_dict = {comp_dict['company']:comp_dict for comp_dict in comp_suggestion_data}
                comp_sugg_dict[resolved_company_name] = suggestion_data
                comp_suggestion_data = comp_sugg_dict.values()
                user_details["company_suggestions"] = comp_suggestion_data
                self.user_collection.update({"_id":user_details["_id"]}, user_details)
                print "=====> Suggestion saved in tata_user_details"
        except Exception as e:
            print "Error in saveUserMongo:\n", traceback.format_exc(), e
