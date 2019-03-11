import json
import time
import gearman
import traceback
from preprocess.summarization_gensim import Summarize
from common.mongo_get_store import MongoGetStore
from common.network_IO_requests import Helper

class OverviewKableCrawler(Helper):

    def __init__(self ):
        super(OverviewKableCrawler, self).__init__()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.summarize_obj = Summarize()
        self.mongo_obj = MongoGetStore()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_overview_kable", self.overviewKableCrawler )
        self.country_code_name_mapped = self.countryCodeNameMapped()

    def countryCodeNameMapped(self):
        try:
            country_code_name_mapped ={}
            mongo_status = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                "operation":"getCountryCityRegion",
                "search_key":"country_code_name_mapped",
                "country_code":""}),background = False).result)
            if mongo_status:
                country_code_name_mapped = mongo_status.get('country_code_name_mapped',{}) if mongo_status else {}
                country_code_name_mapped = {str(name):code.split("|")[0] for code, name in country_code_name_mapped.items()}
        except Exception as e:
           print ("Error in CountryCount",traceback.format_exc(),e)
        return country_code_name_mapped
    
    def summarize(self, description):
        try:
            ratio = 0.5
            if len(description.split(".")) > 2:
                ratio = 0.2
            description = self.summarize_obj.run(description, ratio)
        except Exception:
            print traceback.format_exc()
        return description

    def dumpJson(self,diary, response_json):
        try:
            response_json["company_name"] = diary["company_name"]
            response_json["company_id"] = diary["company_id"]
            response_json["source_name"] = "kable"
            response_json["crawled_timestamp"] = self.current_milli_time()
            self.mongo_obj.storeFinanceData(response_json, "kable_crawl_data")
        except Exception:
            print traceback.format_exc()

    def receptionist(self, instant, diary):
        instant["module_name"] = "overview"
        instant["crawler_name"] = "kable"
        diary.update({
            "data" : {
                "overview" : {},
                "source_link" : []
            },
            "company_name" : instant["company_data"][0]["company_name"],
            "company_id" : instant["company_data"][0]["id"],
            "source_link" :  ("","https://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q="+str(instant["company_data"][0]["company_name"])+"&n="+str(instant["company_data"][0].get("pid", "")))[bool(instant["company_data"][0]["site_link"].get("kable", ""))],
            "url" : ("","https://technology.globaldata.com/ict-client-prospector/Summary?Id="+str(instant["company_data"][0]["site_link"].get("kable", "")))[bool(instant["company_data"][0]["site_link"].get("kable", ""))]
        })

    def overviewScrap(self, instant, diary, response_json):
        try:
            overview_mapper = { "CompanyWebsiteUrl": ["overview", "website"],
                                "Overview": ["overview", "description"],
                                "Revenue": ["key_financials", "revenue"],
                                "FiscalYearEnd": ["key_financials", "fiscal_year_end"],
                                "TotalEmployees": ["overview", "employees"],
                                "BusinessSegment": ["segments"],
                                "Locations": ["overview", "geographic_presence"],
                                "Subsidiaries": ["overview", "subsidiary"]}

            with open("./overview/overview.json", "r") as overview_file:
                    diary["data"] = json.load(overview_file)

            for k, v in overview_mapper.items():
                if k in response_json:
                    self.nestedSet(diary["data"], v, response_json[k])
            
            address_keys = ["AddressLine1", "AddressLine2", "AddressLine3", "City", "Country", "ZipCode"]
            address_list = []

            for a_key in address_keys:
                if a_key in response_json and response_json[a_key]:
                    address_list.append(response_json[a_key])

            diary["data"]["overview"]["address"] = ", ".join(address_list)
            if isinstance(diary["data"]["overview"]["founder"], list):
                diary["data"]["overview"]["founder"] = ", ".join(diary["data"]["overview"]["founder"])

            country_list = sorted(list(set([location["Country"] for location in diary["data"]["overview"]["geographic_presence"]])))

            address_keys = ["City", "Country"]
            address_list = []
            string = ""

            for loc in diary["data"]["overview"]["geographic_presence"]:
                if "IsHeadOffice" in loc and loc["IsHeadOffice"]:
                    for a_key in address_keys:
                        if a_key in loc and loc[a_key]: address_list.append(loc[a_key])
                    break

            if address_list: diary["data"]["overview"]["headquarter"] = ", ".join(address_list)
            if any([True for each in country_list if each]):
                string = "Located in " + ", ".join(country_list)
            diary["data"]["overview"]["geographic_presence"] = string

            for overview_k, overview_val in diary["data"]["overview"].iteritems():
                if isinstance(overview_val, unicode):
                     overview_val = overview_val.encode('ascii', 'ignore')
                if isinstance(overview_val, str) or isinstance(overview_val, unicode) and overview_k in ["headquarter", "address"]:
                    diary["data"]["overview"][overview_k] = str(overview_val).strip().title()
            if "description" in diary["data"]["overview"] and diary["data"]["overview"]["description"]:
                diary["data"]["overview"]["description"] = diary["data"]["overview"]["description"].replace('"', '&quot;')
                diary["data"]["overview"]["summarized_description"] = self.summarize_obj.run(diary["data"]["overview"]["description"])
                
            if diary["data"]["overview"]['subsidiary']:
                subsidiary = {
                    "duns" : 0,
                    "country" : self.country_code_name_mapped.get(response_json['Country'].lower(),"") if "Country" in response_json and response_json.get('Country','') else "",
                    "name" : response_json['Title'] if "Title" in response_json else "",
                    "roles" : "",
                    "children" : [self.updateSubsidiar(each) for each in diary["data"]["overview"]['subsidiary']]
                }
                diary["data"]["overview"]['subsidiary'] = subsidiary
            else : diary["data"]["overview"]['subsidiary'] = {}
        except Exception:
            print traceback.format_exc()
        
    def updateSubsidiar(self,data):
        mapper={"Country":"CountryName","CompanyName":"name"}
        data = {mapper.get(k,k):v for k,v in data.items()}
        data["country"] = data["CountryCode"] if data.get("CountryCode","") else self.country_code_name_mapped.get(data["CountryName"].lower(),"")
        data["roles"] = ""
        data["duns"] = ""
        return data
        
    def overviewKableCrawler(self, gjob, gdata):
        print "call received"
        instant = json.loads(gdata.data)
        diary = {}
        self.receptionist(instant, diary)
        hostname, response_status, response_json = self.requestHandler("kable",diary["url"],15,{},True,True) if  diary["url"] else ("",500,{})
        self.overviewScrap(instant,diary,response_json)
        if diary["data"]["overview"]:
            self.dumpJson(diary, response_json)
            diary["data"]["source_link"] = [diary["source_link"]]
        instant["data"] = diary["data"]
        self.gm_client.submit_job("tata_overview_accumulator", json.dumps(instant), background= True)
        return ""

    def nestedSet(self, dic, keys, value):
        try:
            for key in keys[:-1]:
                dic = dic.setdefault(key, {})
            if value == None:
                dic[keys[-1]] = ""
            else:
                if keys[-1] == "employees" and str(value) in ["0", 0]:
                    value = ""
                dic[keys[-1]] = value
        except:
            print traceback.format_exc()


if __name__ == '__main__':
    OverviewKableCrawler().gm_worker.work()
