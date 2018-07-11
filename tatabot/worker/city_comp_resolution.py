from pymongo import MongoClient
from copy import deepcopy
import itertools
import traceback
import codecs
import json
import re

class CityCompResolution(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        if self.config["mongo_security_flag"]:
            self.mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.mongo_obj = MongoClient()
        # self.mongo_obj = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.db = self.mongo_obj["tata_company_data"]
        self.company_search_collection = self.db["tata_company_search"]
        self.comp_identifier_db = self.mongo_obj["tata_compname_resolution"]
        self.city_comp_collection = self.db["tata_comp_city_resolution"]
        self.mca_all_data_collection = self.comp_identifier_db["mca_companies_all"]
        with open("tatabot/helper/big_population_cities.json") as fr:
            self.big_cities = json.load(fr)
        with codecs.open('geographic/country_city.json', "r",encoding='utf-8', errors='ignore') as f:
            all_city_dict = json.load(f)
            self.all_cities = map(lambda x: x.strip().lower(), list(itertools.chain.from_iterable(all_city_dict.values())))
        self.city_resolved_as_companies = self.city_comp_collection.distinct("name",{"company":1})

    def saveCityComp(self, city_comp_resp, user_query):
        all_city_comp_names = map(lambda x:x['name'],city_comp_resp)
        remove_city_list = map(lambda x:x['name'],filter(lambda x:x['val']=='city',city_comp_resp))
        for elem in all_city_comp_names:
            data_to_save = {"query": user_query, "name": elem, "city": 0,"company":0}
            if elem in remove_city_list:
                data_to_save["city"] = 1
            else:
                data_to_save["company"] = 1
            self.city_comp_collection.insert(data_to_save)
        return remove_city_list

    def checkCityComp(self, json_data, response, redis_data):
        removed_options = []
        common_city_comp = list(set(json_data['company_name']).intersection(self.big_cities))
        common_city_comp = list(set(common_city_comp) - set(self.city_resolved_as_companies))
        print "common_city_comp ==>", common_city_comp
        # if common_city_comp and len(common_city_comp) == 1 and not set(common_city_comp).intersection(self.city_resolved_as_companies):
        if common_city_comp:
            resp = ""
            start_resp = "Help me to learn by cliking on appropriate option."
            question = "<br>What do you mean by"
            container = '''<div class="radio_container">'''
            container_closer = '''</div>'''
            # submit_btn_html = '''<button type="submit" class="btn btn-default">Submit</button>'''
            submit_btn_html = '''<button class="submit" disabled >Submit</button>'''
            for common_entity in common_city_comp:
                common_entity = common_entity.strip().lower()
                matched_document = self.city_comp_collection.find_one({"name":common_entity})
                if not matched_document:
                    button_html = ""
                    for entity in ["city", "company"]:
                        button_html += '''<label class="radio-inline"><input class="radio-option" type="radio" name=''' + common_entity + ''' value=''' + entity + '''>''' + entity.title() + '''</label>'''
                        # button_html += '''<input class= 'company_list' comp-data= ' '''+json.dumps({common_entity:entity})+ ''' ' selection-type= 'city_company_question'  comp-name= ' ''' +str(entity) + ''' ' type="button" value = ' ''' +entity.title()+ ''' ' /> '''
                    # resp += "<br>What do you mean by <b>" + common_entity + "</b>?" + button_html
                    resp += '''<span style="display: inline-block; word-break: break-all; margin-right: 10px;margin-bottom: 5px;"><b>''' + common_entity.title() + ": </b></span>" + button_html + "<br>"
                elif matched_document["city"]:
                    removed_options.extend([i for i in json_data["searched_results"] if i["search_term"].strip().lower() != common_entity])
            if resp:
                response["response_text"] = start_resp + question + container + resp + "<br>" + submit_btn_html + container_closer
                response["suggestions"] = True
                redis_data["asked_city_comp_question"] = True
        return response, redis_data, removed_options

    def removeSmallComp(self, query, company_name_list):
        try:
            if query.strip().lower() in self.all_cities and query.strip().lower() not in self.city_resolved_as_companies and company_name_list:
                print "checking for major company"
                company_name_list_copy = deepcopy(company_name_list)
                big_comp_found = False
                for each_comp in company_name_list_copy:
                    mca_comp_match = list(self.mca_all_data_collection.find({'COMPANY_NAME': {'$options': 'i', '$regex': '^\\s*'+each_comp+'\\s*' }}))
                    if mca_comp_match:
                        if any(map(lambda x: bool(x["COMPANY_STATUS"] in ["ACTIVE","ACTIVE-IN-PROGRESS", "ACTIVE IN-PROGRESS"] and x["Authorized Capital Rs"]>100000), mca_comp_match)):
                            big_comp_found = True
                    else:
                        big_comp_found = True
                    if big_comp_found:
                        if query.strip().lower() not in self.big_cities:
                            data_dict = {"query" : "Not Available","company" : 1,"name" : query.strip().lower(),"city" : 0}
                            cursor = self.city_comp_collection.find({"name":query.strip().lower()})
                            if not cursor.count():
                                self.city_comp_collection.insert(data_dict)
                            self.city_resolved_as_companies.append(query.strip().lower())
                        break
                if not big_comp_found:
                    print "\t" + query + ": small company"
                    company_name_list = []
                else:
                    print "\t" + query + ": major company"
        except Exception as e:
            print "Error in removeSmallComp:\n", traceback.format_exec()
        return company_name_list

    def filterCities(self, spacy_query, focus_word_dict):
        to_remove_keys = []
        query = str(spacy_query)
        focus_words = focus_word_dict.keys()
        city_focus_words = list(set(focus_words).intersection(self.all_cities))
        city_focus_words = list(set(city_focus_words)-set(self.city_resolved_as_companies))
        remaining_focus_word = list(set(focus_words)-set(city_focus_words))
        if len(focus_words)>1 and city_focus_words and remaining_focus_word and all(map(lambda x: x in query.split(),city_focus_words)):
            for each in city_focus_words:
                pre_index = query.split().index(each) - 1
                if pre_index in range(len(spacy_query)) and str(spacy_query[pre_index].dep_) == "prep":
                    data_dict = {"query" : query.strip().lower(),"company" : 0,"name" : each ,"city" : 1}
                    cursor = self.city_comp_collection.find({"name":query.strip().lower()})
                    if not cursor.count():
                        self.city_comp_collection.insert(data_dict)
                    self.city_resolved_as_companies.append(each)
                    to_remove_keys.append(each)
        print "Removing city names with preposition: ", to_remove_keys
        focus_word_dict = {k:v for k,v in focus_word_dict.items() if k not in to_remove_keys}
        return focus_word_dict

    def remove_existing_city_country(self, query):
        # to handle queries like
        #    oracle corporation, redwood city, united states of america
        #    ibm deutschland business services gmbh - Ehningen , Germany
        # more efficiently
        city, country = "", ""
        try:
            splitted_query = map(lambda x:x.strip().lower(), re.split(r'-|,',query))
            if len(splitted_query) in [2,3]:
                distinct_city = filter(None,map(lambda x:x.strip().lower(),self.company_search_collection.distinct("company_data_list.city")))
                distinct_country = filter(None,map(lambda x:x.strip().lower(),self.company_search_collection.distinct("company_data_list.country")))
                if set(splitted_query[1:]) < set(distinct_city + distinct_country):
                    query = splitted_query[0]
                    if len(splitted_query) == 2:
                        if splitted_query[1] in distinct_city: city = splitted_query[1]
                        if splitted_query[1] in distinct_country: country = splitted_query[1]
                    if len(splitted_query) == 3:
                        if splitted_query[1] in distinct_city: city = splitted_query[1]
                        if splitted_query[2] in distinct_country: country = splitted_query[2]
        except Exception as e:
            print "Error in remove_existing_city_country:\n", traceback.format_exc(),e
        return query, city, country

if __name__ == '__main__':
    obj = CityCompResolution()
