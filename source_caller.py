import requests
import json
import pdb
import sys
import gearman
from copy import deepcopy
from overview.overview_info import OverviewScrapper
from swot.swot_analysis import SWOTScrapper
from overview.wiki_infobox import WikiSummary
import pickle
from socketIO_client import SocketIO
import time
from worker import Runner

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
        with open("./web/ui_config.json") as ui_file:
            self.ui_config = json.load(ui_file)
        self.overview_obj = OverviewScrapper()
        self.swot_obj = SWOTScrapper()
        self.wiki_object = WikiSummary()
        self.runner_obj =  Runner()
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["overview_swot"]), self.getOverviewSWOT )

    def getOverviewSWOT(self, gjob, gdata):
        print "called getOverviewSWOT"
        data_dict =  json.loads(gdata.data)
        req_obj_iv =  data_dict["req_obj_iv"]
        req_obj_kable = pickle.loads(data_dict["req_obj_kable"])
        company_dict = data_dict["company_data"]
        print "company_dict", company_dict
        # company_dict = """ [
        #                         {
        #                             "city":"hamilton",
        #                             "company_url":"genpact.com",
        #                             "country":"bermuda",
        #                             "pid":"476",
        #                             "site_link":{
        #                                     "kable":"genpact_limited",
        #                                     "iv":"https://my.insideview.com/iv/companyinfo.do?methodToCall=overview&id=597302&searchString=genpact&searchIndex=0&pageIndex=0"
        #                                 },
        #                             "stripped_name":"genpact",
        #                             "stripped_url":"genpact.com",
        #                             "company_name":"genpact limited",
        #                             "address":"canon's court, 22 victoria street,hamilton,bermuda",
        #                             "result_page":1,
        #                             "ticker":"g, g.nyse, g:nyse, nyse.g, nyse:g",
        #                             "id":0
        #                         }
        #                 ]"""
        company = ""
        node_name = ""
        summary_link = "http://intelligence.kable.co.uk/ict-client-prospector/Summary"
        summary_response = {}

        if len(company_dict) >= 0:
            if "stripped_name" in company_dict[0]: company = company_dict[0]["stripped_name"]

        for cdict in company_dict:
            if "site_link" in cdict and "kable" in cdict["site_link"]:  node_name = cdict["site_link"]["kable"]

        if node_name:
            summary_link += "?Id="+ node_name
            print "summary_link ", summary_link
            summary_response = req_obj_kable.get(summary_link).json()
        # print "summary_response", summary_response
        st = time.time()
        
        over_json = self.overview_obj.scrapOverviewKable(summary_response)
        print "\n\n\n\From Kable: ---", json.dumps(over_json)
        print "overview taken time from kable ", time.time()-st

        iv_json = self.overview_obj.getOverview(req_obj_iv, company_dict)
        # print "\n\n\niv_json", iv_json
        print "overview taken time from iv ", time.time()-st
        over_json = self.overview_obj.addData(over_json, iv_json)
        print "\n\n\nFrom IV: ---", json.dumps(over_json)
        
        wiki_json_data, over_json = self.wiki_object.update_main_json(company, over_json, self.wiki_object.wikiLogin())
        print "\n\n\nFrom Wiki: ---", json.dumps(over_json)
        print "overview taken time from wiki ", time.time()-st

        swot_json = self.swot_obj.scrapSWOTKable(summary_response)

        # print "\n\n\n\n\nswot_json:::\n\n",json.dumps(swot_json)
        socketIO.emit('tata_overview', {'overview_data': over_json})
        socketIO.emit('tata_swot', {'swot_data': swot_json})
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
            
            
    