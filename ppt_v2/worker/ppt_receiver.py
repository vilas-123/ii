import json
from gearman import GearmanClient , GearmanWorker
import traceback
import re
import base64
import os,time
import subprocess
import shlex
from common.mongo_get_store import MongoGetStore

import pymongo
class PptReceiver(object):

    def __init__(self):
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.ppt_path = "/docs/All/"
        self.selected_tab_ppt_path = '/docs/selected_tab_ppt/'
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("tata_ppt",self.main)
        self.mongo_obj = MongoGetStore()
        self.ppt_tab_mapping= {'Overview':'overview',
                                'ICT Expense':'ict',
                                'News':'recent_development',
                                'Total Revenue':'finance',
                                'SWOT Analysis':'swot',
                                'Strategy':'strategy',     #changes strategy spelling
                                'Sharepoint Assets':'sharepoint',
                                'Geographical Presence':'geographic',
                                'Geographic Presence' : 'geographic'}

    def cleanCompanyId(self, company_id):
        try:
            company_id = company_id.replace("/","@FORWARD@")
        except Exception:
            print ("ERROR in cleanCompanyId", traceback.format_exc())
        return company_id

    def getpptName(self,company_name):
        pptName = re.sub(r'[^A-Za-z0-9 ]',r'_',company_name)
        pptName = pptName.strip("_").replace(" ", "_") +"_"+""+str(int(time.time()))
        return pptName

    def getCompanyName(self, company_id):
        original_item = ""
        try:
            decoded_comp = base64.b64decode(company_id)
            original_item = decoded_comp.split("_")[0]
        except:
            pass
        return original_item

    def getPptFromMongo(self,company_id):
        document= {}
        try:
            client = pymongo.MongoClient()
            if self.config["mongo_security_flag"] :
                client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
            source_collection = client.tata_company_data.ppt_company_list
            documents = list(source_collection.find({"company_id" : company_id},{"_id" : 0.0}).sort("generated_timestamp",pymongo.DESCENDING))
            client.close()
            if documents: document = documents[0]
        except Exception as e:
            print ("ERROR in getting saved ppt details from mongo : \n", traceback.format_exc())
        return document

    def checkMongo(self,company_id,mod_company_id):
        ppt_url = ''
        mongo_ppt_exist_flag = False
        exists_in_folder = False
        ppt_doc = self.getPptFromMongo(company_id)
        ppt_url = ppt_doc.get('ppt_link','')
        present_in_folder = ppt_doc.get('exists',False)
        generated_timestamp =  ppt_doc.get('generated_timestamp','')
        tabs_present_in_ppt = ppt_doc.get("tabs_present",[])
        if ppt_url : mongo_ppt_exist_flag = True
        if present_in_folder :
            exists_in_folder = True
        else:
            ppt_url = ''
        return mongo_ppt_exist_flag,ppt_url,exists_in_folder,generated_timestamp,tabs_present_in_ppt

    def savePDF(self, ppt_path):
        try:
            if ppt_path.startswith("/doc"):
                ppt_path = "web" + ppt_path
            if os.path.exists(ppt_path):
                subprocess.check_output(shlex.split('/usr/bin/unoconv ' + ppt_path))
                print ("ppt converted into pdf and saved successfully")
        except Exception as e:
            print ("Error in savePDF:\n", traceback.format_exc())

    def getSelectedTabFileName(self,file_path,selected_tab_list):
        ppt_url=''
        if file_path and selected_tab_list:
            dirlist={'overview':'company_overview',
                    'finance':'financial_overview',
                    'swot':'swot_analysis',
                    'strategy':'strategy',
                    'ict':'ict',
                    'development':'recent_developments',
                    'sharepoint':'sharepoint',
                    'geographical_presence':'geographical_presence',
                    # 'people':'key_people',
                    # 'vendor':'vendor_landscape',
                    # 'client_relations':'client_relations',
                    # 'crisil':'research',
                    # 'heatMap' : 'heatmap'
                    }
            #key_in_order = ['company_overview','financial_overview','swot_analysis','strategy','ict','key_people','recent_developments','vendor_landscape','client_relations','research','heatmap','sharepoint','geographical_presence']
            key_in_order = ['company_overview','financial_overview','swot_analysis','strategy','ict','recent_developments','sharepoint','geographical_presence']

            if file_path and len(selected_tab_list) in range(1,8):
                f = ('_').join(sorted([str(key_in_order.index(i)) for i in [dirlist.get(i,"") for i in selected_tab_list if dirlist.get(i,"")]]))
                splited_file_path = file_path.split('/')
                file_name = splited_file_path[-1].split('.')
                if len(file_name)>1:
                    new_file_name = "/"+file_name[0]+'_'+f+'.'+file_name[1]
                    ppt_url = ('/').join(splited_file_path[3:-1])+new_file_name
                    #ppt_url = ppt_url.replace('/All/','/selected_tab_ppt/')

        return ppt_url

    # def main(self, gjob, gdata):
    #     try:
    #         print "Call received"
    #         data_dict = json.loads(gdata.data)
    #         exists_in_folder,mongo_ppt_exist_flag = False,False
    #         ppt_url,ppt_name,generated_timestamp = '','',''
    #         tabs_present_in_ppt = []
    #         socket_id = data_dict.get("socket_id",'')
    #         selected_tab_flag = data_dict.get("selected_tab_flag",False)
    #         if selected_tab_flag : data_dict['tab_label']='selected_tab_flag'
    #         label  = data_dict.get('tab_label','UI')
    #         print ("CALL For",data_dict.get('tab_label','UI'))
    #         company_dict = data_dict.get("company_data",[])
    #         account_id = data_dict.get("accountId","")
    #         selected_tab_list = data_dict.get("selectedTab",[])
    #         if selected_tab_list:
    #             data_dict["selected_tab_list"] =[self.ppt_tab_mapping[key] for key in selected_tab_list]
    #         if not company_dict:
    #             company_dict = self.mongo_obj.get_company_dict(account_id)
    #             if company_dict:
    #                 company_dict = [company_dict]
    #                 data_dict['company_data'] = company_dict   
    #         if company_dict:
    #             company_id = company_dict[0]["id"]
    #             company_name = company_dict[0]["company_name"]
    #             ppt_name = self.getpptName(company_name)
    #             if company_id:
    #                 mod_company_id = self.cleanCompanyId(company_id)
    #                 company_name = self.getCompanyName(company_id)
    #                 data_dict['company_data'][0]["company_name"] = company_name
    #                 mongo_ppt_exist_flag,ppt_url,exists_in_folder,generated_timestamp,tabs_present_in_ppt = self.checkMongo(company_id,mod_company_id)
    # 
    #         if not data_dict.get('filePath',''):
    #             data_dict['mongo_ppt_exist_flag'] = mongo_ppt_exist_flag
    #             data_dict['exists_in_folder'] = exists_in_folder
    #             data_dict['company_data'][0]['mod_company_id'] = mod_company_id
    #             data_dict['generated_timestamp'] = generated_timestamp
    #             data_dict['link'] = ppt_url
    #             data_dict['ppt_name'] = ppt_name
    #             data_dict['tabs_present_in_ppt'] = tabs_present_in_ppt
    # 
    #             self.gm_client.submit_job("tata_ppt_accumulator", json.dumps(data_dict), background= True)
    #             print (":::-----CALL TO ACCUMULATOR------::::")
    # 
    #         else:
    #             ppt_url = self.getSelectedTabFileName(str(data_dict.get("filePath","")),data_dict.get("selected_tab_list",[]))
    #             data_dict['selected_tab_ppt_link'] = ppt_url
    #             print (":::-----CALL TO SELECTION TAB PPT------::::")
    #             self.gm_client.submit_job("selected_tab_ppt",json.dumps(data_dict),background = True)
    #     except Exception as e:
    #         print ("Exception in PPT receiver", e )
    #     return json.dumps({})
    
    def main(self, gjob, gdata):
        try:
            instant = json.loads(gdata.data)
            instant['tab_label'] = instant.get('tab_label','UI')
            if "req_obj_kable" in instant: del instant["req_obj_kable"]
            if "req_obj_iv" in instant: del instant["req_obj_iv"]
            if "req_obj_discover" in instant: del instant["req_obj_discover"]
            if "req_obj_agent3" in instant: del instant["req_obj_agent3"]
            if instant.get("selectedTab",[]):
                instant["selected_tab_list"] =[self.ppt_tab_mapping[key] for key in instant.get("selectedTab",[])]
            if not instant.get("company_data",[]) and instant.get("accountId",""):
                instant['company_data'] = [self.mongo_obj.get_company_dict(instant["accountId"])]
            print instant['company_data'][0]["company_name"]," : received from :", instant['tab_label']
            if instant.get("company_data",[]):
                company_id = instant['company_data'][0]["id"]
                mod_company_id = self.cleanCompanyId(company_id)
                company_name = instant['company_data'][0]["company_name"]
                ppt_name = self.getpptName(company_name)
                try:
                    mongo_data = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                        "operation":"getPptFromMongo",
                        "company_id" : company_id
                        }),background = False).result)
                except Exception:
                    mongo_data = {}
                    print traceback.format_exc()
                if not instant.get('filePath',''):
                    instant['company_data'][0]['mod_company_id'] = mod_company_id
                    instant['ppt_name'] = ppt_name
                    instant['mongo_ppt_exist_flag'] = True if mongo_data.get('ppt_link','') else False
                    instant['exists_in_folder'] = mongo_data.get('exists',False)
                    instant['generated_timestamp'] = mongo_data.get('generated_timestamp','')
                    instant['link'] = mongo_data.get('ppt_link','')
                    instant['tabs_present_in_ppt'] = mongo_data.get("tabs_present",[])
                    print (":::-----CALL TO ACCUMULATOR------::::")
                    self.gm_client.submit_job("tata_ppt_accumulator", json.dumps(instant), background= True)
                else:
                    ppt_url = self.getSelectedTabFileName(str(instant.get("filePath","")),instant.get("selected_tab_list",[]))
                    instant['selected_tab_ppt_link'] = ppt_url
                    print (":::-----CALL TO SELECTION TAB PPT------::::")
                    self.gm_client.submit_job("selected_tab_ppt",json.dumps(instant),background = True)
            else:
                print "skipped"
        except Exception as e:
            print ("Exception in PPT receiver", e )
        return json.dumps({})

if __name__ == '__main__':
    print("Waiting for request...")
    PptReceiver().gm_worker.work()
