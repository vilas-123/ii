import json
import time
import gearman
import traceback
from collections import OrderedDict

from marketing_dependence.script.marketing_dependence_database import MARKETING_DEPENDENCY_DATABASE
from marketing_dependence.script.marketing_dependence_data_processing import MARKETING_DEPENDENCY_DATA_PROCESSING


class MARKETING_DEPENDENCY_DATA_GENERATOR(MARKETING_DEPENDENCY_DATABASE,MARKETING_DEPENDENCY_DATA_PROCESSING):
    def __init__(self):
        super(MARKETING_DEPENDENCY_DATA_GENERATOR,self).__init__()
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("marketing_dependency_data_generation", self.mainInterface)
        self.asmi_data_request_id = "0tLKSDmUl5-sGNABAAAV__397__1562743144499"
        # self.starting_data = "2017-04-01T00:00:00.000+0000"
        self.timestamp =  str(int(time.time()*1000))
        # self.marketing_dependency_data_collection = "marketing_dependence_data"
        self.operation_mapping = {
            "get_marketing_dependence_raw_data" : self.getMarketingDependenceRawData
        }
    
    def getMarketingDependenceRawData(self,p_id,instant,m_d__chucks,mp_data_list,additional_data):
        client = self.getMongoConnection()
        date_range = instant["date_range"]
        for each_account in m_d__chucks:
            account_data = OrderedDict()
            account_data["group_level_account_name"] = each_account["group_level_account_name"]
            account_data["accounts"] = each_account["accounts"]
            account_data["sf_deals_products"] = OrderedDict()
            account_data["icp_fitment_data"] = {}
            account_data["projection_products"] = []
            account_data["projection_products_regions"] = []
            account_data["quarter"] = [d[2] for d in date_range]
            account_data["date_range"] = [date_range[0][0],date_range[-1][1]]
            account_data["quarter_range"] = [date_range[0][2],date_range[-1][2]]
            account_data["timestamp"] = self.timestamp
            self.get_sfdc_products_icp_projection_data(each_account,account_data,date_range,client)
            self.storeRawMarketingDependence(account_data,client)
            mp_data_list.append(account_data)
        self.disconnectMongoConnection(client)

    def mainInterface(self,instant):    
        print "CRON ACTIVATED"
        client = self.getMongoConnection()
        instant["date_range"] = self.getQTRDateRange(add_current_date = True)
        self.multiprocessing_interface(instant,self.getAccounts(client),"get_marketing_dependence_raw_data")
        self.disconnectMongoConnection(client)
        print "DONE WITH THE JOB"
        return ""

if __name__ == "__main__":
    MARKETING_DEPENDENCY_DATA_GENERATOR().mainInterface({})