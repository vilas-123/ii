import sys # sys.setdefaultencoding() does not exist, here!
import json
import re
import sys
import datetime
from copy import deepcopy
import traceback
import gearman
import redis
import time
from recent_development.extract_source import GetSource
from common.crawl_status_provider import cleanData
from common.mongo_get_store import MongoGetStore
from socketIO_client import SocketIO
from common.platform_redis import PlatfromCacheDb
from tatabot.telegram_alarm.telegram_alarm import TelegramAlarm
from research.finance_merger import FinanceMerger
socketIO = SocketIO('localhost', 9054, transports=['websocket'])

"""
    Parameters required for derivation of other parameters:
    ******************************************************
    Net Revenue
    Total Revenue
    Cost of Service(Product)
    Operating Income
    Selling, General & Administrative Expenses
    D&A
    FA Addition
    Cash & Cash Equivalent
    Current liabilities
    Total current assets
    Trade Receivables
    Gross Revenues
    TSE
    Total liabilities and stockholders equity
    Sum of Gross Revenue
    Current portion of long term debt
    Total assets
    Net Income
"""
class FinancialAnalysisSender(object):

    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open("./common/worker_name.config") as worker_names:
            self.worker_names = json.load(worker_names)
        self.cache_obj = PlatfromCacheDb()
        self.mongo_obj = MongoGetStore()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["research_financial_analysis_sender"]), self.main_function )
        self.telegram_alarm = TelegramAlarm()
        self.finance_merger = FinanceMerger()
        self.mapping_dct = {

                "net_income": { "kable": "Net Income", "yahoo": "Net income", "nasdaq": "Net Income", "quarter_data":{}, "annual_data":{} },

                "net_revenue": { "kable": "", "yahoo": "", "nasdaq": "", "quarter_data": {},
                                                                            "annual_data":{} },

                "total_revenue": { "kable": "Total Revenue", "yahoo": "Total revenue", "nasdaq": "", "quarter_data":{
                                                                                        }, "annual_data":{}  },

                "cost_of_service_product": { "kable": "", "yahoo": "", "nasdaq": "", "quarter_data":{}, "annual_data":{}  },

                "operating_income": { "kable": "Operating Income", "yahoo": "Operating income or loss", "nasdaq": "Operating Income", "quarter_data":{}, "annual_data":{}  },

                "selling_general_administrative_expenses": { "kable": "Selling/ General/ Admin Expenses, Total", "yahoo": "", "nasdaq": "", "quarter_data":{}, "annual_data":{}  },

                "d_a": { "kable": "Depreciation/ Amortization", "yahoo": "", "nasdaq": "", "quarter_data":{}, "annual_data":{}  },

                "fa_addition": { "kable": "", "yahoo": "", "nasdaq": "", "quarter_data":{}, "annual_data":{}  },

                "cash_and_cash_equivalent": { "kable": "Cash & Equivalents", "yahoo": "", "nasdaq": "", "quarter_data":{}, "annual_data":{}  },

                "current_liabilities": { "kable": "Total Current Liabilities", "yahoo": "", "nasdaq": "", "quarter_data":{}, "annual_data":{}  },

                "total_current_assets": { "kable": "Total Current Assets", "yahoo": "", "nasdaq": "", "quarter_data":{}, "annual_data":{}  },

                "trade_receivables": { "kable": "Total Receivables, Net", "yahoo": "", "nasdaq": "", "quarter_data":{}, "annual_data":{}  },

                "gross_revenues": { "kable": "Revenue", "yahoo": "Total revenue", "nasdaq": "", "quarter_data":{}, "annual_data":{}  },

                "tse": { "kable": "", "yahoo": "", "nasdaq": "", "quarter_data":{}, "annual_data":{}  },

                "total_liabilities_and_stockholders_equity": { "kable": "Total Liabilities & Shareholders' Equity", "yahoo": "", "nasdaq": "", "quarter_data":{}, "annual_data":{}  },

                "current_portion_of_long_term_debt": { "kable": "Long Term Debt", "yahoo": "", "nasdaq": "", "quarter_data":{}, "annual_data":{}  },

                "total_assets": { "kable": "Total Assets", "yahoo": "", "nasdaq": "", "quarter_data":{}, "annual_data":{}  }

        }

    def financial_anlaysis_sender(self, curr_quarter, curr_year, fdata ):
        print "inside financial_anlaysis_sender"
        formulas_dct = {}
        prev_quarter = curr_quarter
        prev_year = curr_year

        try:
            if prev_quarter == 1:
                prev_quarter = 4
            prev_year = int(curr_year)-1

            sum_gross_revenues = ""
            number_of_days_in_quarter = ""

            previous_quarter_key = "Q" + str(prev_quarter) + "_" + str(prev_year)
            curr_quarter_key = "Q" + str(curr_quarter) + "_" + str(curr_year)
        except Exception as e:
            print "Exception in keys generation", e

        try:
            net_income = float(fdata["net_income"]["quarter_data"].get(curr_quarter_key, 0))
            net_revenue = float(fdata["net_revenue"]["quarter_data"].get(curr_quarter_key, 0))
            total_revenue = float(fdata["total_revenue"]["quarter_data"].get(curr_quarter_key, 0))
            prev_total_revenue = float(fdata["total_revenue"]["quarter_data"].get(previous_quarter_key, 0))
            cost_of_service_product = float(fdata["cost_of_service_product"]["quarter_data"].get(curr_quarter_key, 0))
            operating_income = float(fdata["operating_income"]["quarter_data"].get(curr_quarter_key, 0))
            selling_general_administrative_expenses = float(fdata["selling_general_administrative_expenses"]["quarter_data"].get(curr_quarter_key, 0))
            d_a = float(fdata["d_a"]["quarter_data"].get(curr_quarter_key, 0))
            fa_addition = float(fdata["fa_addition"]["quarter_data"].get(curr_quarter_key, 0))
            cash_and_cash_equivalent = float(fdata["cash_and_cash_equivalent"]["quarter_data"].get(curr_quarter_key, 0))
            current_liabilities = float(fdata["current_liabilities"]["quarter_data"].get(curr_quarter_key, 0))
            total_current_assets = float(fdata["total_current_assets"]["quarter_data"].get(curr_quarter_key, 0))
            trade_receivables = float(fdata["trade_receivables"]["quarter_data"].get(curr_quarter_key, 0))
            gross_revenues = float(fdata["gross_revenues"]["quarter_data"].get(curr_quarter_key, 0))
            tse = float(fdata["tse"]["quarter_data"].get(curr_quarter_key, 0))
            total_liabilities_and_stockholders_equity = float(fdata["total_liabilities_and_stockholders_equity"]["quarter_data"].get(curr_quarter_key, 0))
            # sum_of_gross_revenue = float(fdata["sum_of_gross_revenue"]["quarter_data"].get(curr_quarter_key, 0))
            current_portion_of_long_term_debt = float(fdata["current_portion_of_long_term_debt"]["quarter_data"].get(curr_quarter_key, 0))
            total_assets = float(fdata["total_assets"]["quarter_data"].get(curr_quarter_key, 0))
        except Exception as e2:
            print "Exception in params generation ", e2

        try:
            """
                Net Revenue = Total Revenue - Cost of Service(Product)
            """
            if total_revenue and cost_of_service_product:
                formulas_dct["Net Revenue"] =  total_revenue - cost_of_service_product


            """
                EBITDA = Net Revenue - Selling, General & Administrative Expenses
            """

            if net_revenue and selling_general_administrative_expenses:
                formulas_dct["EBITDA"] = net_revenue - selling_general_administrative_expenses


            """
                Operating Income = EBITDA - D&A
            """
            if "EBITDA" in formulas_dct and formulas_dct["EBITDA"] and d_a:
                formulas_dct["Operating Income"] = formulas_dct["EBITDA"] - d_a

            """
                Revenue Growth (QoQ) =  ( Total Revenue(current quarter) - Total Revenue (previous quarter) ) / Total Revenue(previous quarter)
            """
            if total_revenue and prev_total_revenue and prev_total_revenue:
                formulas_dct["Revenue Growth (QoQ)"] =  ( total_revenue - prev_total_revenue)  / prev_total_revenue


            """
                Gross to Net Conversion Ratio  = Net Revenue / Total Revenue
            """
            #
            if net_revenue and total_revenue:
                formulas_dct["Gross to Net Conversion Ratio"] = net_revenue / total_revenue


            """
                EBITDA Margin = EBITDA / Total Revenue
            """
            if "EBITDA" in formulas_dct and formulas_dct["EBITDA"] and total_revenue:
                formulas_dct["EBITDA Margin"] = formulas_dct["EBITDA"] / total_revenue


            """
                EBITDA growth (QoQ) = ( EBITDA(current quarter) - EBITDA(previous quarter) ) / EBITDA(previous quarter)
            """
            # EBITDA growth (QoQ) = ( EBITDA(current quarter) - EBITDA(previous quarter) ) / EBITDA(previous quarter)

            """
                Net Margin = Net Income / Total Revenue
            """
            if net_income and total_revenue:
                formulas_dct["Net Margin"] = net_income / total_revenue


            """
                Operating Expenses as a % of NR = Selling, General & Administrative Expenses / Net Revenue
            """
            if selling_general_administrative_expenses and net_revenue:
                formulas_dct["Operating Expenses as a % of NR"] = selling_general_administrative_expenses / net_revenue

            """
                FA Addition as a % of GR = FA Addition (USD mn) / Total Revenue
            """
            if fa_addition and total_revenue:
                formulas_dct["FA Addition as a % of GR"] = fa_addition / total_revenue


            """
                Cash Ratio = Cash & Cash Equivalents / Current Liabilities
            """
            if cash_and_cash_equivalent and current_liabilities:
                formulas_dct["Cash Ratio"] = cash_and_cash_equivalent / current_liabilities


            """
                Current Ratio = Total Current Assets / Current Liablities
            """
            if total_current_assets and current_liabilities:
                formulas_dct["Current Ratio"] = total_current_assets / current_liabilities


            """
                DSO = ( Trade Receivables * 91 ) / Gross Revenues
                      = accounts receivable / average sales per day
            """
            if trade_receivables and number_of_days_in_quarter and gross_revenues:
                formulas_dct["DSO"] = ( trade_receivables * number_of_days_in_quarter ) / gross_revenues


            """
                D/E = ( Total liabilities and stockholders equity - TSE ) / TSE
            """
            if total_liabilities_and_stockholders_equity and tse and tse:
                formulas_dct["D/E"] = ( total_liabilities_and_stockholders_equity - tse ) / tse


            """
                average total assets = total assets for the current year to the total assets for the previous year,and divide by two
                Asset Turnover Ratio = Sum of Gross Revenues (last 4 quarter) / 7848.2
                             = net sales by average total assets
            """
            # formulas_dct["Asset Turnover Ratio"] = Sum of Gross Revenues (last 4 quarter) / 7848.2
            #                      = net sales by average total assets


            """
                Fixed Asset Turnover Ratio = Sum of Gross Revenues (last 4 quarter) / average fixed assets
                                   = net sales by average fixed assets
            """
            # formulas_dct["Fixed Asset Turnover Ratio"] = Sum of Gross Revenues (last 4 quarter) / average fixed assets
                                       # = net sales by average fixed assets


            """
                Short Term Debt/ E = Current portion of long term debt / TSE
            """
            if current_portion_of_long_term_debt and tse:
                formulas_dct["Short Term Debt/ E"] = current_portion_of_long_term_debt / tse


            """
                ROA = Net Income / Total Assets
            """
            if net_income and total_assets:
                formulas_dct["ROA"] = net_income / total_assets


            """
                ROE = Net Income / TSE
            """
            if net_income and tse:
                formulas_dct["ROE"] = net_income / tse

        except Exception as e3:
            print "Exception in derivation ", e3

        # print json.dumps(formulas_dct, indent = 4)
        return formulas_dct


    def map_kable_data(self, kable_data, fdata, call_type):
        print "inside map_kable_data"
        # fdata = self.mapping_dct
        # with open("./research/financial_analysis/kable.json", "r") as f:
        #     kable_data = json.load(f)
        # kable_data = data_dict.get(call_type, {})
        kable_map = {
            "quarterly" : ["FinanceDISL", "FinanceSISL"],
            "yearly" : ["FinanceDSL", "FinanceARL"]
        }

        try:
            for param, param_attr in fdata.items():
                for tm, tm_map in { "yearly": "annual_data", "quarterly": "quarter_data"}.items():
                    for kable_k in kable_map[tm]:
                        if param_attr["kable"] in kable_data.get(kable_k, {}):
                            tmp_dct = {}
                            param_val = deepcopy(kable_data[kable_k][param_attr["kable"]])
                            try:
                                for time_period, time_period_val in param_val.items():
                                    key = time_period
                                    if tm == "quarterly":
                                        time_period = re.sub(r"(\s+)?\(3 months\)(\s+)?", "", time_period.lower(), re.IGNORECASE).split("-")
                                        if len(time_period) == 2:
                                            key = "Q"+str(((datetime.datetime.strptime(time_period[0], '%b').month)-1)//3+1) + "_"+str(time_period[1])
                                    tmp_dct[key] = time_period_val.replace(",", "")
                            except Exception as e1:
                                print "Exception in kable mapping process", e1
                            fdata[param][tm_map] = tmp_dct
        except Exception as e2:
            print "Exception in kable data map", e2

        # print json.dumps(fdata, indent = 4)
        return fdata

    # def map_yahoo_nasdaq_data(self, yahoo_data, fdata):
    def map_yahoo_data(self, yahoo_data, fdata, call_type):
        print "inside map_yahoo_data"
        # fdata = self.mapping_dct
        # with open("./research/financial_analysis/yahoo.json", "r") as f:
        #     yahoo_data = json.load(f)
        # yahoo_data = data_dict.get(call_type, {})
        try:
            for param, param_attr in fdata.items():
                for tm, tm_map in { "yearly": "annual_data", "quarterly": "quarter_data"}.items():

                    if param_attr["yahoo"] in yahoo_data.get(tm, {}):
                        param_val = deepcopy(yahoo_data[tm][param_attr["yahoo"]])
                        qtmp_dct = {}
                        try:
                            for time_period, time_period_val in param_val.items():
                                splitted_time = time_period.split("/")
                                if len(splitted_time) == 3:
                                    if tm == "quarterly":
                                        key = "Q" + str((int(splitted_time[1])-1)//3+1) + "_" + str(splitted_time[2])
                                    elif tm == "yearly":
                                        key = splitted_time[2]
                                    qtmp_dct[key] = time_period_val.replace(",", "")

                            fdata[param][tm_map] = qtmp_dct
                        except Exception as e1:
                            print "Exception in mapping yahoo nasdaq process", e1
        except Exception as e2:
            print "Exception in yahoo data map", e2
        # print json.dumps(fdata, indent = 4)
        return fdata

    def gather_quarter(self, data):
        print "inside gather_quarter"
        gather_dct = {}
        all_quarter_period = []

        try:
            for param, param_attr in data.items():
                len_qrtr = len(param_attr["quarter_data"])
                if str(len_qrtr) not in gather_dct:
                    gather_dct[str(len_qrtr)] = [param_attr["quarter_data"]]
                else:
                    gather_dct[str(len_qrtr)].append(param_attr["quarter_data"])

            max_key = max(gather_dct.keys())
            all_quarter_period = gather_dct[str(max_key)][0].keys()
            all_quarter_period = [ prd.split(" ")[0] for prd in all_quarter_period if "_" in prd.split(" ")[0] ]
            all_quarter_period = [ (int(prd.replace("\n\r","").split("_")[0].replace("Q", "")), int(prd.replace("\n\r","").split("_")[1])) for prd in all_quarter_period ]
        except Exception as e:
            print "Exception in gather_quarter", e, traceback.format_exc()

        return all_quarter_period

    def main(self, data_dict, fresh_ikey):
        print "inside main", "\n\n\n"
        print data_dict

        funmap_dct = {
            "kable_finance_data": self.map_kable_data,
            "yahoo_finance_data": self.map_yahoo_data,
            "nasdaq_finance_data": self.map_yahoo_data,
            "finance_ar_finance_data": self.map_yahoo_data,
        }

        print "inside main function"
        if fresh_ikey in funmap_dct:
            formulas_dct = {}
            fdata = funmap_dct[fresh_ikey](data_dict, deepcopy(self.mapping_dct),fresh_ikey )
            all_quarter_period = self.gather_quarter(fdata)

            for q, y in all_quarter_period:
                formulas_dct["Q"+str(q)+"_"+str(y)] = self.financial_anlaysis_sender(q, y, fdata)
            for key in formulas_dct.keys():
                for kv,vv in formulas_dct[key].items():
                    formulas_dct[key][kv] = round(vv, 3)
            data_dict["formula_dct"] = formulas_dct

        print json.dumps(data_dict, indent = 4)

        return data_dict


    def add_feedback_parameters(self, data_dict, fresh_ikey):
        print "inside add_feedback_parameters"
        try:
            if "formula_dct" in data_dict:
                k = "formula_dct"+"@#@upvote:0@#@downvote:0@#@net_result:0@#@id:"+str(int(time.time()))+"_"+str(fresh_ikey.split("_")[0])+"_finance"
                data_dict[k] = deepcopy(data_dict["formula_dct"])
                del data_dict["formula_dct"]
        except Exception as e:
            print "Exception in add_feedback_parameters", e, traceback.format_exc()

        return data_dict


    def getParameter(self, return_key):
        print "inside getParameter"
        id_val = ""
        down_vote = ""
        net_result = ""
        upvote = ""
        try:
            splitted_val = return_key.split("@#@")
            id_val = splitted_val[4].split(":")[-1]
            down_vote = int(splitted_val[2].split(":")[-1])
            net_result = int(splitted_val[3].split(":")[-1])
            upvote = int(splitted_val[1].split(":")[-1])
        except Exception:
            print "ERROR in getParameter : ",traceback.format_exc()
        return id_val, down_vote, net_result, upvote


    def get_replica(self, fin_json):
        print "inside get_replica"
        priority = ["finance_ar_finance_data", "kable_finance_data", "yahoo_finance_data", "nasdaq_finance_data"]
        final_json = {}
        replica_json = {
                        "source_name": "",
                        "upvote": 0,
                        "tab_name": "research",
                        "id": "",
                        "downvote": 0,
                        "source_link": "",
                        "net_result": 0
                    }
        score_dct = {}
        top_scorer = ""
        try:
            for source, source_val in fin_json.items():
                all_keys = source_val.keys()

                for k in all_keys:
                    if "formula_dct" in k:
                        id_val, down_vote, net_result, upvote = self.getParameter(k)
                        if str(net_result) not in score_dct:
                            score_dct[str(net_result)] = []
                        score_dct[str(net_result)].append(source)
                        break
            if score_dct:
                max_val = max(score_dct.keys())
                if int(max_val) > -5:
                    for priority_source in priority:
                        if list(set(score_dct[str(max_val)])&set([priority_source])):
                            top_scorer = priority_source
                            break

            if top_scorer:
                data_to_show = fin_json[top_scorer]
                final_json = deepcopy(data_to_show)

                for inner_k in final_json.keys():
                    if "formula_dct" == re.sub(r"@#@upvote.*$", "", inner_k):
                        final_json["formula_dct"] = deepcopy(final_json[inner_k])
                        replica_json["id"], replica_json["downvote"], replica_json["net_result"], replica_json["upvote"] = self.getParameter(inner_k)
                        replica_json["source_link"] = final_json.get("source_link", [])
                        replica_json["source_name"] = top_scorer

                        del final_json[inner_k]
        except Exception as e:
            print "Error", e

        return fin_json, final_json, replica_json

    def data_op(self, data_to_calculate, fin_json, fresh_ikey):
        print "inside data_op"
        calculated_data = self.main(data_to_calculate, fresh_ikey)
        converted_data = self.add_feedback_parameters(calculated_data, fresh_ikey)
        fin_json[fresh_ikey] = converted_data

        return fin_json

    def jsonToList(self, data_to_send):
        print "inside jsonToList"
        financial_results_table = data_to_send["formula_dct"]
        final_list, key_list = [], []
        for key, val in data_to_send["formula_dct"].items():
            val_list = []
            if key.startswith('Q'):
                if "Quarter" not in key_list:key_list.append('Quarter')
                val_list.append(key)
            for kv, vv in val.items():
                if kv not in key_list:key_list.append(kv)
                val_list.append(vv)
            final_list.append(val_list)
        final_list.insert(0,key_list)
        data_to_send["financial_analysis_table"] = final_list
        return data_to_send

    def main_function(self, gjob, gdata):
        try:
            print "called research"
            data_dict = json.loads(gdata.data)
            # copy paste emit logic
            data_changed = []
            channel = data_dict["channel"]
            unique_id = data_dict["unique_id"]
            fin_json = data_dict[unique_id]
            ppt_found_flag = data_dict.get("ppt_found", False)
            company_dict = data_dict["company_data"]
            acmlr_endmost_call = data_dict.get("endmost", True)
            timestamp = data_dict["timestamp"]
            socket_id = data_dict["socket_id"]
            feedback_flag = data_dict.get("feedback_flag", False)
            if feedback_flag: ppt_found_flag = False
            update_flag = False
            # for temp_source_name , temp_source_val in recent_json.items():
            #     if temp_source_name == "agent3":
            #         if "intent_data_graph" in recent_json["agent3"]:
            #             intent_data_graph = deepcopy(recent_json["agent3"]["intent_data_graph"])
            #             del recent_json["agent3"]["intent_data_graph"]

            fresh_data_keys = list(set(deepcopy(data_dict[unique_id]["fresh_data_keys"])))
            data_dict = cleanData(data_dict, unique_id)
            crawled_timestamp_dict = {}

            recent_development = {}
            if company_dict:
                company_name = company_dict[0]["company_name"]
                company_id = company_dict[0]["id"]

            print "fresh_data_keys", fresh_data_keys

            try:
                if not data_dict["platform_redis_data"]:

                    crawled_timestamp_dict, fin_json = self.getCrawledTimestamp(fin_json, crawled_timestamp_dict)

                    if fresh_data_keys:
                        for fresh_key in fresh_data_keys:
                            data_to_calculate = {}
                            if fresh_key == "financetabs_data":
                                fresh_data_keys.remove("financetabs_data")
                                fresh_data_keys.extend(fin_json["financetabs_data"].keys())

                                for fresh_ikey, fresh_ival in fin_json["financetabs_data"].items():
                                    data_to_calculate = fresh_ival
                                    fin_json = self.data_op(data_to_calculate, fin_json, fresh_ikey)
                            else:
                                data_to_calculate = fin_json[fresh_key]
                                fin_json = self.data_op(data_to_calculate, fin_json, fresh_key)


                    fin_json, final_json, replica_json = self.get_replica(fin_json)

                    if fresh_data_keys:
                        for nk, nv in fin_json.items():
                            if nk in fresh_data_keys:
                                crawled_timestamp_dict[nk] = timestamp
                                self.mongo_obj.storeCompanyData({ "collection_name" : self.config["research_collection"],
                                                         "crawled_timestamp" : timestamp, "source_name" : nk,
                                                         "company_name" : company_name, "company_data" : nv,
                                                         "company_id": company_id
                                                         })

                    self.cache_obj.storeTabData("research_financial_analysis", company_id, final_json, replica_json, crawled_timestamp_dict)
                else:
                    final_json = data_dict["platform_redis_data"]["company_data"]
                    replica_json = data_dict["platform_redis_data"]["replica"]
                    company_id = data_dict["platform_redis_data"]["company_id"]

            except Exception as e:
                print "Exception in recent sender", e
                self.telegramAlert(e)

            if any(data_changed): update_flag = True
            if ("bypass_crawler" in data_dict and data_dict["bypass_crawler"]) or fresh_data_keys:
                data_changed = [ True ]

            if (not ppt_found_flag and not "ppt_flag" in data_dict) and acmlr_endmost_call:
                ## TODO call to ppt
                pass

                # data_for_ppt = {
                #     "data" : recent_dev_ppt,
                #     "company_data": company_dict,
                #     "ppt_name" : data_dict["timestamp"],
                #     "tab_label" : "recent_development",
                #     "channel" : data_dict["channel"],
                #     "socket_id" : data_dict["socket_id"],
                #     "req_obj_kable" : data_dict["req_obj_kable"],
                #     "req_obj_iv" : data_dict["req_obj_iv"],
                #     "req_obj_discover" : data_dict["req_obj_discover"],
                #     "feedback_flag": feedback_flag,
                #     "update_flag": update_flag
                #     }
                # self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
            bot_data_dict = {"timestamp": data_dict["timestamp"],
                        "socket_id": data_dict["socket_id"],
                        "query": data_dict["query"],
                        "company_name": company_name,
                        "data": final_json,
                        "replica_data": replica_json,
                        "company_id": company_id,
                        "tab_name": "research_tab",
                        "company_dict": company_dict,
                        "channel": channel}

            if any(len(val)>0  for k, val in final_json.iteritems()) and any(data_changed):
                if channel in ["SFB","sfb_online"]:
                    # return json.dumps(recent_development)
                    if "ppt_flag" in data_dict:
                        socketIO.emit('platform_tab_data_bot', bot_data_dict)
                else:
                    data_to_send = self.makeFinalJson(final_json, timestamp, replica_json, company_name, socket_id, company_id)
                    data_to_send = self.jsonToList(data_to_send)
                    socketIO.emit('company_details_accenture', json.dumps(data_to_send))

            elif channel not in ["SFB","sfb_online"] and any(data_changed):
                data_to_send = self.makeFinalJson(final_json, timestamp, replica_json, company_name, socket_id, company_id)
                data_to_send = self.jsonToList(data_to_send)
                socketIO.emit('company_details_accenture', json.dumps(data_to_send))
            elif any(data_changed):
                # return json.dumps(recent_development)

                if "ppt_flag" in data_dict:
                    socketIO.emit('platform_tab_data_bot', bot_data_dict)

        except Exception as e:
            print e
            self.telegramAlert(e)

        return json.dumps({})

    def getCrawledTimestamp(self, fin_dict, crawled_timestamp_dict):
        print "inside getCrawledTimestamp"
        for source, source_val in fin_dict.items():
            if "_crawled_timestamp" in source:
                temp_source = source.split("_crawled_timestamp")[0]
                crawled_timestamp_dict[temp_source] = source_val

        for k, v in fin_dict.items():
            if "_crawled_timestamp" in k:
                del fin_dict[k]

        return crawled_timestamp_dict, fin_dict

    def makeFinalJson(self, input_json, timestamp, replica_json, company_name, socket_id, company_id):
        print "inside makeFinalJson"
        try:
            input_json["replica"] = {"company_data": replica_json, "company_name" : company_name }
            input_json["company_name"] = company_name
            input_json["crawled_timestamp"] = timestamp
            input_json["sId"] = socket_id
            input_json["company_id"] = company_id
        except Exception as e:
            print "\nError in makeFinalJson", traceback.format_exc(), e
        return input_json

if __name__ == '__main__':
    obj = FinancialAnalysisSender()
    obj.gm_worker.work()
