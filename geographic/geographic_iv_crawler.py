import gearman
import json 
from common.iv_api import InsideViewApi
from common.mongo_get_store import MongoGetStore

class GeographicIvCrawler(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.mongo_obj = MongoGetStore()
        self.iv_api = InsideViewApi()
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["geographic_iv"]), self.getCompanyInfoIV )
     
    def getCountryIV(self, iv_dict,country_list_iv):
        try:
            if "familyTreeCompany" in iv_dict and "country" in iv_dict["familyTreeCompany"]:
                country_list_iv.append(iv_dict["familyTreeCompany"]["country"])
            if "children" in iv_dict:
                for comp_dict in iv_dict["children"]:
                    self.getCountryIV(comp_dict,country_list_iv)
        except Exception as e:
            print  "Exception in getCountryIV",e, type(iv_dict), iv_dict
            print traceback.format_exc() 
        
    def getCompanyInfoIV(self, gjob, gdata):
  
        company_dict = json.loads(gdata.data)
        country_list_iv = []
        try:
            company_id = ""
            if len(company_dict) >= 0:
                if 'site_link' in company_dict[0] and 'iv' in company_dict[0]['site_link'] and company_dict[0]['site_link']['iv']:
                    company_id = re.findall(r'\&id\=(\d+)\&', company_dict[0]['site_link']['iv'])

                #comment when company id is recieved from chat worker
                if not company_id:
                    if "stripped_name" in company_dict[0] and company_dict[0]["stripped_name"]:
                        company_name = company_dict[0]["stripped_name"]
                        search_result, resp_json_target = self.iv_api.getDetails(company_name)
                        # print search_result, resp_json_target
                        if "companies" in search_result:
                            for each_comp in search_result["companies"]:

                                if re.sub('[^a-zA-Z]+', ' ', each_comp["name"].lower()) == re.sub('[^a-zA-Z]+', ' ', company_name.lower()):
                                    company_id = each_comp["companyId"]
                                    break

            print "company id: ", company_id
            if company_id:
                iv_json = self.iv_api.getFamilyTree(str(company_id))
                self.getCountryIV(iv_json,country_list_iv)
        except:
            print "Exception in getCompanyInfoIV ", traceback.format_exc()
        self.gm_client.submit_job(str(self.worker_names["geographic_accumulator"]), json.dumps(iv_json), background= True)

if __name__ == '__main__':
    print "waiting for request:\n"
    gobj = GeographicIvCrawler()
    gobj.gm_worker.work()