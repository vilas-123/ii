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
        self.summary_dict = {}
        self.thread_dict = { "kable": {}, "iv" : {}, "wiki" : {}}
        self.summarize_obj = Summarize()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["overview_swot"]), self.getOverviewSWOT )
        
    
    def kableThread(self, req_obj_kable, summary_link, socket_id, company_dict):
        # print "\ninside kableThread"
        summary_response = {}
        req_obj_kable = pickle.loads(req_obj_kable)

        if summary_link:
            summary_response = req_obj_kable.get(summary_link).json()
        self.summary_dict = summary_response
        print json.dumps(summary_response, indent = 4)
        data_to_send = { "summary_response" : summary_response, "socket_id" : socket_id, "company_dict" : company_dict}
        self.gm_client.submit_job(str(self.worker_names["recent_development"]), json.dumps(data_to_send), background= True)
        self.gm_client.submit_job(str(self.worker_names["geographic"]), json.dumps(data_to_send), background= True)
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
            print "called getOverviewSWOT"
            data_dict =  json.loads(gdata.data)
            req_obj_iv =  data_dict["req_obj_iv"]
            req_obj_kable = data_dict["req_obj_kable"]
            company_dict = data_dict["company_data"]
            socket_id = data_dict["socket_id"]

            company = ""
            comp_url = ""
            node_name = ""
            summary_link = ""
    
            if len(company_dict) >= 0:
                if "search_term" in company_dict[0]: company = company_dict[0]["search_term"]
                if "stripped_url" in company_dict[0]: comp_url = company_dict[0]["stripped_url"]
    
            for cdict in company_dict:
                if "site_link" in cdict and "kable" in cdict["site_link"]:  node_name = cdict["site_link"]["kable"]
            
            if node_name:
                summary_link = "http://intelligence.kable.co.uk/ict-client-prospector/Summary?Id="+ str(node_name)
                print "summary_link ", summary_link
                # summary_response = req_obj_kable.get(summary_link).json()
            
            t1 = threading.Thread(target=self.kableThread, args=(req_obj_kable, summary_link, socket_id, company_dict, ))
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
            # print json.dumps(self.thread_dict, indent = 4)
            kable_iv_merged = self.overview_obj.addData(self.thread_dict["kable"], self.thread_dict["iv"])
            final_merged = self.wiki_object.wikiMerger(self.thread_dict["wiki"], kable_iv_merged)
            
            if "overview" in final_merged and (final_merged["overview"] and any(value  for value in final_merged["overview"].values())):
                if "description" in final_merged["overview"] and final_merged["overview"]["description"]:
                    final_merged["overview"]["description"] = final_merged["overview"]["description"].replace('"', '&quot;')
                    final_merged["overview"]["summarized_description"] = self.summarize_obj.run(final_merged["overview"]["description"])
                socketIO.emit('tata_overview', {'overview_data': final_merged, "sId" : socket_id})

            swot_json = self.swot_obj.scrapSWOTKable(self.summary_dict)
            if not all(len(value)==0  for value in swot_json["swot"].values()):
                print "Swot emit called"
                socketIO.emit('tata_swot', {'swot_data': swot_json, "sId" : socket_id})
        except:
            print traceback.format_exc()
        return json.dumps({})

if __name__ == '__main__':
    print "waiting for request:\n"
    # OverviewSWOTCaller().gm_worker.work()
    # try:
        # SocketConnection().connect()
    OverviewSWOTCaller().gm_worker.work()
    # except:
        # pass
        # SocketConnection().disconnect()
            
            
    