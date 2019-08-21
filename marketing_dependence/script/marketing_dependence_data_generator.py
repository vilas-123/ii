import json
import time
import gearman
import datetime
import traceback

from marketing_dependence.script.marketing_dependence_database import MARKETING_DEPENDENCY_DATABASE
from marketing_dependence.script.marketing_dependence_data_processing import MARKETING_DEPENDENCY_DATA_PROCESSING


class MARKETING_DEPENDENCY_DATA_GENERATOR(MARKETING_DEPENDENCY_DATABASE,MARKETING_DEPENDENCY_DATA_PROCESSING):
    def __init__(self):
        super(MARKETING_DEPENDENCY_DATA_GENERATOR,self).__init__()
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("marketing_dependency_data_generation", self.mainInterface)
        self.asmi_data_request_id = "0tLKSDmUl5-sGNABAAAV__397__1562743144499"
        self.starting_data = "2017-04-01T00:00:00.000+0000"
        self.timestamp =  str(int(time.time()*1000))
        self.marketing_dependency_data_collection = "marketing_dependence_data"
        self.operation_mapping = {
            "get_marketing_dependence_raw_data" : self.getMarketingDependenceRawData
        }
    
    def getMarketingDependenceRawData(self,p_id,instant,m_d__chucks,mp_data_list):
        client = self.getMongoConnection()
        for each_account in m_d__chucks:
            account_data = {
                "group_level_account_name" : each_account["group_level_account_name"],
                "accounts" : each_account["accounts"],
                "sf_deals_products" : {},
                "icp_fitment_data" : {},
                "projection_products" : [],
                "projection_products_regions" : []
            }
            self.get_sfdc_products_icp_projection_data(each_account,account_data,client,instant)
            self.storeRawMarketingDependence(account_data,client)
            mp_data_list.append(account_data)
        self.disconnectMongoConnection(client)

    # def mainInterface(self,_,gd):
    def mainInterface(self,instant):    
        print "CALL RECIVED"
        # instant = json.loads(gd.data)
        print json.dumps(instant,indent =4)
        client = self.getMongoConnection()
        self.timestamp =  str(int(time.time()*1000))
        self.multiprocessing_interface(instant,self.getAccounts(client),"get_marketing_dependence_raw_data")
        self.disconnectMongoConnection(client)
        print "DONE WITH THE JOB"
        return ""

if __name__ == "__main__":
    # MARKETING_DEPENDENCY_DATA_GENERATOR().gm_worker.work()
    MARKETING_DEPENDENCY_DATA_GENERATOR().mainInterface({
        'username': 'SANJEEV NAIR',
        'socket_id': 'bV2BSw2Kbxds3PDfAAAC',
        'userId': 397,
        'request_type':'get_marketing_dependence_data',
        'filters': {},
        "Date" : ["2017-04-01","2019-08-01"],
        'email': 'Sanjeev.Nair2@contractor.tatacommunications.com'
    })