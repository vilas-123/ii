import json
import sys
from copy import deepcopy
import traceback
import gearman
import requests
from bs4 import BeautifulSoup
from preprocess.summarization_gensim import Summarize
from common.get_proxy import GetProxyClass
from common.mongo_get_store import MongoGetStore

class SWOTMBACrawler(object):
    
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.proxy_dict = GetProxyClass().getProxy()
        self.mongo_obj = MongoGetStore()
        self.summarize_obj = Summarize()
        self.overview_json_format = json.load(open("./overview/overview.json", "r"))
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["swot_mbaskool"]), self.swotMbaskoolCrawler )
        
        
    def swotMbaskoolCrawler(self, gjob, gdata):
        data_dict = json.loads(gdata.data)
        data_dict["data"] = {}
        data_dict["crawler_type"] = "swot"
        data_dict["crawler_name"] = "mbaskool"
        data_dict["fresh_data"] = False
        company_name = ""
        company_dict = data_dict["company_data"]
        unique_id = data_dict["unique_id"]
        data_from_mongo = data_dict[unique_id].get("mbaskool", {})
        crawl_status = data_dict[unique_id].get("mbaskool_crawl_status", True)
        site_link = ""
        
        try:
            if company_dict:
                company_name = company_dict[0]["company_name"]
                site_link = company_dict[0]["site_link"].get("mbaskool", "")
                
            if crawl_status:
                data_dict["fresh_data"] = True
                swot_json = json.load(open("./swot/swot_analysis.json", "r"))
                if site_link:
                    site_link = "http://www.mbaskool.com" + site_link
                    main_link = requests.get(site_link, proxies = self.proxy_dict) 
                    new_soup = BeautifulSoup(main_link.text, "lxml")
                    DataGrid = new_soup.find('table')
                    temp_list = swot_json["swot"].keys()

                    for tabel_data in DataGrid.findAll('tr'):
                        # print tabel_data
                        all_td = tabel_data.findAll('td')
                        if len(all_td) == 1 :
                            flag = False
                            topic = all_td[0].text.replace(' ','').lower()
                            if "swotanalysis" in topic:flag = True
                        if len(all_td) > 1 and flag:
                            key = all_td[0].text.lower().strip("\n").strip(' ')
                            if key in temp_list: key = temp_list[temp_list.index(key)]
                            value = all_td[1].text.strip("\n")
                            swot_json["swot"][key] = [{"Type":key,"Description":value, "Title": ""}]
                            
                    swot_json = self.getSummerizedSwot(deepcopy(swot_json))                                    
                data_dict["data"] = swot_json
            else:
                data_dict["data"] = data_from_mongo
        except Exception as e:
            print "Exception in Swot kable crawler", e

        self.gm_client.submit_job(str(self.worker_names["swot_accumulator"]), json.dumps(data_dict), background= True)
        print "call sent to accumulator ..."
        return json.dumps({})
        
    
    def getSummerizedSwot(self, swot_json):

        try:
            if "swot" in swot_json and swot_json["swot"]:
                for swot_k, swot_val_list in swot_json["swot"].items():
                    if swot_val_list:
                        new_val_list = []
                        for val_dict in swot_val_list:
                            if "Description" in val_dict and val_dict["Description"]:
                                new_val_dict = deepcopy(val_dict)
                                ratio = 0.5

                                if len(val_dict["Description"].split(".")) > 2:
                                    ratio = 0.2

                                new_val_dict["Description"] = self.summarize_obj.run(val_dict["Description"], ratio)

                                new_val_list.append(new_val_dict)
                        swot_json["swot"][swot_k+"_summarized"]  = new_val_list
        except:
            print "Exception in getSummerizedSwot", traceback.format_exc()
        # return json.dumps(swot_json, indent = 4)
        return swot_json
    
if __name__ == '__main__':
    SWOTMBACrawler().gm_worker.work()



