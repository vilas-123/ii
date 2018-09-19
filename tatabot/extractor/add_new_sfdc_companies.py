import re
import json
import codecs
import itertools
import difflib
import traceback
from pymongo import MongoClient
from helper.cleaner import Cleaner
from tqdm import tqdm
from tatabot.extractor.create_company_name_variations import CompanyVariationsGenerator

class AddResolution():

    def __init__(self):
        with open('helper/sysnonyms.json', 'r') as f:
            self.comp_synonyms = json.load(f)
        self.cleaner_obj = Cleaner()
        self.comp_vars_obj = CompanyVariationsGenerator()
        self.prepositions = ["with", "at", "from", "into", "until", "among", "upon", "of", "to", "in", "for", "on", "by", "about", "through", "since", "without", "under", "within", "along", "across", "but", "up", "out", "around", "down", "off", "above", "near", "and", "&", "the"]
        self.mongo_db = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.sfdc_companies = self.mongo_db["tata_compname_resolution"]["tata_sfdc_companies_testing"]
        self.sfaccounts_collection = self.mongo_db["tata_sfdc_data"]["SFAccounts"]
        with open("tatabot/extractor/blacklist.json") as f:
            self.blacklist = json.load(f)

        with open('geographic/country_db.json') as f:
            countries_json = json.load(f)
        with codecs.open('geographic/country_city.json', "r",encoding='utf-8', errors='ignore') as f:
            indian_cities = json.load(f)["india"]
            indian_cities = [i.strip().lower() for i in indian_cities]
        with open("geographic/renamed_indian_cities.json") as f:
            renamed_indian_cities = json.load(f)
            old_city_names = list(itertools.chain.from_iterable([v.keys() for k,v in renamed_indian_cities.items()]))
            new_city_names = list(itertools.chain.from_iterable(list(itertools.chain.from_iterable([ v.values() for k,v in renamed_indian_cities.items()]))))
            renamed_indian_cities = old_city_names + new_city_names
        with open("geographic/state_country.json") as f:
            indian_states = json.load(f)['India']
        with open('geographic/countries.json') as f:
            country_names = json.load(f)
        countries_with_abbr = list(itertools.chain.from_iterable(countries_json['country'].values()))
        countries_with_abbr.extend(country_names)
        to_remove = []
        company_terms = ["opc","ivl","tpa"]
        additional_words_to_remove = ["u k","uk"]
        to_remove.extend(countries_with_abbr)
        to_remove.extend(company_terms)
        to_remove.extend(additional_words_to_remove)
        to_remove.extend(indian_cities)
        to_remove.extend(renamed_indian_cities)
        to_remove.extend(indian_states)
        self.to_remove = map(lambda x:x.strip().lower(),to_remove)

    def create_new_doc(self, doc):
        """Doc is refered from SFAccounts DB."""
        success_flag = False
        document = {}
        try:
            if not self.sfdc_companies.find_one({"SFAccounts_Id":doc["Id"]}):
                document = {
                    "SFAccounts_Name": doc["Name"],
                    "SFAccounts_Id": doc["Id"],
                    "SFAccounts_Account_ID__c": doc["Account_ID__c"],
                    "company_name": doc["Name"].strip().lower()
                    }
                success_flag = True
        except Exception as e:
            print "Error in create_new_doc:\n", traceback.format_exc(), e
        return success_flag, document

    def add_other_name(self, company_dict):
        try:
            company_name = company_dict["company_name"]
            valid_prefix = ["a div of","a division of","a dvision of", "a subsidiary of", "a unit of","aka","aka:","dba","dba:","fka","fka:","formerly","owners of","part of","unit of"]
            search_pattern = re.compile('\(.*?(' + '|'.join(valid_prefix + ["group"]) + ').*\)', flags=re.I)
            if re.search(search_pattern, company_name):
                bracket_text = re.findall(r'\(.+?\)',company_name)
                other_names = filter(None,map(lambda x:re.sub(r'\(|\)','',re.sub(r'\b(' + r'|'.join(valid_prefix) + r').+?','',x)).strip() if re.search(search_pattern,x) else None, bracket_text))
                if other_names:
                    company_dict["other_names"] = list(set(other_names))
                    print "\tAdded other names: ", other_names
        except Exception as e:
            print "Error in add_other_name:\n", traceback.format_exc(), e
        return company_dict

    def process_bracket_text(self, company_name):
        valid_abbreviation = ""
        company_name = self.replace_i_with_india(company_name)
        company_name = self.unbracket_india(company_name)
        company_name, valid_abbreviation = self.validate_abbr(company_name)
        company_name = self.remove_end_brackets_city_country(company_name)
        company_name = self.remove_all_brackets(company_name)
        return company_name, valid_abbreviation

    def replace_i_with_india(self, company_name):
        try:
            if re.search(r'\(\s?i\s?\)', company_name, flags=re.I):
                company_name = re.sub(r'\(\s?i\s?\)', 'india', company_name)
        except Exception as e:
            print "Error in replace_i_with_india:\n", traceback.format_exc(), e
        return company_name

    def unbracket_india(self, company_name):
        try:
            if re.search(r'\(\s?india\s?\)', company_name, flags=re.I):
                if re.search(r'\(\s?india\s?\)$', company_name):
                    company_name = re.sub(r'\(\s?india\s?\)', ' ', company_name)
                else:
                    company_name = re.sub(r'\(\s?india\s?\)', ' india ', company_name)
                company_name = re.sub(r'\s+',' ', company_name)
        except Exception as e:
            print "Error in unbracket_india:\n", traceback.format_exc(), e
        return company_name

    def remove_end_brackets_city_country(self, company_name):
        try:
            if re.search(r'\(.+?\)', company_name, flags=re.I):
                inside_bracket_text_list = re.findall(r'\(.+?\)', company_name)
                inside_bracket_text_list = map(lambda x: x.lower().strip().strip(")").strip("(").strip(), inside_bracket_text_list)
                to_remove_list = list(set(inside_bracket_text_list).intersection(self.to_remove))
                if to_remove_list:
                    company_name = re.sub(r'\(\s?' + r"\s?\)|\(\s?".join(to_remove_list) + r'\s?\)$',' ', company_name,flags=re.IGNORECASE)
                    for each in to_remove_list:
                        company_name = re.sub(r'\(\s?' + each + r'\s?\)',' ' + each + ' ', company_name,flags=re.IGNORECASE)
                    company_name = re.sub(r'\s+',' ',company_name).strip()
        except Exception as e:
            print "Error in remove_end_brackets_city_country:\n", traceback.format_exc(), e
        return company_name

    def validate_abbr(self, company_name):
        valid_abbreviation = ""
        try:
            avoid_abbr = ["fka ","aka ","formerly ","dba ","known as", "part of "]
            diff_obj = difflib.Differ()
            abbr_found = False
            if re.search(r"\(.+\)", company_name):
                cleaned_comp_name = re.sub(r'\(.+?\)',' ',company_name)
                cleaned_comp_name = re.sub(r'\s+',' ',re.sub(r'[^a-zA-Z0-9 ]',' ',cleaned_comp_name)).strip()
                cleaned_comp_name = self.cleaner_obj.synonymsMatch(cleaned_comp_name)
                stripped_name = self.cleaner_obj.synonymsMatch(cleaned_comp_name, True)

                calculated_abbr = map(lambda x:"".join([word.strip().lower()[0] for word in x.split() if word not in self.prepositions]), [cleaned_comp_name, stripped_name])

                inside_bracket_text_list = re.findall(r'\(.+?\)', company_name)
                inside_bracket_text_list = map(lambda x: x.lower().strip().strip(")").strip("(").strip(), inside_bracket_text_list)
                inside_bracket_text_list = map(lambda x: re.sub(r'\s+',' ',re.sub(r'[^a-zA-Z0-9 ]',' ',x)), inside_bracket_text_list)
                inside_bracket_text_list = map(lambda x: re.sub(r'\s+',' ',re.sub(r'\.','',x)), inside_bracket_text_list)
                abbr_list = [i for i in inside_bracket_text_list if len(i) > 1 and len(i.split()) == 1 and not re.search(r"^" + r"|^".join(avoid_abbr),i)]
                for comp_abbr in calculated_abbr:
                    for each_abbr in abbr_list:
                        char_diff = list(diff_obj.compare(comp_abbr,each_abbr))
                        char_diff = [i for i in char_diff if i.startswith(("-","+"))]
                        if comp_abbr == each_abbr or len(char_diff) <= 1 or (len(comp_abbr) >= 3 and len(char_diff) <= 2) and each_abbr not in ["pvt","ltd","pty","pte"]:
                            abbr_found = True
                            valid_abbreviation = each_abbr
                            abbr_removed_comp = re.sub(r'\(.+?\)',' ', company_name,flags=re.IGNORECASE)
                            abbr_removed_comp = re.sub(r'\s+',' ',abbr_removed_comp).strip()
                            company_name = abbr_removed_comp
                            break

                    if abbr_found:
                        break
        except Exception as e:
            print "Error in validate_abbr:\n", traceback.format_exc(), e
        return company_name, valid_abbreviation

    def remove_all_brackets(self, company_name):
        try:
            if re.search(r"\(.+\)", company_name):
                inside_bracket_text_list = re.findall(r'\(.+?\)', company_name)
                inside_bracket_text_list = list(set(map(lambda x: x.lower().strip().strip(")").strip("(").strip(), inside_bracket_text_list)))
                cleaned_bracket_text_dict = {key:re.sub(r'\s+',' ',re.sub(r'[^a-zA-Z0-9 ]',' ',key)) for key in inside_bracket_text_list}
                cleaned_bracket_text_dict = {key: re.sub(r'\s+',' ',re.sub(r'\.','',val)).strip().lower() for key, val in cleaned_bracket_text_dict.items()}
                to_remove_bracket_keys = [key for key, val in cleaned_bracket_text_dict.items() if set(val) - set(sum(self.comp_synonyms.values(),[]) + ["p"])]
                if to_remove_bracket_keys:
                    company_name = re.sub(r'\(\s*?(' + r'\s*?|\s*?'.join(map(lambda x:re.escape(x),to_remove_bracket_keys)) + r'\s*?)\)',' ',company_name, flags=re.IGNORECASE)
                    company_name = re.sub(r'\s+',' ',company_name).strip()
        except Exception as e:
            print "Error in remove_all_brackets:\n", traceback.format_exc(),e
        return company_name

    def create_variations(self, company_dict, save=False):
        try:
            compname = company_dict["company_name"]
            company_dict["stripped_name"] = self.cleaner_obj.synonymsMatch(compname, True)
            cleaned_comp_name = self.cleaner_obj.synonymsMatch(compname)
            all_comp_names = []
            all_comp_names.append(cleaned_comp_name)
            all_comp_names.extend(company_dict.get("other_names",[]))
            all_comp_names = filter(None, all_comp_names)
            company_variations = company_dict.get("variations",[])
            for company_name in all_comp_names:
                company_variations.extend(self.comp_vars_obj.getVariations(company_name, self.blacklist))
            if company_dict.get("abbr",""): company_variations.append(company_dict["abbr"])
            company_variations = filter(None,list(set(company_variations)))
            company_variations.sort(key=len)
            company_dict["variations"] = company_variations
            company_dict["company_name"] = cleaned_comp_name
            if company_dict["company_name"] and save:
                self.sfdc_companies.insert(company_dict)
            if "_id" in company_dict: del company_dict["_id"]
        except Exception as e:
            print "Error in create_variations:\n", traceback.format_exc(), e
        return company_dict

    def main(self):
        all_sfaccounts = self.sfaccounts_collection.find()
        for sfdoc in tqdm(all_sfaccounts):
            flag, company_dict = self.create_new_doc(sfdoc)
            if flag:
                company_dict = self.add_other_name(company_dict)
                company_name, abbr = self.process_bracket_text(company_dict["company_name"])
                company_dict["company_name"] = company_name
                if abbr: company_dict["abbr"] = abbr
                company_dict = self.create_variations(company_dict, save=True)
                existing_doc = self.mongo_db["tata_compname_resolution"]["tata_sfdc_companies"].find_one({"SFAccounts_Id":company_dict["SFAccounts_Id"]},{"_id":0})
                if company_dict != existing_doc:
                    old = existing_doc["stripped_name"]
                    new = company_dict["stripped_name"]
                    data_to_insert = {
                        "SFAccounts_Name": company_dict["SFAccounts_Name"],
                        "old_company_name":existing_doc["company_name"],
                        "new_company_name":company_dict["company_name"],
                        "old_stripped_name":existing_doc["stripped_name"],
                        "new_stripped_name":company_dict["stripped_name"],
                        "old_missing":list(set(new.split())-set(old.split())),
                        "new_missing":list(set(old.split())-set(new.split()))
                        }
                    self.mongo_db["tata_compname_resolution"]["validation"].insert(data_to_insert)

    def add_abbr_from_json(self):
        with open("tatabot/extractor/company_abbreviations.json") as f:
            abbr_data = json.load(f)
        sfdc = self.mongo_db["tata_compname_resolution"]["tata_sfdc_companies"]
        for abbr, fullform in abbr_data.items():
            abbr = abbr.strip().lower()
            fullform = self.cleaner_obj.synonymsMatch(fullform)
            stripped_form = self.cleaner_obj.synonymsMatch(fullform,True)
            all_matched = []
            all_matched.extend(list(sfdc.find({"company_name":fullform})))
            all_matched.extend(list(sfdc.find({"stripped_name":stripped_form})))
            all_matched.extend(list(sfdc.find({"variations":{"$in":[fullform,stripped_form]}})))
            all_matched = {i["SFAccounts_Id"]:i for i in all_matched}.values()
            for each_doc in all_matched:
                if not each_doc.get("abbr",""): each_doc["abbr"] = str(abbr)
                variations = each_doc["variations"]
                if abbr not in variations:
                    variations.append(abbr)
                each_doc["variations"] = variations
                print "\t", each_doc["company_name"]
                sfdc.update({"_id":each_doc["_id"]},each_doc)
                print "----"*10


if __name__ == '__main__':
    obj = AddResolution()
    # obj.main()
    obj.add_abbr_from_json()
