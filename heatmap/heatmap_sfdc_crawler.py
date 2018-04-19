import gearman
import json
from copy import deepcopy
import traceback
import MySQLdb
from common.heatmap_mongo import HeatmapMongo

class HeatmapSfdcCrawler():
    def __init__(self):
        print("HEATMAP SFDC Listining.............!!!")
        with open("./web/config.json", "r") as filename:
            self.config = json.load(filename)
        with open("./heatmap/user.json", "r") as emailidfile:
            self.emails = json.load(emailidfile)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.db = MySQLdb.connect("localhost", "root", str(self.config["mysql_password"]), "tataDb", charset='utf8', use_unicode=True)
        self.db.ping(True)
        self.cursor = self.db.cursor()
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
        print "call received.."
        try:
            data_dict = json.loads(gdata.data)
            print "user_id : ",  data_dict.get("user_id", "no")
            user_id = data_dict.get('user_id', 1)
            company_data = data_dict.get('company_data',[])
            data_dict.update({"sfdc_flag":False})
            if company_data:
                company_data = company_data[0]
            site_link = company_data.get('site_link',{})
            sfdc = site_link.get('sfdc',{})
            sfdc_name = sfdc.get('sfdc_name','')
            print sfdc_name
            quest_name = sfdc.get("quest_sfdc_names","")
            account_name = sfdc.get("account_name", "")
            customer_name = sfdc.get("customer_names","")

            channel = data_dict["channel"]
            sfdc_data = []
            sql_list = []
            sfdc_deals_data = {}

            access_flag = self.checkAcces(user_id)
            if access_flag or channel in ["SFB", "sfb_online"]:
                sfdc_data= self.heatmap_mongo.companySfdcAccountDataByKey([sfdc_name ,quest_name, account_name, customer_name])
                sfdc_data = self.findLatest(sfdc_data)
                if sfdc_data:
                    sfdc_deals_data= self.heatmap_mongo.companySfdcDealsDataByKey(sfdc_data["Id"])
                sfdc_deals_data.update(sfdc_data)
            data_dict.update({"data":[sfdc_deals_data],"crawler_type" : "heatmap","crawler_name" : "heatmap_sfdc"})
            if not data_dict["data"] or not data_dict["data"][0].get("Contacts",{}):
                data_dict["dependent_sources"] = ["key_people"]
            if channel in ["SFB","sfb_online"]:
                data_dict["dependent_sources"] = ["key_people"]
                self.callDepedentWorker("people",data_dict)
            self.gm_client.submit_job("tata_heatmap_accumulator", json.dumps(data_dict), background= True)
            print "SFDC Data sent to accumulator.............!!!"
        except Exception as e:
            print "Errorn in main:\n",traceback.format_exc(),e
        return json.dumps({})

    def checkAcces(self, user_id):
        access_flag = False
        sql_list = []
        try:
            if user_id:
                fetch_query = "select emailId from userDb where id= "+str(user_id)
                self.cursor.execute(fetch_query)
                sql_results = self.cursor.fetchall()
                self.db.commit()
                if sql_results:
                    sql_list = [each[0].lower() for each in sql_results if each[0]]
                if any(map(lambda x:x.lower() in sql_list, self.emails)):
                    access_flag = True
        except Exception as e:
            print "Error in checkAcces:\n", traceback.format_exc(),e
        print str(user_id), access_flag
        #if user_id in [1,2,3,4]: access_flag = True
        return access_flag


    def callDepedentWorker(self,tab_name,data_dict):
        data_to_send = deepcopy(data_dict)
        delete_keys = ['crawler_type','sfdc_flag','crawler_name','data','ppt_flag']
        for key in delete_keys:
            if key in data_to_send:
                del data_to_send[key]
        data_to_send['classifier'] = tab_name
        self.gm_client.submit_job("tata_people", json.dumps(data_to_send), background = True)
        print "calling {} worker".format(tab_name)

    def data_from_ui(self, gjob, gdata):
        try:
            sfdc_flag = False
            data_dict = json.loads(gdata.data)
            company_id = data_dict.get("company_id","")
            AccountId = data_dict.get("ID", "")
            query = data_dict.get("selected_val", "")
            channel = data_dict.get("channel","")
            # query = 'Closed Dropped'

            sfdc_deals_data= self.heatmap_mongo.companySfdcDealsDataByKey(AccountId)
            if 'sfdc_analysis' in sfdc_deals_data:
                sfdc_flag = True
                for each_key in sfdc_deals_data['sfdc_analysis'].keys():
                    if each_key.replace("\s+"," ") in [query, "id"]: continue
                    else:
                        sfdc_deals_data['sfdc_analysis'][each_key] = {}
                print "data to send:: \n",sfdc_deals_data
                sfdc_deals_doc = sfdc_deals_data['sfdc_analysis'].get(query, {})
                # print "data for filter", {query:sfdc_deals_data}
                data_dict.update({"data":sfdc_deals_data,"crawler_type" : "heatmap","crawler_name" : "heatmap_sfdc", "sfdc_flag":sfdc_flag, "company_id":company_id, "channel":channel})
                self.gm_client.submit_job(str(self.worker_names["heatmap_sender"]), json.dumps(data_dict), background= True)

        except Exception as e:
            print traceback.format_exc()
        return json.dumps({})

if __name__ == "__main__" :
    HeatmapSfdcCrawler().gm_worker.work()
