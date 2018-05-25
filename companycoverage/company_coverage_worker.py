import json, time, redis
import gearman
from pymongo import MongoClient
from common.platform_redis import PlatfromCacheDb 
from tatabot.worker.common_scripts import CommonScripts
from tatabot.helper.get_feature import GetFeature

class CompCoverage():

    def __init__(self):
        self.cache_obj = PlatfromCacheDb()
        self.common_scripts = CommonScripts()
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.comp_coverage = self.client["tata_company_data"]["company_coverage"]
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=5)
        self.all_keys = ["overview","finance","swot","strategy","ict","people","recent_development","geographic","vendor","research_product","research_shareholding","research_finance","research_expansion","research_technology","research_locations","heatmap"]
        # "research_financial_analysis",
        self.gm_worker.register_task(str("tata_company_coverage"),self.updateResults)
        self.GetFeature = GetFeature()

    def updateResults(self,gjob,gdata):
        print "call received.."
        gearman_data = json.loads(gdata.data)
        json_data = gearman_data["json_data"]
        results = gearman_data["results"]
        default_company = gearman_data["default_company"]
        company_id = default_company.get("id",'')
        all_tab_data = {}
        # return ''
        if results and company_id:
            all_tab_data = self.checkdata(company_id,all_tab_data)
        if all_tab_data:
            document = {'company_name':json_data.get('query','').lower(),'default_company':default_company}
            document['tab_information'] = self.getTabQuery(all_tab_data,default_company)
            print json.dumps(document['tab_information'])
            if document['tab_information'] :
                try:
                    self.comp_coverage.insert(document)
                except Exception as e:
                    print "Error ! ", e      
        # import pdb;pdb.set_trace()
        return json.dumps({})

    def checkdata(self,company_id,all_tab_data):
        while not self.getAllData(company_id):
            time.sleep(2)
        for key in self.all_keys:
            tab_data = self.redis_obj.get(str(company_id + "_" + key))
            if not tab_data : tab_data = '{}'
            all_tab_data.update({key:json.loads(tab_data)})
        return all_tab_data

    def getAllData(self,company_id):
        flag = False
        company_key = company_id + "_" 
        exists_data_keys = [ str(each.replace(company_key,'')) for each in self.redis_obj.keys() if each.startswith(company_key)]
        # if all(x in exists_data_keys for x in self.all_keys):
        keys_not_in_redis = list(set(self.all_keys) - set(exists_data_keys))
        if len(keys_not_in_redis) == 0:
            flag = True
        else : print keys_not_in_redis
        return flag

    def getTabQuery(self, initial_data, comp_dict):
        result = dict(zip(self.all_keys, [False]*len(self.all_keys)))
        preference_list = self.all_keys
        tab_query_mapping = {
            "finance": "finance",
            "ict": "ict",
            "people": "key people",
            "swot": "swot",
            "geographic": "geographical presence",
            "overview": "overview",
            "strategy": "strategy",
            "recent_development": "recent news",
            "vendor": "vendor landscape",
            "research_technology":"research technology",
            "research_locations" : "research locations",
            "research_financial_analysis" : "research financial analysis",
            "research_shareholding" : "research shareholding",
            "research_product" : "research product",
            "research_expansion" : "research expansion",
            "research_finance" : "research finance",
            "heatmap":"heatmap"
            }
        
        tab_name = initial_data.keys()        
        addition_needs = {"channel": "SFB", "user_id":initial_data.get('user_id',0)}
        for classifier_label in preference_list:
            # if classifier_label in ['research_financial_analysis','heatmap']:import pdb;pdb.set_trace()
            platform_cache = self.cache_obj.getTabData(classifier_label, comp_dict["id"])
            if platform_cache:
                data = platform_cache.get("company_data", {})
                if classifier_label == "people":
                    data = data.get("people_data",{}).get("company_data",{})
                    people_needed_redis_data = {"fetched_data":{},"person_name":"","company_name":"","company_dict":[comp_dict]}
                    response_text, _, _, _, _ = self.GetFeature.personQueries(data, people_needed_redis_data, tab_query_mapping[classifier_label], "intial_msg_dummy_socketid",addition_needs,proactive_flag=True)

                elif classifier_label in ["geographic","recent_development","heatmap"]:
                    # if classifier_label == 'heatmap' : import pdb;pdb.set_trace()                    
                    if classifier_label == 'heatmap':addition_needs['sfdc_authentication']=True
                    response_text, _, _,_ = self.common_scripts.callFeatureFunc[classifier_label](data, tab_query_mapping[classifier_label], [comp_dict], addition_needs,proactive_flag=True)

                else:

                    response_text, _, _ = self.common_scripts.callFeatureFunc[classifier_label](data, tab_query_mapping[classifier_label], [comp_dict], addition_needs,proactive_flag=True)
            
                if response_text:
                    print "Found data in cache: ", classifier_label
                    result.update({classifier_label:True})
        return result


if __name__ == '__main__':
    obj = CompCoverage()
    print "waiting for call"
    obj.gm_worker.work()
