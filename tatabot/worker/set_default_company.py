import re
import json
import redis
import itertools
import traceback
from pymongo import MongoClient

class SetDefaultCompany(object):

    def __init__(self):
        pass

    # remaining_companies = filter(lambda each_dict: each_dict["id"] != selected_company_id,company_options
    #to filter out companies name when user clicks the "Not this company" button

    def setDefaultCompany(self, user_query, company_names, redis_data):
        all_options = redis_data["searched_company"]
        best_company_match = self.getBestCompanyMatch(all_options, user_query)
        matched_comp_name = self.getCompanySuggestions(company_names)
        matched_comp = []
        if matched_comp_name:
            matched_comp = [ comp for comp in all_options if comp["company_name"] == matched_comp_name]
        if matched_comp and len(matched_comp) == 1:
            redis_data["company_dict"] = matched_comp
            redis_data["company_name"] = matched_comp[0]["company_name"]
        elif best_company_match:
            redis_data["company_dict"] = best_company_match
            redis_data["company_name"] = best_company_match[0]["company_name"]
            self.saveCompanySuggestions(company_names, redis_data["company_name"])
        else:
            redis_data["company_dict"] = all_options[:1]
            redis_data["company_name"] = all_options[0]["company_name"]
            self.saveCompanySuggestions(company_names, redis_data["company_name"])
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
        print "matchedCompanyBy "+str(n)+" Grams:\n",matched_comp
        return matched_comp


    def getBestCompanyMatch(self, all_options, user_query):
        matched_company = []
        matched_company = self.matchedCompanyByGrams(all_options, user_query,3)
        if not matched_company:
            matched_company = self.matchedCompanyByGrams(all_options, user_query,2)
        return matched_company

    def getCompanySuggestions(self, company_names):
        resolved_company_name = company_names[0]
        suggested_company = ""
        try:
            mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            db = mongo_obj["tata_company_data"]
            suggestion_collection = db["tata_company_suggestion_collection"]
            cursor = suggestion_collection.find({"company": resolved_company_name})
            if cursor.count():
                suggested_company = list(cursor)[0]["suggestion"]
        except Exception, e:
            print "Error in getCompanySuggestions:\n", traceback.format_exc()
        return suggested_company



    def saveCompanySuggestions(self, company_names, company_suggestion, update = False):
        try:
            mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            if len(company_names)>1:
                company_names = [{"company_name": each} for each in company_names]
                resolved_company_name = ""
                resolved_company_info = self.getBestCompanyMatch(company_names, [company_suggestion])
                if resolved_company_info:
                    resolved_company_name = resolved_company_info[0].get("company_name","")
            else:
                resolved_company_name = company_names[0]
            if resolved_company_name:
                db = mongo_obj["tata_company_data"]
                suggestion_collection = db["tata_company_suggestion_collection"]
                data = { "company" : resolved_company_name, "suggestion" : company_suggestion }
                cursor = suggestion_collection.find({"company": resolved_company_name})
                if not cursor.count():
                    suggestion_collection.insert_one(data)
                    print "=====> Suggestion saved in mongo"
                elif update:
                    suggestion_collection.delete_many({"company": resolved_company_name})
                    suggestion_collection.insert_one(data)
                    print "=====> Suggestion saved in mongo"
        except Exception as e:
            print "Error in saveCompanySuggestions:\n", traceback.format_exc()
