import json
import sys
import gearman
import time
import traceback
import re
import os
import MySQLdb
from copy import deepcopy
from common.heatmap_mongo import HeatmapMongo
from socketIO_client import SocketIO
reload(sys)
sys.setdefaultencoding('utf-8')
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

class ClientRelation(object):
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        with open("./heatmap/user.json", "r") as emailidfile:
            self.emails = json.load(emailidfile)

        self.companies_dict = self.getCompaniesJSON()
        self.get_key_list = ["annual_revenue_converted", "vpn", "ucc_sip_t", "ethernet", "ill",
                             "ipl_lease", "colo_ind", "idc_hosting", "colo_intl", "international_ip",
                             "vs_ipt", "uni_conf", "npl_lease", "mss", "ghcc",
                             "iru", "video_connect", "inmarsat", "izo_private", "saas",
                             "mobile_new","cdn", "voice_serv_esa_gr", "o_m", "mobile_core",
                             "broadcasting_solution", "media_mgmt", "cam"
                             ]
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["client_relation"]), self.getClientRelationData )
        self.db = MySQLdb.connect("localhost", "root", str(self.config["mysql_password"]), "tataDb", charset='utf8', use_unicode=True)
        self.db.ping(True)
        self.cursor = self.db.cursor()
        self.heatmap_mongo = HeatmapMongo()

    def getCompaniesJSON(self):
        companies_list_data = []
        companies_dict = {}
        try:
            if "companies_list.json" in os.listdir("./"):
                with open("companies_list.json", "r") as comp:
                    companies_list_data = json.load(comp)

            for company in companies_list_data:
                companies_dict[company["account_name"]] = company
        except:
            print "Exception in getCompaniesJSON: ", traceback.format_exc()

        return companies_dict

    # def checkAcces(self, user_id):
    #     access_flag = False
    #     sql_list = []
    #     try:
    #         if user_id:
    #             fetch_query = "select emailId from userDb where id= "+str(user_id)
    #             self.cursor.execute(fetch_query)
    #             sql_results = self.cursor.fetchall()
    #             self.db.commit()
    #             if sql_results:
    #                 sql_list = [each[0].lower() for each in sql_results if each[0]]
    #             if any(map(lambda x:x.lower() in sql_list, self.emails)):
    #                 access_flag = True
    #     except Exception as e:
    #         print "Error in checkAcces:\n", traceback.format_exc(),e
    #     print str(user_id), access_flag
    #     #if user_id in [1,2,3,4]: access_flag = True
    #     return access_flag
    #
    # def findLatest(self, sfdc_list):
    #     sfdc_data_dict = {}
    #     if sfdc_list:
    #         sfdc_data_dict = sfdc_list[0]
    #     for each in sfdc_list:
    #         if each['LastActivityDate'] > sfdc_data_dict['LastActivityDate']:
    #             sfdc_data_dict = each
    #     return sfdc_data_dict


    def getClientRelationData(self, gjob, gdata):
        try:

            data_dict =  json.loads(gdata.data)
            socket_id = data_dict["socket_id"]
            company_dict = data_dict["company_data"]
            ppt_found_flag = data_dict.get("ppt_found", False)
            user_id = data_dict.get('user_id', 1)
            feedback_flag = data_dict.get("feedback_flag", False)
            if feedback_flag: ppt_found_flag = False
            update_flag  = False
            company_name = ""
            data_changed = []
            company_id = ""
            channel = data_dict["channel"]
            site_link = {}
            if company_dict:
                site_link = company_dict[0].get('site_link',{})
            sfdc = site_link.get('sfdc',{})
            sfdc_name = sfdc.get('sfdc_name','')
            quest_name = sfdc.get("quest_sfdc_names","")
            account_name = sfdc.get("account_name", "")
            customer_name = sfdc.get("customer_names","")
            sfdc_data = []
            excel_data = []
            revenue_dist = {}
            

            client_relation_dict = {}
            if len(company_dict) >= 0:
                if "stripped_name" in company_dict[0]: company_name  = company_dict[0]["stripped_name"]
            if company_dict:
                company_name = company_dict[0]["company_name"]
                company_id = company_dict[0]["id"]

            if company_name in self.companies_dict:
                company_account = deepcopy(self.companies_dict[company_name])

                for key in self.get_key_list:
                    if key in company_account and company_account[key] not in ["", "-"]:
                        if key in ["annual_revenue_converted"]:
                            company_account[key] = str(company_account[key]) + " USD"
                        client_relation_dict[key] = company_account[key]
                        # data_changed = [True]
            # if not client_relation_dict:
            #     excel_data = self.heatmap_mongo.companyExcelDataByKey(customer_names = customer_name.title())
            #     if excel_data:
            #         excel_data = excel_data[0]
            #         revenue_dist = excel_data.get("revenue_dist",{})
            #         for key, val in revenue_dist.items():
            #             revenue_dist[key] = round(float(val), 7)                   # need to look
            #
            #     access_flag = self.checkAcces(user_id)
            #     if access_flag or channel in ["SFB", "sfb_online"]:
            #         sfdc_data= self.heatmap_mongo.companySfdcAccountDataByKey([sfdc_name ,quest_name, account_name, customer_name])
            #         sfdc_data = self.findLatest(sfdc_data)
            #         if sfdc_data:
            #             client_relation_dict = self.heatmap_mongo.companySfdcDealsDataByKey(sfdc_data["Id"])
            #             client_relation_dict["revenue_dist"] = revenue_dist

            if any(data_changed) : update_flag  = True
            if not ppt_found_flag :
                data_for_ppt = {
                            "data" : client_relation_dict,
                            "company_data": company_dict,
                            "ppt_name" : data_dict["timestamp"],
                            "tab_label" : "client_relation",
                            "channel" : data_dict["channel"],
                            "socket_id" : data_dict["socket_id"],
                            "req_obj_kable" : data_dict["req_obj_kable"],
                            "req_obj_iv" : data_dict["req_obj_iv"],
                            "req_obj_discover" : data_dict["req_obj_discover"],
                            "feedback_flag": feedback_flag,
                            "update_flag": update_flag,
                            "query_details": data_dict.get("query_details",{})
                            }
                self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
                print "call to ppt worker sent ..."
            # print "client_relation_dict",client_relation_dict
            data_status = False
            if any( val  for k, val in client_relation_dict.iteritems()):
                data_status = True
                if data_dict["channel"] in ["SFB"]:
                    if client_relation_dict: client_relation_dict["company_id"] = company_id
                    # return json.dumps(client_relation_dict)
                else:
                    if client_relation_dict: client_relation_dict["company_id"] = company_id
                    socketIO.emit('tata_client_relation_socket', {'client_relation_data': client_relation_dict, "sId" : socket_id})
            elif data_dict["channel"] not in ["SFB"]:
                socketIO.emit('tata_client_relation_socket', {'client_relation_data': {}, "sId" : socket_id})
            else:
                if client_relation_dict: client_relation_dict["company_id"] = company_id
                # return json.dumps(client_relation_dict)
            
            if company_id and data_dict["channel"]=='ui' :
                # coverage_channel = 'ui'
                # if data_dict.get('company_coverage',False) : coverage_channel='coverage'
                # if data_dict.get('query','') : self.gm_client.submit_job('tata_coverage_mongo_operations', json.dumps({'query':data_dict.get('query',''),'company_id': company_id,'company_name':company_name,'tab':'client_relation','data_status': data_status,'channel' : coverage_channel}), background= True)

                coverage_data = {'query':data_dict.get('query',''),'company_id': company_id,'company_name':company_name,'tab':'client_relation','data_status': data_status,'channel' : 'ui'}
                if data_dict.get('company_coverage',False) :
                    coverage_data['channel'] ='coverage'
                    coverage_data['source_file_name'] = data_dict.get("source_file_name","")
                self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True)
        except:
            print "Error in getClientRelationData ", traceback.format_exc()
        # if client_relation_dict: client_relation_dict["company_id"] = company_id
        # print json.dumps(client_relation_dict, indent = 3)
        return json.dumps(client_relation_dict)

if __name__ == '__main__':
    print "waiting for request:\n"
    cobj = ClientRelation()
    cobj.getCompaniesJSON()
    cobj.gm_worker.work()
