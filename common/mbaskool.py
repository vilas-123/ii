import re
import json
import gearman
import traceback
from copy import deepcopy
from pprint import pprint
from helper.cleaner import Cleaner
from common.mongo_get_store import MongoGetStore
from tatabot.extractor.add_new_sfdc_companies import AddResolution
from unidecode import unidecode

class MbaSkoolData(object):
    def __init__(self):
        self.cln_obj = Cleaner()
        self.mongo_obj = MongoGetStore()
        with open("web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./common/empty_comp_dict.json") as f:
            self.empty_comp_dict = json.load(f)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.config["mbaskool_login"]), self.getLink)
        self.company_json = json.load(open("helper/company_name_url.json", "r"))
        self.source_db = self.mongo_obj.client["tata_company_data"]
        self.resolution_obj = AddResolution()
        
    def mongoReader(self,company_dict):
        info,direct_match,company_match,stripped_match,search_name_match,loose_match = [],[],[],[],[],[]
        result_flag = False
        try:
            source_collection = self.source_db["MbaSkoolCompanyDetail"]
            sfdc_name = company_dict.get("SFAccounts_Name",'')
            company_name = company_dict.get("company_name",'')
            stripped_name = company_dict.get("stripped_name",'')
            # search_names = company_dict.get("search_names",[])
            print "Getting direct_match for: ", sfdc_name
            direct_match = list(source_collection.find({"company":{"$regex":"^"+re.escape(sfdc_name)+"$","$options":"i"}},{"_id":0}))
            if not direct_match:
                print "Getting company_match for: ", company_name
                company_match = list(source_collection.find({"company":{"$regex":"^"+re.escape(company_name)+"$","$options":"i"}},{"_id":0}))
            
            if not direct_match and not company_match:
                print "Getting stripped_match for: ", stripped_name
                stripped_match = list(source_collection.find({"company":{"$regex":"^"+re.escape(stripped_name)+"$","$options":"i"}},{"_id":0}))
            
            # if not direct_match and not company_match and not stripped_match:
            #     print "Getting search_name_match for: ", search_names
            #     search_name_match = list(source_collection.find({"company":{"$regex":('|').join(search_names),"$options":"i"}},{"_id":0}))
            
            if not direct_match and not company_match and not stripped_match:
                print "Getting loose_match for company_name : ", company_name
                loose_match = list(source_collection.find({"company":{"$regex":re.escape(company_name),"$options":"i"}},{"_id":0}))
            
            if not direct_match and not company_match and not stripped_match and not loose_match:
                print "Getting loose_match for stripped_name: ", stripped_name
                loose_match = list(source_collection.find({"company":{"$regex":re.escape(stripped_name),"$options":"i"}},{"_id":0}))
            
            if direct_match: info = direct_match
            elif company_match: info = company_match
            elif stripped_match: info = stripped_match
            # elif search_name_match: info = search_name_match
            elif loose_match: info = self.get_comp_mapping(loose_match,sfdc_name,company_name,stripped_name)
            if isinstance(info,list) :
                if len(info) > 1 :
                    links = [each.get('link','') for each in info]
                    links.sort()
                    info = [each for each in info if each.get('link','') == links[0]][0]
                elif len(info)== 1:info = info[0]
                else : info = {}
        except Exception:
            print traceback.format_exc()
            info = {}
        return info
    
    def get_comp_mapping(self, companies_list,sfdc,company,stripped):
        mapping_dict = {"sfdc_name":[],"company_name":[],"stripped_name":[]}
        result = {}
        try:
            for comp in companies_list:
                cleaned_name, _ = self.resolution_obj.process_bracket_text(unidecode(comp["company"]))
                cleaned_name = re.sub("\'s", " ", cleaned_name).strip()
                cleaned_name = self.resolution_obj.cleaner_obj.synonymsMatch(cleaned_name)
                stripped_name = self.resolution_obj.cleaner_obj.synonymsMatch(cleaned_name, True)
                if cleaned_name.lower() == sfdc.lower() : mapping_dict['sfdc_name'].append(comp)
                if stripped_name.lower() == sfdc.lower() : mapping_dict['sfdc_name'].append(comp)
                if cleaned_name.lower() == company.lower() : mapping_dict['company_name'].append(comp)
                if stripped_name.lower() == company.lower() : mapping_dict['company_name'].append(comp)
                if cleaned_name.lower() == stripped.lower() : mapping_dict['stripped_name'].append(comp)
                if stripped_name.lower() == stripped.lower() : mapping_dict['stripped_name'].append(comp)
        except Exception as e:
            print ("Error in get_comp_mapping:")
            print (traceback.format_exc(), e)
            
        if mapping_dict["sfdc_name"] : result = mapping_dict["sfdc_name"][0]
        elif mapping_dict["company_name"] : result = mapping_dict["company_name"][0]
        elif mapping_dict["stripped_name"] : result = mapping_dict["stripped_name"][0]
        
        return result
    
    def getLink(self , gjob, gdata):
        data = json.loads(gdata.data)
        companies_list = data["companies_list"]
        print "\ncompany_list: ", map(lambda x:x["SFAccounts_Name"],companies_list)
        search_list = {}
        try:
            for company_entity in companies_list:
                mongo_data = self.mongoReader({k:v for k,v in company_entity.items() if k not in ['SFAccounts_Id','SFAccounts_Account_ID__c']})
                link_list = [self.generate_search_dict({"company_name": mongo_data.get("company",""), "site_link": mongo_data.get("link","")}, mongo_data.get("company",""))] if mongo_data else []
                # print "Getting search results for: ", company_entity["SFAccounts_Name"]
                # for search_name in company_entity["search_names"]:
                #     print "\tSearch term: ", search_name
                #     for company_name, company_url in self.company_json.items():
                #         if search_name and company_url and self.gramMatch(search_name, company_name):
                #             company_name_url = {"company_name": company_name, "site_link": company_url}
                #             link_list.append(self.generate_search_dict(company_name_url, search_name))
                
                intermediate_results = {x["site_link"]["mbaskool"]:x for x in link_list}.values()
                intermediate_results = sorted(intermediate_results, key=lambda x: (len(x['company_name']),x["company_name"]))
                if company_entity["SFAccounts_Name"] not in search_list:
                    search_list[company_entity["SFAccounts_Name"]] = intermediate_results
                    self.mongo_obj.save_crawlers_search("mbaskool", company_entity["SFAccounts_Name"], intermediate_results)

                print "printing first 5 search results..."
                pprint({key: map(lambda x:(x["company_name"],x["site_link"].get("mbaskool","")),values[:5]) for key, values in search_list.items()})
        except Exception as e:
            print "\n Error in getCompanyUrl : ", traceback.format_exc()
            
        data["search_resources"]["mbaskool"] = search_list
        data["crawler_name"] = "mbaskool"
        print json.dumps(data,indent=4)
        self.gm_client.submit_job(str(self.worker_names["search_list_accumulator"]), json.dumps(data), background= True)
        print "Data sent"
        print "------"*20
        return json.dumps({})

    def generate_search_dict(self, result_dict, company_name):
        matched_company = result_dict["company_name"]
        details = deepcopy(self.empty_comp_dict)
        details["company_name"] = matched_company.lower()
        details["stripped_name"] = self.cln_obj.synonymsMatch(matched_company, True)
        details["search_term"] = company_name
        details["site_link"]["mbaskool"] = result_dict["site_link"]
        return details

    def gramMatch(self, company_name,search_result):
        flag = False
        company_name = company_name.strip().lower()
        cleaned_company_name = re.sub(' +',' ', re.sub('[^A-Za-z0-9 -&]', '', company_name))
        pattern = r'\b' + re.escape(company_name) + r'\b'
        cleaned_pattern = r'(\b|\s)' + re.escape(cleaned_company_name) + r'(\b|\s)'
        if re.search(pattern,search_result, re.IGNORECASE) or re.search(cleaned_pattern,re.sub(' +',' ', re.sub('[^A-Za-z0-9 -&]', '', search_result)), re.IGNORECASE):
            flag = True
        return flag

if __name__ == "__main__":
    ask_obj = MbaSkoolData()
    print "waiting for call..."
    ask_obj.gm_worker.work()
