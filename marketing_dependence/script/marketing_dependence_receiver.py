import json
import time
import gearman
import traceback
import pandas as pd
from collections import OrderedDict
from marketing_dependence.script.marketing_dependence_database import MARKETING_DEPENDENCY_DATABASE
from marketing_dependence.script.marketing_dependence_data_processing import MARKETING_DEPENDENCY_DATA_PROCESSING

from socketIO_client import SocketIO
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class MARKETING_DEPENDENCY_RECEIVER(MARKETING_DEPENDENCY_DATABASE,MARKETING_DEPENDENCY_DATA_PROCESSING):
    def __init__(self):
        super(MARKETING_DEPENDENCY_RECEIVER,self).__init__()
        self.gm_worker = gearman.GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("marketing_dependency_call", self.mainInterface)
        self.starting_data = "2017-04-01T00:00:00.000+0000"
        self.timestamp =  str(int(time.time()*1000))
        self.timestamp_of_data_creation = "1564396880000"
        self.marketing_dependency_collection = "marketing_dependence_test"
        self.marketing_dependency_data_collection = "marketing_dependence_data"
        self.readFiles()
        self.request_type = {
            "get_marketing_dependence_data" : self.getMarketingDependenceData,
        }
        self.operation_mapping = {
            "set_top_accounts_data" : self.setTopAccountsData,
            "arrange_marketing_dependence_data" : self.arrangeMarketingDependenceData
        }
        self.category = ["Regional marketing", "GSE", "ABM", "Insights"]
        self.category_insight = {
            "Regional marketing" : "Regional Marketing can play a critical role in targeting the accounts which a decent Marketing Dependency Index.",
            "GSE" : "GSE and Insights can work together to target clusters in accounts which average MDI and some level of product penetration.",
            "Insights" : "Insights can play 2 thronged approach by providing deep account engagement which high MDI and more number of 'not-attempted' opportunities and working with GSE for identifying opportunity triggers in clusters.",
            "ABM" : "ABM is recommended for accounts which showcase high MDI and some account penetration."
        }
        print ("MARKETING_DEPENDENCY_RECEIVER LOADED")
    
    def fmtEmits(self,instant, response, job_type):
        data_to_send = {
            "socket_id" : instant["socket_id"]
        }
        if job_type == "get_marketing_dependence_data":
            data_to_send["request_type"] = "get_marketing_dependence_data"
            data_to_send["dependency_data"] = response
        self.uiEmits(instant,data_to_send)

    def uiEmits(self,instant,data_to_send):
        socketIO.emit("marketing_dependency_call", data_to_send)
        # print json.dumps(data_to_send,indent =4)
        print "USER DATA EMITTED"
    
    def getAccountCategory(self,account_data):
        category,insight = [], []
        x = float(account_data["x"])
        y = float(account_data["y"])
        if (x >= 2.0 and x <= 8.0) and (y >= 1.6 and y <= 2.8):
            category.extend(["Regional marketing","GSE"])
            insight.extend([self.category_insight["Regional marketing"],self.category_insight["GSE"]])
        if (x >= 7.0 and x <= 10.0) and (y >= 2.0):
            category.append("ABM")
            insight.append(self.category_insight["ABM"])
        if (x > 9.0) and (y >= 2.5):
            category.append("Insights")
            insight.append(self.category_insight["Insights"])
        return category,insight
    
    def setTopAccountsData(self,p_id,instant,m_d__chucks,mp_data_list):
        try:
            for record in m_d__chucks:
                if instant.get("filters",{}).get("Region",[]) or instant.get("filters",{}).get("Product",[]):
                    record['marketing_dependence_calculation'] = self.calculateMarketingDependenceData(record,instant)
                temp = {}
                temp['tooltip'] = OrderedDict()
                temp['label'] = record['group_level_account_name']
                temp['x'] = record['marketing_dependence_calculation']['no_of_4']
                temp['y'] = round(record['marketing_dependence_calculation']['marketing_dependence_index'], 4)
                temp['r'] = round((record['marketing_dependence_calculation']['radius'] if record['marketing_dependence_calculation']['radius'] and record['marketing_dependence_calculation']['radius'] > 1.5 else 1.5) * 2, 4)
                temp['tooltip']['Account Name'] = record['group_level_account_name']
                temp['tooltip']['No of "Not-Attempted" Opportunities'] = record['marketing_dependence_calculation']['no_of_4']
                temp['tooltip']['Marketing Dependency Index'] = round(record['marketing_dependence_calculation']['marketing_dependence_index'], 4)
                temp["tooltip"]["Projection Value ($M)"] = round(record['marketing_dependence_calculation']['radius']*2, 4)
                temp["tooltip"]["Intent Focus"] = record['marketing_dependence_calculation']['intent_status']
                temp["tooltip"]["Health of the Account"] = {
                    "heading": "View Health of the Account",
                    "health_data": self.get_account_health(record)
                    }
                temp["tooltip"]["account_details"] = {
                    "heading": "Do you want to know more?",
                    "accounts": [dict(account, link="/ui/propensity/#/company-info/" + account["sfdc_id"]) for account in record["accounts"]]
                    }
                temp["account_category"],temp["insight"] = self.getAccountCategory(temp)
                mp_data_list.append(temp)
        except Exception:
            print traceback.format_exc()

    def additional_filters(self, instant, md_data, client):
        result = []
        categorys = []
        category_filter = instant.get('filters',{}).get('Category',[])
        if category_filter: md_data['top_accounts'] = filter(lambda a:  bool(set(category_filter).intersection(set(a["account_category"]))),md_data['top_accounts'])
        map(lambda a : categorys.extend(a["account_category"]),md_data['top_accounts'])
        if categorys: md_data["filters"]["Category"] = list(set(categorys))
        
    def generate_dependency_index_and_account_mapping_data(self,top_accounts_data):
        marketing_dependency_index = []
        account_mapping = []
        for e_md_data in top_accounts_data:
            temp_mdi_data = OrderedDict()
            temp_mdi_data["Account Name"] = e_md_data['tooltip']["Account Name"]
            temp_mdi_data['No of "Not-Attempted" Opportunities'] = e_md_data['tooltip']['No of "Not-Attempted" Opportunities']
            temp_mdi_data["Projection Value ($M)"] = e_md_data['tooltip']["Projection Value ($M)"]
            temp_mdi_data["Marketing Dependency Index"] = e_md_data['tooltip']["Marketing Dependency Index"]
            for each_account in e_md_data["tooltip"]["account_details"]["accounts"]:
                temp_am = OrderedDict()
                temp_am['Group Level Account Name'] = e_md_data['tooltip']["Account Name"]
                temp_am['Account Id'] = each_account['sfdc_id']
                temp_am['Account Name'] = each_account['sfdc_name']
                account_mapping.append(temp_am)
            marketing_dependency_index.append(temp_mdi_data)
        return marketing_dependency_index,account_mapping

    def generate_marketing_dependency_sheet(self, instant,marketing_dependency_data):
        marketing_dependency_data["sheet_path"] = ""
        try:
            sheet_path = "marketing_dependence/output/" + str(instant["socket_id"]) + "_" + str(instant["userId"]) + "_" +str(int(time.time()*1000)) + ".xlsx"
            marketing_dependency_index,account_mapping = self.generate_dependency_index_and_account_mapping_data(marketing_dependency_data["top_accounts"])
            applied_filters = OrderedDict()
            if instant["filters"].get("Account Name",[]):
                applied_filters["Account Name"] = instant["filters"].get("Account Name",[])
            if instant["filters"].get("Region",[]):
                applied_filters["Region"] = instant["filters"].get("Region",[])
            if instant["filters"].get("Product",[]):
                applied_filters["Product"] = instant["filters"].get("Product",[])
            applied_filters["Date Range"] = [str(marketing_dependency_data["Date"][0]) +" - "+ str(marketing_dependency_data["Date"][1])]
            with pd.ExcelWriter("web/" + sheet_path) as writer:
               if marketing_dependency_index : pd.DataFrame(marketing_dependency_index).fillna("").to_excel(writer,sheet_name = "Top Accounts Data",index = False)
               if account_mapping : pd.DataFrame(account_mapping).fillna("").to_excel(writer,sheet_name = "Account Mapping",index = False)
               if applied_filters : pd.DataFrame.from_dict(applied_filters, orient='index').transpose().fillna("").to_excel(writer,sheet_name = "Applied Filters",index = False)
            marketing_dependency_data["sheet_path"] = "../../" + sheet_path  ##VERY IMPORTANT
        except Exception:
            print traceback.format_exc()

    def get_account_health(self, account_data):
        account_health_data = []
        temp_account_health_data = []
        for each_data in account_data["projection_sfdc_data"]:
            for product in each_data["products"]:
                temp_dict = OrderedDict()
                # temp_dict["Region"] = each_data["opp_owner_region"]
                temp_dict["Projection Name"] = product["correct_projection_name"]
                temp_dict["Opportunity Stage"] = product["selected_stage"] if product["selected_stage"] != "Ignore" else "Not Attempted"
                temp_dict["rating"] = product["sfdc_score"]
                temp_account_health_data.append(temp_dict)
        df_group = pd.DataFrame(temp_account_health_data).fillna("").groupby(["Projection Name"])
        for each_data in [sorted(group.to_dict(orient = "records"),key = lambda x:x["rating"])[0] for name,group in df_group]:
            del each_data["rating"]
            account_health_data.append(each_data)
        return account_health_data
    
    def arrangeMarketingDependenceData(self,p_id,instant,m_d__chucks,mp_data_list):
        client = self.getMongoConnection()
        for account_data in m_d__chucks:
            account_data["all_regions"] = []
            account_data["sfdc_products_data"] = []
            account_data["projection_sfdc_data"] = []
            account_data["marketing_touch_data"] = []
            self.preoperation_on_sfdc_products(account_data,client,instant)
            self.get_sfdc_projection_mapping(account_data,client,instant)
            self.get_marketing_campaign_mapping(account_data,client)
            self.calculateMarketingDependenceData(account_data,instant)
            mp_data_list.append({
                "group_level_account_name" : account_data["group_level_account_name"],
                "accounts" : account_data["accounts"],
                "projection_sfdc_data" : account_data["projection_sfdc_data"],
                # "icp_fitment_data" : account_data["icp_fitment_data"],
                "projection_products"  : account_data["projection_products"],
                "marketing_touch_data" : account_data["marketing_touch_data"],
                "marketing_dependence_calculation" : self.calculateMarketingDependenceData(account_data,instant)
            })
        self.disconnectMongoConnection(client)
    
    def getMarketingDependenceData(self,instant):
        md_data = {}
        md_data["filters"] = OrderedDict()
        client = self.getMongoConnection()
        if instant.get("Date",[]) or not self.check_user_specific_marketing_data(instant,client,self.timestamp_of_data_creation):
            if not instant.get("Date",[]): instant["Date"] = self.getDataRange(instant)
            date_series = [d[2] for d in self.getQTRDateRange(date_filter = instant["Date"], add_current_date = False)]
            raw_data = self.getExtractedRawData(client, date_series)
            marketing_dependence = self.multiprocessing_interface(instant,raw_data,"arrange_marketing_dependence_data")
            self.storeMarketingDependence(instant,{
                "date_filter" : instant["Date"],
                "date_range" : raw_data[0]["date_range"],
                "marketing_dependence": marketing_dependence
            },client)
        top_accounts_data = self.mongoQuery(instant,instant.get("filters",{}),{},md_data,client)[0]
        md_data["top_accounts"] = self.multiprocessing_interface(instant,top_accounts_data["marketing_dependence"],"set_top_accounts_data")
        self.set_filter(instant,md_data,client)
        self.additional_filters(instant, md_data, client)
        self.set_margin(instant,md_data,client)
        md_data["top_accounts"] = sorted(md_data["top_accounts"],key = lambda x: x['x']+x['y'],reverse=True)
        if instant.get("generate_sheet",False): self.generate_marketing_dependency_sheet(instant,md_data)
        self.fmtEmits(instant,md_data,"get_marketing_dependence_data")
        self.disconnectMongoConnection(client)
    
    def mainInterface(self,_,gd):
        print "CALL RECIVED"
        instant = json.loads(gd.data)
        print json.dumps(instant,indent =4)
        #print ("REQUEST TYPE :",instant['request_type'])
        self.request_type[instant['request_type']](instant)
        print "DONE WITH THE JOB"
        return ""

if __name__ == "__main__":
    MARKETING_DEPENDENCY_RECEIVER().gm_worker.work()
    MARKETING_DEPENDENCY_RECEIVER().getMarketingDependenceData({
        'username': 'SANJEEV NAIR',
        'socket_id': 'bV2BSw2Kbxds3PDfAAAC',
        'userId': 397,
        'request_type':'get_marketing_dependence_data',
        'filters': {},
        "Date" : ["2017-04-01","2019-08-01"],
        'email': 'Sanjeev.Nair2@contractor.tatacommunications.com'
    })