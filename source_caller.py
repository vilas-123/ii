import requests
import json
import pdb
import sys
import gearman
from copy import deepcopy
from overview.overview_info import OverviewScrapper
from swot.swot_analysis import SWOTScrapper
from overview.wiki_infobox import WikiSummary
from preprocess.summarization_gensim import Summarize
from common.mongo_get_store import MongoGetStore
import pickle
from socketIO_client import SocketIO
import time
import threading
from time import sleep
import traceback
reload(sys)
sys.setdefaultencoding('utf-8')

socketIO = SocketIO('localhost', 8054, transports=['websocket'])


class SocketConnection(object):
    def connect(self):
        socketIO.emit('authenticate', {'token': 'bot'})

    def disconnect(self):
        socketIO.disconnect()
        
class OverviewSWOTCaller():
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        # with open("./web/ui_config.json") as ui_file:
        #     self.ui_config = json.load(ui_file)
        self.overview_obj = OverviewScrapper()
        self.swot_obj = SWOTScrapper()
        self.wiki_object = WikiSummary()
        self.mongo_obj = MongoGetStore()
        self.summary_dict = {}
        self.thread_dict = { "kable": {}, "iv" : {}, "wiki" : {}}
        self.summarize_obj = Summarize()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["overview_swot"]), self.getOverviewSWOT )
        
    
    def kableThread(self, req_obj_kable, summary_link, socket_id, company_dict, mongo_result, data_dict, req_obj_dict):
        summary_response = {}
        if not mongo_result[self.config["geographic_collection"]] or not mongo_result[self.config["recent_development_collection"]] or not self.config["overview_collection"]:
            req_obj_kable = pickle.loads(req_obj_kable)
    
            if summary_link:
                summary_response = req_obj_kable.get(summary_link).json()
            self.summary_dict = summary_response

        data_to_send = { "summary_response" : summary_response, "socket_id" : socket_id, "company_dict" : company_dict, "mongo_result" : mongo_result, "data_dict": data_dict, "req_obj_dict" : req_obj_dict}
        self.gm_client.submit_job(str(self.worker_names["recent_development"]), json.dumps(data_to_send), background= True)
        self.gm_client.submit_job(str(self.worker_names["geographic"]), json.dumps(data_to_send), background= True)

        if not mongo_result[self.config["overview_collection"]]:
            self.thread_dict["kable"] = self.overview_obj.scrapOverviewKable(summary_response)


    def ivThread(self, req_obj_iv, company_dict):
        # print "\ninside ivThread"
        self.thread_dict["iv"] = self.overview_obj.getOverview(pickle.loads(req_obj_iv), company_dict)


    def wikiThread(self, company, comp_url, over_json):
        # print "\ninside wikiThread"
        self.thread_dict["wiki"], over_json = self.wiki_object.update_main_json(company, comp_url, over_json, self.wiki_object.wikiLogin())


    def getOverviewSWOT(self, gjob, gdata):
        try:
            self.thread_dict = {}
            self.summary_dict = {}
            data_dict =  json.loads(gdata.data)
            req_obj_iv =  data_dict["req_obj_iv"]
            req_obj_kable = data_dict["req_obj_kable"]
            company_dict = data_dict["company_data"]
            channel = data_dict["channel"]
            timestamp = data_dict["timestamp"]
            req_obj_dict = {
                        "req_obj_kable" : data_dict["req_obj_kable"],
                        "req_obj_iv" : data_dict["req_obj_iv"],
                        "req_obj_discover" : data_dict["req_obj_discover"],
                        "timestamp" : data_dict["timestamp"],
                        "channel" : data_dict["channel"]
                }
            socket_id = data_dict["socket_id"]
            company = ""
            mongo_compnay_name = ""
            comp_url = ""
            node_name = ""
            summary_link = ""
            over_db = False
            
            if len(company_dict) >= 0:
                if "search_term" in company_dict[0]: company = company_dict[0]["search_term"]
                if "stripped_name" in company_dict[0]: mongo_compnay_name = company_dict[0]["stripped_name"]
                if "stripped_url" in company_dict[0]: comp_url = company_dict[0]["stripped_url"]
                     
            for cdict in company_dict:
                if "site_link" in cdict and "kable" in cdict["site_link"]:  node_name = cdict["site_link"]["kable"]
            
            if node_name:
                summary_link = "http://intelligence.kable.co.uk/ict-client-prospector/Summary?Id="+ str(node_name)

            mongo_result = self.getDataFromMongo(mongo_compnay_name)

            if not mongo_result[self.config["overview_collection"]]:
                print "\n\t\tThreads called for extractiion overview data from sources."
                t1 = threading.Thread(target=self.kableThread, args=(req_obj_kable, summary_link, socket_id, company_dict, mongo_result, data_dict, req_obj_dict, ))
                t2 = threading.Thread(target=self.ivThread, args=(pickle.dumps(req_obj_iv), company_dict,))
                t3 = threading.Thread(target=self.wikiThread, args=(company, comp_url, {},))
                t1.daemon = True
                t2.daemon = True
                t3.daemon = True
                t1.start()
                t2.start()
                t3.start()
                t1.join()
                t2.join()
                t3.join()

                if not self.thread_dict["kable"] :  self.thread_dict["kable"] = {}
                if not self.thread_dict["iv"] :  self.thread_dict["iv"] = {}
                if not self.thread_dict["wiki"] :  self.thread_dict["wiki"] = {}

                kable_iv_merged = self.overview_obj.addData(self.thread_dict["kable"], self.thread_dict["iv"])
                final_merged = self.wiki_object.wikiMerger(self.thread_dict["wiki"], kable_iv_merged)
            else:
                final_merged = mongo_result[self.config["overview_collection"]]
                over_db = True
                self.kableThread(req_obj_kable, summary_link, socket_id, company_dict, mongo_result, data_dict, req_obj_dict)
            empty_data = True
            if "overview" in final_merged and (final_merged["overview"] and any(value  for value in final_merged["overview"].values())):
                empty_data = False
                if "description" in final_merged["overview"] and final_merged["overview"]["description"]:
                    final_merged["overview"]["description"] = final_merged["overview"]["description"].replace('"', '&quot;')
                    final_merged["overview"]["summarized_description"] = self.summarize_obj.run(final_merged["overview"]["description"])
                    
                    
            overviewToPpt = deepcopy(final_merged)
            if empty_data:
                overviewToPpt = {}
            data_for_ppt = {
                        "data" : overviewToPpt,
                        "ppt_name" : data_dict["timestamp"],
                        "tab_label" : "overview",
                        "channel" : data_dict["channel"],
                        "socket_id" : data_dict["socket_id"],
                        "req_obj_kable" : data_dict["req_obj_kable"],
                        "req_obj_iv" : data_dict["req_obj_iv"],
                        "req_obj_discover" : data_dict["req_obj_discover"]
                        }
            self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
            
            if "overview" in final_merged and (final_merged["overview"] and any(value  for value in final_merged["overview"].values())):
                if data_dict["channel"] in ["SFB"] and "classifier" in data_dict and data_dict["classifier"] in ["overview"]:
                    return json.dumps(final_merged)
                elif data_dict["channel"] not in ["SFB"]:
                    socketIO.emit('tata_overview', {'overview_data': final_merged, "sId" : socket_id})

                if not over_db:
                    self.mongo_obj.storeCompanyData({ "collection_name" : self.config["overview_collection"], "company_name" : mongo_compnay_name, "company_data" : final_merged})
            elif data_dict["channel"] in ["SFB"] and "classifier" in data_dict and data_dict["classifier"] in ["overview"]:
                return json.dumps(final_merged)

            swot_json = self.sendSWOT(mongo_result, socket_id, mongo_compnay_name, data_dict, req_obj_dict)
            if data_dict["channel"] in ["SFB"] and "classifier" in data_dict and data_dict["classifier"] in ["swot"]:
                return json.dumps(swot_json)

        except:
            print traceback.format_exc()
        return json.dumps({})
    
    
    def sendSWOT(self, mongo_result, socket_id, mongo_compnay_name, data_dict, req_obj_dict):
        swot_json = {}
        swot_db = False
        if not mongo_result[self.config["swot_collection"]]:
            print "\n\t\t Function called for extractiion swot data from sources."
            swot_json = self.swot_obj.scrapSWOTKable(self.summary_dict)
        else:
            swot_db = True
            swot_json = mongo_result[self.config["swot_collection"]]

        data_for_ppt = {
                "data" : swot_json,
                "ppt_name" : req_obj_dict["timestamp"],
                "tab_label" : "swot",
                "channel" : req_obj_dict["channel"],
                "socket_id" : socket_id,
                "req_obj_kable" : req_obj_dict["req_obj_kable"],
                "req_obj_iv" : req_obj_dict["req_obj_iv"],
                "req_obj_discover" : req_obj_dict["req_obj_discover"]
                }
        self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
            
        if not all(len(value)==0 for value in swot_json["swot"].values()):
            if data_dict["channel"] not in ["SFB"]:
                socketIO.emit('tata_swot', {'swot_data': swot_json, "sId" : socket_id})
            if not swot_db:
                self.mongo_obj.storeCompanyData({ "collection_name" : self.config["swot_collection"], "company_name" : mongo_compnay_name, "company_data" : swot_json})
        return swot_json

        
    def getDataFromMongo(self, company_name):
        collection_list = [ self.config["overview_collection"], self.config["swot_collection"], self.config["geographic_collection"], self.config["recent_development_collection"]]
        data_from_mongo = {}
        for collection in collection_list:
            req_obj = { "collection_name" : str(collection), "company_name" : str(company_name)}
            data_from_mongo[str(collection)] = self.mongo_obj.getCompanyData(req_obj)

        return data_from_mongo

if __name__ == '__main__':
    print "waiting for request:\n"
    # OverviewSWOTCaller().getDataFromMongo("oracle")
    # OverviewSWOTCaller().gm_worker.work()
    # try:
        # SocketConnection().connect()
    OverviewSWOTCaller().gm_worker.work()   
    # except:
        # pass
        # SocketConnection().disconnect()
            
            
    