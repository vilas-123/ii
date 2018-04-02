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
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("tata_heatmap_excel",self.main)
        self.heatmap_mongo = HeatmapMongo()

    def main(self, gjob, gdata):
        try:
            data_dict = json.loads(gdata.data)
            company_data = data_dict.get('company_data',[])
            if company_data:company_data = company_data[0]
            site_link = company_data.get('site_link',{})
            sfdc = site_link.get('sfdc',{})
            customer_names = sfdc.get('customer_names','')
            excel_data = self.heatmap_mongo.companyExcelDataByKey(customer_names = customer_names.title())
            # print (json.dumps(excel_data,indent = 4))
            data_dict.update({"data":excel_data,"crawler_type" : "heatmap","crawler_name" : "heatmap_excel"})
            self.gm_client.submit_job("tata_heatmap_accumulator", json.dumps(data_dict), background= True)
            print("EXCEL Data sent to accumulator.............!!!")
        except Exception as e:
            print traceback.format_exc()
        return json.dumps({})

if __name__ == "__main__" :
    HeatmapExcelCrawler().gm_worker.work()
