import json
import traceback
from socketIO_client import SocketIO
from gearman import GearmanClient,GearmanWorker
from common.update_sourcelink import SourceLink
socketIO = SocketIO('localhost', 9054, transports=['websocket'])



class StrategySender():
    def __init__(self):
        self.threshold = -3
        self.gm_client = GearmanClient(["localhost:4730"])
        self.gm_worker = GearmanWorker(["localhost:4730"])
        self.gm_worker.register_task("strategy_sender", self.interface)
        print "LOADED"
        
    def log_traceback(self,ex):
        alert = {
            "alert": " :: STRATEGY SENDER ERROR :: ",
            "recipients" : ["vishwvir@lightinfosys.com"]
        }
        print "ERROR :",ex
        alert["alert"] = alert["alert"] + "".join(ex)
        self.gm_client.submit_job("alert_about_issues", json.dumps(alert), background= True)
        
    def receptionist(self,instant,diary):
        diary["data_changed"] = False
        diary["timestamp"] = instant["timestamp"]
        diary["company_id"] = instant["company_id"]
        diary["company_name"] = instant["company_name"]
        diary["reverse_priority"] = instant["sources"]["strategy"]
        diary["relevancy_checked"] = instant["relevancy_checked"]
        diary["accumulator_endmost"] = instant.get('endmost', False)
        diary["receiver_to_sender"] = instant.get('receiver_to_sender', False)
        diary["skip_receiver_to_sender"] = instant.get('skip_receiver_to_sender', False)
        diary["crawled_timestamp_dict"] = {}
            
    
    def analyzer(self,diary):
        print "Analyzer Called"
        is_diff = False
        source_blank_key = {}
        # import pdb; pdb.set_trace()
        temp_is_diff = False
        try:
            if diary["stored_data"]:
                for stored_dict in  diary["stored_data"]["company_data"]:
                    source_name = stored_dict["source_name"]
                    s_source_data = stored_dict["strategy"]
                    if source_name in diary["strategy_raw"]:
                        c_Discription, s_Discription = set(), set()
                        map(lambda d: c_Discription.add(d["Description"]) ,diary["strategy_raw"][source_name]["strategy"])
                        for s_str_dict in s_source_data:
                            if s_str_dict["Description"] in c_Discription:
                                for index,c_str_dict in enumerate(diary["strategy_raw"][source_name]["strategy"]):
                                    if s_str_dict["Heading"].lower() == c_str_dict["Heading"].lower() and s_str_dict["Description"].lower() == c_str_dict["Description"].lower():
                                        diary["strategy_raw"][source_name]["strategy"][index]["feedback"] = s_str_dict["feedback"]
                                        break
                                else:
                                    diary["strategy_raw"][source_name]["strategy"].append(s_str_dict)
                            else:
                                diary["strategy_raw"][source_name]["strategy"].append(s_str_dict)
                                c_Discription.add(s_str_dict["Description"])
                                if s_str_dict["Heading"]:
                                    source_blank_key.setdefault(source_name,[]).append(s_str_dict["Heading"])
                                else: source_blank_key.setdefault(source_name,[])
                    else:
                        diary["strategy_raw"][source_name] = {"strategy":s_source_data,"crawled_timestamp":diary["stored_data"]["crawled_timestamp_dict"].get(source_name,0)}
            else:is_diff = True
        except Exception:
            self.log_traceback(traceback.format_exc())
        return is_diff,source_blank_key
    
    def getParameter(self,feedback_key):
        parameter = {
          "tab_name": "strategy",
          "id": "",
          "upvote": 0,
          "downvote": 0,
          "net_result": 0
        }
        try:
            if "@#@" in feedback_key:
                splitted_val = feedback_key.split("@#@")
                parameter["upvote"] = int(splitted_val[1].split(":")[-1])
                parameter["downvote"] = int(splitted_val[2].split(":")[-1])
                parameter["net_result"] = int(splitted_val[3].split(":")[-1])
                parameter["id"] = splitted_val[4].split(":")[-1]
        except Exception as e:
            print feedback_key
            print "GET PARAMETER : ", e
        return parameter
    
    def storeInRedis(self,diary):
        try:
            data_to_redis = {
                "module_name" : "strategy",
                "operation" : "storeTabData",
                "company_id": diary["company_id"],
                "company_data": diary["strategy_data"],
                "replica" : diary["strategy_replica"],
                "crawled_timestamp_dict" : diary["crawled_timestamp_dict"]
            }
            redis_data = json.loads(self.gm_client.submit_job('redis_writer', json.dumps(data_to_redis),background = False).result)
            if redis_data:
                print ("SAVED IN REDIS")
            else:
                print ("FAILED TO SAVE IN REDIS")
        except Exception as e:
            self.log_traceback(traceback.format_exc())
            
    def storeInMongo(self,diary):
        try:
            source_data = []
            crawled_timestamp_dict = {}
            for source, data in diary["strategy_raw"].items():
                source_data.append(
                    {
                        "source_name" : source,
                        "strategy" : data["strategy"]
                    }
                )
                crawled_timestamp_dict[source] = data["crawled_timestamp"]
            data_to_mongo = {
                "operation" : "storeSSData",
                "collection_name" : "strategy_collection",
                "company_id" : diary["company_id"],
                "company_name" : diary["company_name"],
                "company_data" : source_data,
                "crawled_timestamp_dict": crawled_timestamp_dict,
                "crawled_timestamp":diary["timestamp"],
                "relevancy_checked": diary["relevancy_checked"]
            }
            stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
            if stored_data:
                print ("SAVED IN MONGO")
            else:
                print ("FAILED TO SAVE IN MONGO")
        except Exception:
            self.log_traceback(traceback.format_exc())

    def storeBlankInMongo(self,diary):
        try:
            if diary.get("source_crawled_status"):
                data_to_mongo = {
                    "tab_name" : "strategy",
                    "operation" : "storeCrawlerDataStatus",
                    "collection_name" : "tata_crawler_failed_status",
                    "company_id" : diary["company_id"],
                    "company_name" : diary["company_name"],
                    "missing_fields" : diary["source_crawled_status"],
                    "crawled_timestamp":diary["timestamp"]
                }
                stored_data = json.loads(self.gm_client.submit_job('mongo_writer', json.dumps(data_to_mongo),background = False).result)
                if stored_data:
                    print ("SAVED BLANK DATA STATUS IN MONGO")
                else:
                    print ("FAILED TO SAVE BLANK DATA STATUS IN MONGO")
        except Exception:
            self.log_traceback(traceback.format_exc())
    
    def mongoToCrawlFrmt(self,stored_data):
        strategy_raw = {}
        try:
            company_data = stored_data.get("company_data",[])
            ctd = stored_data.get("crawled_timestamp_dict",{})
            strategy_raw = dict(map(lambda e: (e["source_name"],{"strategy":e["strategy"],"crawled_timestamp":ctd[e["source_name"]]}),company_data))
        except Exception:
            self.log_traceback(traceback.format_exc())
        return strategy_raw
    
    def mongo_interface(self,instant,diary):                   #old receiver functionality
        # import pdb; pdb.set_trace()
        try:
            diary["stored_data"] = {}
            diary["replica_json"] = {}
            if instant["strategy"]["mongo_status"]:
                try:
                    stored_data = json.loads(self.gm_client.submit_job('mongo_reader', json.dumps({
                        "operation":"getCompanyData",
                        "company_id": diary["company_id"],
                        "collection_name":"strategy_collection"}),background = False).result)
                    if stored_data:
                        diary["stored_data"] = stored_data[0]
                except Exception as e:
                    self.log_traceback(traceback.format_exc())
            if instant.get("receiver_to_sender",False):
                try:
                    diary["cached_data"] = True
                    diary["strategy_raw"]= self.mongoToCrawlFrmt(diary["stored_data"])
                    diary["crawled_timestamp_dict"] = diary["stored_data"]["crawled_timestamp_dict"]
                except Exception as e:
                    self.log_traceback(traceback.format_exc())
            else:
                diary["strategy_raw"] = instant["strategy"]["module_data"]
                diary["crawled_timestamp_dict"] = instant["strategy"]["crawled_timestamp_dict"]
            if not instant.get("receiver_to_sender",False):
                diary["data_changed"],diary["source_crawled_status"]= self.analyzer(diary)
        except Exception:
            self.log_traceback(traceback.format_exc())
    
    def selectOnScore(self,diary):
        
        """It does selection of data from different sources based on feedback
            each tuple : (source name,strategy,feedback,Discription,net result,Data ,source_link)
            fk: feedback key
            dk: key inside feedback key  
            Addition functionality on result """
        
        try:
            if "analyst" in list(diary["strategy_raw"].keys()):
                diary["reverse_priority"].append("analyst")
            diary["strategy_data"] = {"strategy":[],"source_link":set()}
            # diary["crawled_timestamp_dict"] = {}
            diary["strategy_replica"] = {}
            map(lambda (fk,_):
                    map(lambda t:
                        ( _.append(t[3]),
                            diary["crawled_timestamp_dict"].update({t[1]:t[6]}),
                            diary["strategy_data"][fk].append(t[5]),
                            diary["strategy_data"]["source_link"].add(t[7])) if t[7] else ()
                        if t[3].lower() not in _ and self.getParameter(t[2])["net_result"] > self.threshold
                        else (diary["crawled_timestamp_dict"].update({t[0]:t[6]}),())[1],
                        sorted(
                            filter(None,
                                sum(
                                    map(lambda (s,d):
                                        map(lambda dv:
                                            (
                                                s,
                                                fk,
                                                dv["feedback"],
                                                dv["Description"].lower(),
                                                self.getParameter(dv["feedback"])["net_result"],
                                                dv,
                                                d["crawled_timestamp"],
                                                dv.get("source_link","")
                                            )
                                            ,d["strategy"])
                                    ,diary["strategy_raw"].items())
                                ,[]))
                            ,key=lambda x: (
                                    x[2],
                                    diary["reverse_priority"].index(x[0])
                                    )
                                , reverse=True)   # sorting on netvote and source
                       )
                ,[("strategy",[])])          #key to select

        except Exception:
            self.log_traceback(traceback.format_exc())
        diary["strategy_data"]["source_link"] = list(diary["strategy_data"]["source_link"])
            
    # def selectOnScore(self, diary):
    #     """It does selection of data from different sources based on feedback
    #         Addition functionality on result """
    #     try:
    #         diary["strategy_data"] = {"strategy": [], "source_link": set()}
    #         diary["crawled_timestamp_dict"] = {}
    #         diary["strategy_replica"] = {}
    # 
    #         strategy_raw = diary['strategy_raw']
    #         data = []
    #         for source in strategy_raw:
    #             _key_data = strategy_raw[source]['strategy']
    #             for _data in _key_data:
    #                 data.append((
    #                     source,
    #                     'strategy',
    #                     _data['feedback'],
    #                     _data['Description'].lower(),
    #                     self.getParameter(_data['feedback'])['net_result'],
    #                     _data,
    #                     strategy_raw[source].get('crawled_timestamp', diary['timestamp']),
    #                     _data.get('source_link', '')
    #                 ))
    # 
    #             data = sorted(
    #                     data,
    #                     key=lambda x: (x[2], diary["reverse_priority"].index(x[0])),
    #                     reverse=True
    #                     )
    # 
    #             tmp = []
    #             for i in data:
    #                 if i[3].lower() not in tmp and self.getParameter(i[2])["net_result"] > self.threshold:
    #                     # diary['crawled_timestamp_dict'].update({i[1]: i[6]})
    #                     diary['crawled_timestamp_dict'].update({i[0]: i[6]})
    #                     diary['strategy_data']['strategy'].append(i[5])
    #                     if i[7]:
    #                         diary['strategy_data']['source_link'].add(i[7])
    #                 # else:
    #                     # diary['crawled_timestamp_dict'].update({i[0]: i[6]})
    #                     # diary['crawled_timestamp_dict'].update({i[1]: i[6]})
    # 
    #         diary["strategy_data"]["source_link"] = list(diary["strategy_data"]["source_link"])
    #     except Exception:
    #         print(traceback.format_exc())
            
    def post_office(self,diary,instant):
        strategy_data_={}
        for k,v in diary["strategy_data"].items():
            if k == 'source_link':
                strategy_data_[k] = [SourceLink(link) for link in v]
            if k == "strategy":
                strategy_data_[k] = [{a:SourceLink(b) if a=='source_link' else b for a,b in ech.items()} for ech in v]
        if strategy_data_: diary["strategy_data"] = strategy_data_
        
        for each_instant in instant["response_to"]:
            print "CHANNEL : ", each_instant["channel"]
            try:
                self.post_man_ui(instant, diary,each_instant)
            except Exception as e:
                self.log_traceback(traceback.format_exc())
                
    def post_man_ui(self,instant, diary,each_instant):
        if not diary["skip_receiver_to_sender"] and not diary.get("ppt_call_sent",False):
            data_for_ppt = {
                "company_data": each_instant["company_data"],
                "data" : diary["strategy_data"] if diary["data_exists"]  else {},
                "ppt_name" : each_instant["timestamp"],
                "tab_label" : "strategy",
                "channel" : each_instant["channel"],
                "grouped_socket_id" : dict([(x["socket_id"],x)for x in instant["response_to"]]),
                "update_flag": diary["data_changed"]
            }
            diary["ppt_call_sent"] = True
            self.gm_client.submit_job("tata_ppt", json.dumps(data_for_ppt), background= True)
            print "Called PPT Worker ......"
        
        if not diary["skip_receiver_to_sender"]:
            dataToSend = {
                "company_data": diary["strategy_data"] if diary["data_exists"]  else {},
                "company_id" : diary["company_id"],
                "company_name": diary["company_name"],
                "sId" : each_instant["socket_id"],
                "group_socket_id" : instant["response_to"]
            }
            # self.fileDump(dataToSend,diary["company_name"],"strategy")
            # print "DATA EMITTED : ",json.dumps(dataToSend,indent =4 )
            if  each_instant.get("asmi_v3",False):
                print "ASMI v3 CALL "
                #self.gm_client.submit_job("asmi_v3_accumulator", json.dumps({
                #    "account_id": each_instant["company_data"][0].get("SFAccounts_Id",""),
                #    "asmi_v3_unique_id" : each_instant["asmi_v3_unique_id"],
                #    "socket_id" : each_instant["socket_id"],
                #    "asmi_v3_data" : {"v3_data": dataToSend["company_data"]},
                #    "asmi_v3_job" : each_instant["asmi_v3_job"]
                #    }),background=True)
                print "ASMI v3 data skipped"
            else:
                socketIO.emit('tata_strategy', dataToSend)
                print "Socket Emitted On Platfrom ..."
        
        coverage_data = {'query':each_instant.get('query',''),'company_id': diary["company_id"],'tab':'strategy','data_status': diary["data_exists"],'channel' : 'ui','company_name' : diary["company_name"]}
        coverage_data['sfdc_id'] = each_instant['company_data'][0].get('SFAccounts_Id', '')
        coverage_data['sfdc_name'] = each_instant['company_data'][0].get('SFAccounts_Name', '')
        if each_instant.get('company_coverage',False) :
            coverage_data['channel'] ='coverage'
            coverage_data['source_file_name'] = each_instant.get("source_file_name","")
        self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True )
        print "coverage call sent ...."

        
    def interface(self,_,g_obj):
        print "call received ......"
        instant =  json.loads(g_obj.data)
        diary = {}
        self.receptionist(instant,diary)
        try:
            if not instant["strategy"]["redis_data"]:
                self.mongo_interface(instant,diary)
                if diary["accumulator_endmost"]:
                    self.storeInMongo(diary)
                    self.storeBlankInMongo(diary)
                self.selectOnScore(diary)
                if not diary["skip_receiver_to_sender"] :
                    self.storeInRedis(diary)
            else:
                diary["strategy_data"] = instant["strategy"]["redis_data"]["company_data"]
                diary["strategy_replica"] = instant["strategy"]["redis_data"]["replica"]
            diary["data_exists"] = bool(any(diary["strategy_data"].values()))
            print json.dumps({
                "Account Name":diary["company_name"],
                "Account Id":diary["company_id"],
                "Skip_receiver_to_sender": instant.get('skip_receiver_to_sender', False),
                "Accumulator_endmost": diary["accumulator_endmost"],
                "Data changed":diary["data_changed"],
                "Data exists":diary["data_exists"],
                "Receiver_to_sender":diary["receiver_to_sender"]},indent =2)
            self.post_office(diary,instant)
        except Exception:
            self.log_traceback(traceback.format_exc())
        print "DONE WITH THE JOB"
        return ""
    
    # def fileDump(self,data_dict, timestamp, fname):
    #     with open("swot_strategy/Formats/"+fname + '_' + timestamp, 'w') as fp:
    #         json.dump(data_dict, fp)
if __name__ == '__main__':
    StrategySender().gm_worker.work()
        
        
        
