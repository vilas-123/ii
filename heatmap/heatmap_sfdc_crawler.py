import gearman
import json
from copy import deepcopy
import traceback
from common.heatmap_mongo import HeatmapMongo

class HeatmapSfdcCrawler():
    def __init__(self):
        print("HEATMAP SFDC Listining.............!!!")
        with open("./web/config.json", "r") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_heatmap_sfdc",self.main)
        self.gm_worker.register_task("heatmap_sfdc", self.data_from_ui)
        self.heatmap_mongo = HeatmapMongo()

    def findLatest(self, sfdc_list):
        sfdc_data_dict = {}
	if sfdc_list:
            sfdc_data_dict = sfdc_list[0]
        for each in sfdc_list:
            if each['LastActivityDate'] > sfdc_data_dict['LastActivityDate']:
                sfdc_data_dict = each
        return sfdc_data_dict

    def main(self, gjob, gdata):
        try:
            data_dict = json.loads(gdata.data)
            company_data = data_dict.get('company_data',[])
            # import pdb; pdb.set_trace()
            data_dict.update({"sfdc_flag":False})
            if company_data:
                company_data = company_data[0]
            site_link = company_data.get('site_link',{})
            sfdc = site_link.get('sfdc',{})
            sfdc_name = sfdc.get('sfdc_name','')
            sfdc_data = []
            sfdc_deals_data = {}
            sfdc_data= self.heatmap_mongo.companySfdcAccountDataByKey(sfdc_name = sfdc_name.title())
            sfdc_data = self.findLatest(sfdc_data)
            if sfdc_data:
                sfdc_deals_data= self.heatmap_mongo.companySfdcDealsDataByKey(sfdc_data["Id"])
            sfdc_deals_data.update(sfdc_data)
            print (json.dumps(sfdc_deals_data,indent = 4))
            data_dict.update({"data":[sfdc_deals_data],"crawler_type" : "heatmap","crawler_name" : "heatmap_sfdc"})
            self.gm_client.submit_job("tata_heatmap_accumulator", json.dumps(data_dict), background= True)
            print("SFDC Data sent to accumulator.............!!!")
        except Exception as e:
            print traceback.format_exc()
        return json.dumps({})

    def data_from_ui(self, gjob, gdata):
        try:
            # import pdb; pdb.set_trace()
            sfdc_flag = False
            data_dict = json.loads(gdata.data)
            company_id = data_dict.get("company_id","")
            AccountId = data_dict.get("ID", "")
            query = data_dict.get("selected_val", "")
            # query = 'Closed Dropped'

            sfdc_deals_data= self.heatmap_mongo.companySfdcDealsDataByKey(AccountId)
            if 'sfdc_analysis' in sfdc_deals_data:
                sfdc_flag = True
                sfdc_deals_data = sfdc_deals_data['sfdc_analysis'].get(query, {})
                print "data for filter", {query:sfdc_deals_data}
                data_dict.update({"data":{"sfdc_analysis":{query:sfdc_deals_data}},"crawler_type" : "heatmap","crawler_name" : "heatmap_sfdc", "sfdc_flag":sfdc_flag, "company_id":company_id})
                self.gm_client.submit_job(str(self.worker_names["heatmap_sender"]), json.dumps(data_dict), background= True)

        except Exception as e:
            print traceback.format_exc()
        return json.dumps({})


if __name__ == "__main__" :
    HeatmapSfdcCrawler().gm_worker.work()
