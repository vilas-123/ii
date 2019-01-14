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
        return ppt_url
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
                    instant['filePath'] = mongo_data.get('ppt_link','')
                    ppt_url = self.getSelectedTabFileName(str(instant.get("filePath","")),instant.get("selected_tab_list",[]))
                    instant['selected_tab_ppt_link'] = ppt_url
                    instant['tabs_present_in_ppt'] = mongo_data.get("tabs_present",[])
                    instant['timestamp'] = mongo_data.get('generated_timestamp','')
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
