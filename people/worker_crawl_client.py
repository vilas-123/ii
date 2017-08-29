import json, traceback
from gearman import GearmanClient
from worker import Runner
import time
import random

class CrawlRequest(object):
    def __init__(self, ):
        # self.worker_obj = Runner()
        self.gm_client = GearmanClient(["localhost:4730"])
        with open('helper/companies_dict.json') as f:
            self.company_dict = json.load(f)
        self.comp_letter = sorted(self.company_dict.keys())
        self.comp_letter = self.comp_letter[12:]
        print self.comp_letter
    
    
    
    def filterCompanies(self, search_list, search_phrase):
        for i in search_list:
            i["match_score"] = 0
        print json.dumps(search_list, indent = 4)
        for d in search_list:
            comp_name = d["company_name"].split()
            query = search_phrase.split()
            query = query[:2] #take only first 2 words
            for i,word in enumerate(query):
                print i,"comp_name : ",comp_name
                try:
                    if word == comp_name[i]:
                        d["match_score"] += 1.0
                    elif word == comp_name[i+1]:
                        d["match_score"] += 0.5
                except IndexError:
                    print "max index in comp_name : ", len(comp_name)-1, "but tried to access", i," or ",i+1
                    break
                if len(comp_name) == 1:
                    break
        
        search_list = sorted(search_list, key = lambda x:x["match_score"], reverse = True)
        search_list = [i for i in search_list if i["match_score"] >= 1]
        # print "*"*30
        # print json.dumps(search_list, indent = 4)
        # print "*"*30
        return search_list
    
    
    def sendForCrawl(self, select_comp, search_phrase):
        # import pdb
        # pdb.set_trace()
        for comp in select_comp:
            data_to_send = {
                                "uId" : self.uid, #socketid
                                "channel" : "ui",
                                "timestamp": str(int(time.time())),
                                "query" : search_phrase,
                                "comp_data" : [comp]
                            }
            print json.dumps(comp, indent = 4)
            self.gm_client.submit_job("tata_chat_worker", json.dumps(data_to_send))
            data_to_send = {
                                "_id" : comp["_id"],
                                "uId" : self.uid, #socketid
                                "channel" : "ui",
                                "timestamp": str(int(time.time())),
                                "query" : search_phrase,
                                "comp_data" : [comp]
                            }
            print json.dumps(comp, indent = 4)
            self.gm_client.submit_job("tata_chat_worker", json.dumps(data_to_send))
            # raw_input(">>>>>>>")
            
    def logNoData(self, data):
        try:
            with open('crawl_nodata.json') as f:
                log = json.load(f)
                        
            log.update(data)
            
            with open('crawl_nodata', 'w') as f:
                log = json.dump(log, f, indent = 4)
        except Exception:
            print "error in logNoData",traceback.format_exc()
    
    def logSearchedData(self, data):
        try:
            with open('crawl1.json') as f:
                    log = json.load(f)
                    
            log.update({comp:log_data})
        
            with open('crawl1.json', 'w') as f:
                log = json.dump(log, f, indent = 4)
        except Exception:
            print "error in logSearchedData",traceback.format_exc()
    
    def run(self, ):
        # for letter in self.comp_letter:
        #     comp_list = self.company_dict[letter]
        #     print "letter : ",letter
        comp_list = ["oracle", "inmarsat"]
        
        for comp in comp_list:
            print "comp : ", comp
            self.uid = str(time.time()) + "#" + str(random.random())
            search_res = self.gm_client.submit_job("tata_chat_worker", json.dumps({
                "crawler" : True,
                "uId" : "",
                "user": 'customer',
                "channel" : "ui",
                "timestamp": "",
                "query" : comp
                }))
            
            search_res = json.loads(search_res.result)
            if "returnvalue" in search_res:
                search_res = search_res["returnvalue"]
            else:
                search_res = []    
            print json.dumps(search_res, indent = 4)
            log_data = []
            try:
                log_data = [i["company_name"] for i in search_res]
            except Exception:
                print "Error in search result : \n",search_res
                print traceback.format_exc()
                search_res = []    
            
                
            if search_res:
                select_comp = self.filterCompanies(search_res, comp)
                if select_comp:
                    self.sendForCrawl(select_comp, comp)
                else:
                    self.logNoData({comp:[]})
            else:
                self.logNoData({comp:[]})
            # raw_input("---")    
            print json.dumps(select_comp, indent = 4)
            
            
    
    
if __name__ == '__main__':
    obj = CrawlRequest()
    obj.run()
    

