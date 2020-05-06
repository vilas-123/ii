from pymongo import MongoClient,DESCENDING
import traceback
import json
import pandas as pd
from collections import OrderedDict
from gearman import GearmanClient,GearmanWorker
from datetime import datetime
from common.logger import Logger

class RetriveCampaignUsageReport():

    def __init__(self):
        self.logger = Logger.init_logger(self.__class__.__name__)
        self.gm_client = GearmanClient(["localhost:4730"])
        self.read_config()
        if self.config["mongo_security_flag"]:
            self.client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        else:
            self.client = MongoClient()
        self.sfdc_db = self.client["tata_sfdc_data"]
        self.source_db = self.client["tata_company_data"]

    def get_user_id(self,email_ids):
        try:
            sql_data = []
            search_by = {
                "operation" : "get_user_detail_by_email_id",
                "select_query" : 'select id,firstName,emailId from userDb where emailId in (\"' + '\",\"'.join(email_ids) + '\");'
            }
            sql_data = json.loads(self.gm_client.submit_job("get_set_mysql",json.dumps(search_by)).result)
        except Exception:
            print traceback.format_exc()
        return sql_data

    def read_config(self):
        config = {}
        print ("READING CONFIG")
        try:
            config = json.loads(self.gm_client.submit_job("config_reader",json.dumps({"config_name":"web_config"}) ).result)
        except Exception as e:
            print("Error in read_config function", traceback.format_exc())
        self.config = {
            "mongo_security_flag" : config.get("mongo_security_flag",True),
        }

    def get_data(self):
        try:
            filepath = 'Campaign_Builder_Data_' + str(datetime.strftime(datetime.now(),"%d_%m_%Y"))+ '.xlsx'
            writer = pd.ExcelWriter(filepath, engine='xlsxwriter')
            filter_list = ["campaign_builder","campaign_analyzer","account_enrichment"]
            df_list = []
            unique_users = 0
            for sheet_name in filter_list:
                sheet_data = []
                email_list = self.sfdc_db['campaigns_metadata'].distinct("email",{"flow_key":sheet_name})
                sql_data = self.get_user_id(email_list)
                for each_email in email_list:
                    msql_user_data = filter(lambda d: d and d[2] and d[2].lower() == each_email.lower(), sql_data)
                    if msql_user_data:  msql_user_data = msql_user_data[0]
                    total_count = int(self.sfdc_db['campaigns_metadata'].find({"flow_key":sheet_name , "email":each_email}).count())
                    if total_count and each_email.lower() not in ["sanjeev.nair2@contractor.tatacommunications.com"]: unique_users = unique_users + 1
                    if total_count and each_email.lower() not in ["raunaq.bathija@tatacommunications.com","sanjeev.nair2@contractor.tatacommunications.com"]:
                        completed =  int(self.sfdc_db['campaigns_metadata'].find({"flow_key":sheet_name , "email":each_email , "tracking":{"$exists":True}}).count())
                        sorted_data_insert_date = sorted(self.sfdc_db['campaigns_metadata'].distinct("insert_date",{"flow_key":sheet_name , "email":each_email}))
                        user_data = OrderedDict()
                        user_data["User Name"] = msql_user_data[1] if  msql_user_data else ""
                        user_data["User Id"] = msql_user_data[0] if  msql_user_data else ""
                        user_data["Email Id"] = each_email
                        user_data["Total"] = total_count
                        if sheet_name not in ["account_enrichment"]:
                            user_data["Tracking"] = completed
                            user_data["In Progress"] = total_count - completed
                        user_data["Initial Access"] = str(datetime.strftime(sorted_data_insert_date[0],"%d/%m/%Y"))
                        user_data["Last Access"] =str(datetime.strftime(sorted_data_insert_date[-1],"%d/%m/%Y"))
                        sheet_data.append(user_data)
                    else :
                        continue
                        print "No Data : Email ", each_email ," Mysql Data : ", msql_user_data
                    if sheet_data : df_list.append([sheet_name,pd.DataFrame(sheet_data)])
            for name,df in df_list: df.to_excel(writer, sheet_name=name)
            writer.save()
            writer.close
            print "unique_users : ",unique_users

            if True:
                toaddrs_dict = {"to":["Swati.Kumar@contractor.tatacommunications.com","Tandra.Das@contractor.tatacommunications.com"], "cc":["vishwvir@lightinfosys.com","shashank@lightinfosys.com"]}
            else:
                toaddrs_dict = {"to":["vishwvir@lightinfosys.com"], "cc":[""]}
            html_text = """Hi {recipient_name},<br>
            <br>Please find attached excel for Campaign Intelligence Centre usage report.<br><br>
            <b>Statistics:</b>
            <li>Unique users: {unique_users}</li>
            """.format(
                recipient_name=toaddrs_dict['to'][0].split("@")[0].split(".")[0].title(),
                unique_users=unique_users)
            send_dict = {
                "html_txt": html_text,
                "toaddrs_dict": toaddrs_dict,
                "subject": "Campaign Intelligence Centre Usage Report",
                "attachment_dict": {filepath: filepath}
                }
            print "Sending Mail to: ", send_dict["toaddrs_dict"]
            self.gm_client.submit_job('smtp_mailer_worker', json.dumps(send_dict), background=True)
            print "Mail Sent..!!"
            print "DONE WITH THE JOB"
        except Exception as e:
            self.logger.error("Error in main: {0}\n{1}".format(traceback.format_exc(),e))
if __name__ =="__main__":
    obj = RetriveCampaignUsageReport()
    obj.get_data()
