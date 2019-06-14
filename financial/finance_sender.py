import json
import gearman
import traceback
from random import shuffle
from collections import Counter
from socketIO_client import SocketIO
from common.mongo_get_store import MongoGetStore
from financial.financial_analyzer import FinancialAnalyser
from financial.finance_formater import FinanceFormater
from common.platform_redis import PlatfromCacheDb

socketIO = SocketIO('localhost', 9054, transports=['websocket'])


class FinanceSender(object):
    def __init__(self):
        self.threshold = -5
        self.mongo_obj = MongoGetStore()
        self.cache_obj = PlatfromCacheDb()
        self.finance_analyser_obj = FinancialAnalyser()
        self.Finance_formater_obj = FinanceFormater()
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.gm_client = gearman.GearmanClient([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker = gearman.GearmanWorker([str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"])])
        self.gm_worker.register_task("finance_sender",self.interface)


    def storeInMongo(self,diary):
        for each in diary["finance_raw"].values():
            self.mongo_obj.storeCompanyData({
                    "collection_name" : "tata_finance_collection",
                    "company_id" : diary["company_id"],
                    "company_name" : diary["company_name"],
                    "company_data" : dict(filter(lambda (k,v): k not in ["source_name","source_link","crawled_timestamp"],each.items())),
                    "source_name":each["source_name"],
                    "source_link":each["source_link"],
                    "crawled_timestamp":each["crawled_timestamp"],
                    "relevancy_checked": diary["relevancy_checked"]
                    })

    def storeBlankInMongo(self,diary):
        for source_name,miss_value in diary["source_crawled_status"].items():
            self.mongo_obj.storeFinanceData({
                    "tab_name" : "finance",
                    "company_id" : diary["company_id"],
                    "company_name" : diary["company_name"],
                    "missing_fields" : dict(map(lambda (k,v): (k,list(v)),miss_value.items())),
                    "source_name":source_name,
                    "crawled_timestamp":diary["timestamp"]
                    },"tata_crawler_failed_status")

    def storeInExcel(self,diary):
        try:
            if diary["customer_names"]:
                if 'Total Revenue' in diary["finance_data"]['yearly']:
                    revenue_dict = dict([(year,float(d[year])) for d in diary["finance_data"]['yearly']['Total Revenue'] for year in d if year.isdigit()])
                    if diary["finance_data"]['format'] == "BILLION":
                        revenue_dict = {year:revenue*1000 for year,revenue in revenue_dict.items()}
                    if diary["finance_data"]['format'] == "THOUSANDS":
                        revenue_dict = {year:revenue/1000 for year,revenue in revenue_dict.items()}
                    if revenue_dict:
                        print "Updating Excel Collection"
                        self.mongo_obj.FinanceExcelUpdate(
                            {"customer_names" : diary["customer_names"],
                            "revenue_dict" : revenue_dict
                        })
        except Exception :
            print traceback.format_exc()

    def storeInRedis(self,diary):
        self.cache_obj.storeTabData(
            "finance",
            diary["company_id"],
            diary["finance_data"],
            diary["finance_replica"],
            diary["crawled_timestamp_dict"]
            )

    def selectOnScore(self,diary):

        """It does selection of data from different sources based on feedback
            each tuple : (Finance(Revenues) keys ,source name ,source_link,Finance key Data,crawled_timestamp,currency)
            fk: feedback key
            dk: key inside feedback key
            Addition functionality on result """

        try:
            currency = []
            diary["finance_data"] = {"yearly":{},"quarterly":{},"source_link":set(),"insights":{},"country_pie_dict":{}}
            diary["finance_replica"] = {"yearly":{},"quarterly":{},"insights":{},"country_pie_dict":{}}
            diary["crawled_timestamp_dict"] = {}
            map(lambda (fk,_):
                    map(lambda t:
                        ( _.append(t[0].split("@#@")[0]),
                            diary["crawled_timestamp_dict"].update({t[1]:t[4]}),
                            currency.append(t[5]),
                            # t[3].update({"currency":t[5]}) if t[0].split("@#@")[0] not in ["country_pie_dict","insights"] else (),
                            diary["finance_data"][fk].update({t[0].split("@#@")[0]:t[3]}),
                            diary["finance_replica"][fk].update({t[0].split("@#@")[0]: self.getParameter(t[0])}),
                            diary["finance_data"]["source_link"].update(set(t[2])))
                        if t[0].split("@#@")[0] not in _ and self.getParameter(t[0])["net_result"] > self.threshold
                        else (diary["crawled_timestamp_dict"].update({t[1]:t[4]}),())[1],
                        sorted(filter(None,
                                sum(map(lambda (s,d):
                                        (map(lambda dk:
                                            (dk,s,d.get("source_link",[]),d[fk].get(dk,{}),d["crawled_timestamp"],d["currency"])
                                            if d.get(fk,{}).get(dk,{})
                                            else (),
                                            d.get(fk,{}).keys())
                                        if isinstance(d.get(fk),dict)
                                        else ([(fk,s,d.get("source_link",[]),d.get(fk,[]),d["crawled_timestamp"],d["currency"])]
                                            if d.get(fk,[])
                                            else [])),
                                    diary["finance_raw"].items())       #handling list or dict only
                                ,[]))
                            ,key=lambda x: (int(x[0].split("@#@")[3].split(":")[-1]) if "@#@" in x[0] else -100, diary["reverse_priority"].index(x[1])), reverse=True)   # sorting on netvote
                       )
                ,[("yearly",[]),("quarterly",[]),("insights",[]),("country_pie_dict",[])])          #key to select



            diary["finance_data"]["country_pie_dict"] = diary["finance_data"]["country_pie_dict"].get("country_pie_dict",[])
            diary["finance_data"]["source_link"] = filter(None,list(diary["finance_data"]["source_link"]))


            if "source_link" in diary["finance_replica"]:
                del diary["finance_replica"]["source_link"]

            if "country_pie_dict" in diary["finance_replica"]:
                del diary["finance_replica"]["country_pie_dict"]

            if "insights" in diary["finance_data"] and "insights" in diary["finance_data"]["insights"]:
                shuffle(diary["finance_data"]['insights']['insights'])
                diary["finance_data"]["insights"]["insights"] = diary["finance_data"]["insights"]["insights"][:10]

            diary["finance_data"]["format"] = "MILLION"
            diary["finance_data"]["currency"] =  (currency.sort(key=Counter(currency).get, reverse=True),currency[0])[1] if currency else "USD"
            self.Finance_formater_obj.insights("sender",diary["finance_data"],True)
        except Exception:
            print traceback.format_exc()

    def getParameter(self, feedback_key):
        parameter = {
          "tab_name": "finance",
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

    def responder(self,instant,diary):
        print json.dumps({"Account Name":diary["company_name"],
            "Account Id":diary["company_id"],
            "Skip_receiver_to_sender": diary["skip_receiver_to_sender"],
            "endmost": diary["endmost"],
            "Data changed":diary["data_changed"],
            "Data exists":diary["data_exists"],
            "Receiver_to_sender":diary["receiver_to_sender"]},indent =4)

        if ((diary["endmost"] or diary["receiver_to_sender"])) or (diary["data_changed"] and diary["data_exists"] and not diary["receiver_to_sender"]):
            if (diary["endmost"] or diary["receiver_to_sender"]) and not diary["skip_receiver_to_sender"]:
                self.storeInExcel(diary)

            if (not diary["generate_ppt"] and not diary["bot_ppt"]) and ((diary["endmost"] or diary["receiver_to_sender"]) and not diary["skip_receiver_to_sender"]):
                data_for_ppt = {
                    "data" : diary["finance_data"] if diary["data_exists"]  else {},
                    "company_data": instant["company_data"],
                    "ppt_name" : instant["timestamp"],
                    "tab_label" : "finance",
                    "channel" : instant["channel"],
                    "socket_id" : instant["socket_id"],
                    "feedback_flag":diary["feedback"],
                    "update_flag": diary["data_changed"],
                    "query_details": diary.get("query_details",{}),
                    "grouped_socket_id":diary.get('grouped_socket_id',{})
                    }
                self.gm_client.submit_job("tata_ppt", json.dumps(data_for_ppt), background= True)
                print "Called PPT Worker ......"
            if (diary["endmost"] or diary["receiver_to_sender"]):
                for each_socket_id,socket_data in diary['grouped_socket_id'].items():
                    print "Socket ID :",each_socket_id
                    channel = socket_data.get('channel','')
                    if channel in ["ui"]:
                        try:
                            revenue_value = {}
                            revenue_dict = diary["finance_data"] if diary["data_exists"]  else {}
                            if revenue_dict:
                                revenue_value = sorted(revenue_dict['yearly']['Total Revenue'])[-2].values()[0]
                        except Exception:
                            revenue_value = ''

                        dataToSend = {
                        "company_data": diary["finance_data"] if diary["data_exists"]  else {},
                        "replica": {"company_data": diary["finance_replica"]},
                        "company_id" : diary["company_id"],
                        "company_name": diary["company_name"]
                        }
                        dataToSend['company_data'].update({"widget_data":{"total_revenue":revenue_value}})
                        dataToSend.update({"sId":each_socket_id})
                        socketIO.emit('tata_finance',dataToSend)
                        print "Socket Emitted On Platfrom ..."

                    if channel in ["icp_prediction"]:
                        instant_ = dict(instant)
                        revenue_dict = {"value":"","format":"","currency":""}
                        try:
                            revenue_value = ""
                            if diary["data_exists"] and len(diary.get("finance_data",{}).get('yearly',{}).get('Total Revenue',[])) >= 2:
                                revenue_value = sorted(diary["finance_data"]['yearly']['Total Revenue'])[-2].values()[0]
                            revenue_format = diary["finance_data"].get("format","")
                            revenue_currency = diary["finance_data"].get("currency","")
                            revenue_dict = {
                                "value":revenue_value,
                                "format": revenue_format,
                                "currency": revenue_currency
                                }
                            print "called icp_prediction_accumulator ..."
                        except Exception as e:
                            print "Error: ", traceback.format_exc(),e
                        instant_["source_data"] = revenue_dict
                        instant_["source_name"] = "finance"
                        self.gm_client.submit_job("icp_prediction_accumulator",json.dumps(instant_),background=True)
                        print "Call to ICP prediction worker"
            
            if ((diary["endmost"] or diary["receiver_to_sender"]) and not diary["skip_receiver_to_sender"]) and diary["company_id"] and instant["channel"] in ["ui","excel_interface"]:
                coverage_data = {
                    'query':instant.get('query',''),
                    'company_id': diary["company_id"],
                    'tab':'finance',
                    'data_status': diary["data_exists"],
                    'channel' : instant["channel"],
                    'company_name' : diary["company_name"],
                    'source_file_name': instant.get("source_file_name","") ,
                    'sfdc_id':instant['company_data'][0].get('SFAccounts_Id', ''),
                    'sfdc_name':instant['company_data'][0].get('SFAccounts_Name', ''),
                    'user_id': instant.get('user_id', ''),
                    'email_id': instant.get('email_id', ''),
                    'coverage_unique_id':instant.get('coverage_unique_id', '')
                    }
                print json.dumps(coverage_data,indent=4)
                # if instant.get('company_coverage',False) :
                #     coverage_data['channel'] ='coverage'
                #     coverage_data['source_file_name'] = instant.get("source_file_name","")
                self.gm_client.submit_job('tata_coverage_mongo_operations',json.dumps(coverage_data),background= True )
                print"coverage operation call..."


    def interface(self,_,g_obj):
        print "call received ......"
        instant =  json.loads(g_obj.data)
        diary = {}
        module = 'finance'
        timestamp = instant["timestamp"]
        unique_id = instant["socket_id"]+"_"+str(timestamp)
        socket_id = instant.get("socket_id","")
        grouped_socket_id = instant.get('grouped_socket_id',{socket_id:instant})
        diary["timestamp"] = timestamp
        diary["endmost"] = instant.get('endmost', False)
        diary["receiver_to_sender"] = instant.get('receiver_to_sender', False)
        diary["skip_receiver_to_sender"] = instant.get('skip_receiver_to_sender', False)
        diary["generate_ppt"] = instant.get("ppt_found", False)
        diary["bot_ppt"] = instant.get("ppt_flag",False)
        diary["feedback"] = instant.get("feedback_flag", False)
        diary["reverse_priority"] = instant["sources"]
        diary["data_changed"] = False
        diary["grouped_socket_id"]  = grouped_socket_id
        diary["relevancy_checked"] = instant["relevancy_checked"]

        if instant["company_data"]:
            diary["company_name"] = instant["company_data"][0]["company_name"]
            diary["company_id"] = instant["company_data"][0]["id"]
            diary["customer_names"] = instant["company_data"][0]['site_link'].get('sfdc',{}).get('customer_names','')
        else:
            diary["company_name"],diary["company_id"],diary["customer_names"]= "","",""
        if not instant["redis_data"]:
            diary["finance_raw"] = instant["data"]
            if not diary["receiver_to_sender"]:
                diary["stored_data"] = instant.get("stored_data",[])
                diary["data_changed"],diary["source_crawled_status"]= self.finance_analyser_obj.financial_analyzer(diary)

            if diary["endmost"]:
                self.storeInMongo(diary)

            if diary["endmost"] and diary["source_crawled_status"]:
                self.storeBlankInMongo(diary)
            self.selectOnScore(diary)
            if not diary["skip_receiver_to_sender"]:self.storeInRedis(diary)
        else:
            diary["finance_data"] = instant["redis_data"]["company_data"]
            diary["finance_replica"] = instant["redis_data"]["replica"]

        diary["data_exists"] = bool(diary["finance_data"].get("yearly",False) or diary["finance_data"].get("quarterly",False) or diary["finance_data"].get("country_pie_dict",False))
        if not self.config["source_link"]:
            print "Removing source link"
            diary["finance_data"]["source_link"] = []
        self.responder(instant,diary)

        del instant
        del diary
        return ""

if __name__=='__main__':
    try:
        FinanceSender().gm_worker.work()
    except Exception :
        print traceback.format_exc()
