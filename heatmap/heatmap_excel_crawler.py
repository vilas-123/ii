import gearman
import json
from copy import deepcopy
import traceback
from common.heatmap_mongo import HeatmapMongo

class HeatmapExcelCrawler():
    def __init__(self):
        print("HEATMAP EXCEL Listining.............!!!")
        with open("./web/config.json", "r") as filename:
            self.config = json.load(filename)
        with open("tatabot/worker_name.config","r") as config_file:
            self.bot_worker_name_config = json.load(config_file)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_heatmap_excel",self.main)
        self.heatmap_mongo = HeatmapMongo()

    def main(self, gjob, gdata):
        try:
            excel_data = []
            data_dict = json.loads(gdata.data)
            company_data = data_dict.get('company_data',[])
            if company_data:company_data = company_data[0]
            site_link = company_data.get('site_link',{})
            sfdc = site_link.get('sfdc',{})
            customer_names = sfdc.get('customer_names','')
            channel = data_dict["channel"]
            # excel_data = self.heatmap_mongo.companyExcelDataByKey(customer_names = customer_names.title())
            if sfdc:
                excel_data = self.heatmap_mongo.companyExcelDataByKey(customer_names = customer_names.title())
            else:
                search_term = company_data.get("search_term", "")
                stripped_name = company_data.get("stripped_name", "")
                company_name = company_data.get("company_name", "")
                customer_names = self.heatmap_mongo.find_excel_name(search_term, stripped_name, company_name)
                excel_data = self.heatmap_mongo.companyExcelDataByKey(customer_names = customer_names.title())

            # print (json.dumps(excel_data,indent = 4))
            data_dict.update({"data":excel_data,"crawler_type" : "heatmap","crawler_name" : "heatmap_excel"})

            crawler_data = data_dict["data"]
            if not crawler_data or not crawler_data[0]['hq_region'] or not crawler_data[0]['industry']:
                data_dict["dependent_sources"] = ["overview"]
                if channel in ["SFB","sfb_online"]:
                    self.callDepedentWorker("overview",data_dict)
            if not crawler_data or not crawler_data[0]['global_footprint'] or not crawler_data[0]['client_sites']:
                data_dict["dependent_sources"] = ["geographic"]
                if channel in ["SFB","sfb_online"]:
                    self.callDepedentWorker("geographic",data_dict)

            if not crawler_data or not crawler_data[0]['tier']:
                data_dict["dependent_sources"] = ["ict"]
                if channel in ["SFB","sfb_online"]:
                    self.callDepedentWorker("ict",data_dict)

            self.gm_client.submit_job("tata_heatmap_accumulator", json.dumps(data_dict), background= True)
            print("EXCEL Data sent to accumulator.............!!!")
        except Exception as e:
            print traceback.format_exc()
        return json.dumps({})

    def callDepedentWorker(self,tab_name,data_dict):
        data_to_send = deepcopy(data_dict)
        delete_keys = ['crawler_type','sfdc_flag','crawler_name','data','ppt_flag']
        for key in delete_keys:
            if key in data_to_send:
                del data_to_send[key]
        data_to_send['classifier'] = tab_name
        worker_name = str(self.bot_worker_name_config[tab_name])
        self.gm_client.submit_job(worker_name, json.dumps(data_to_send), background = True)
        print "calling {} worker".format(tab_name)

if __name__ == "__main__" :
    HeatmapExcelCrawler().gm_worker.work()
