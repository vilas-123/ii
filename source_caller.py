import requests
import json
import pdb
import sys
import redis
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

from common.get_proxy import GetProxyClass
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
        self.proxy_dict = GetProxyClass().getProxy()
        self.summary_dict = {}
        self.thread_dict = { "kable": {}, "iv" : {}, "wiki" : {}, "wiki_link" : "", "bloomberg" : {}}
        self.summarize_obj = Summarize()
        self.redis_obj = redis.StrictRedis(host='localhost', port=6379, db=12)
        self.ttl_company_name = 900
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task(str(self.worker_names["overview_swot"]), self.getOverviewSWOT )
        
    
    def kableThread(self, kable_source, req_obj_kable, summary_link, socket_id, company_dict, mongo_result, channel, req_obj_dict):
        summary_response = {}
        if not mongo_result[self.config["geographic_collection"]] or not mongo_result[self.config["recent_development_collection"]] or not self.config["overview_collection"]:
            req_obj_kable = pickle.loads(req_obj_kable)
        
            if summary_link:
                resp = req_obj_kable.get(summary_link, proxies = self.proxy_dict, timeout=15)
                if resp:
                    summary_response = resp.json()
            self.summary_dict = summary_response
        
        data_to_send = { "kable_source" : kable_source, "summary_response" : summary_response,
                        "summary_link" : summary_link, "socket_id" : socket_id,
                        "company_dict" : company_dict, "mongo_result" : mongo_result,
                        "channel": channel, "req_obj_dict" : req_obj_dict}
        self.gm_client.submit_job(str(self.worker_names["recent_development"]), json.dumps(data_to_send), background= True)
        self.gm_client.submit_job(str(self.worker_names["geographic"]), json.dumps(data_to_send), background= True)

        if not mongo_result[self.config["overview_collection"]]:
            self.thread_dict["kable"] = self.overview_obj.scrapOverviewKable(kable_source, summary_response, summary_link)


    def ivThread(self, req_obj_iv, company_dict):
        # print "\ninside ivThread"
        self.thread_dict["iv"] = self.overview_obj.getOverview(pickle.loads(req_obj_iv), company_dict)


    def wikiThread(self, original_comp_name, company, comp_url, over_json):
        # print "\ninside wikiThread"
        self.thread_dict["wiki"], over_json, self.thread_dict["wiki_link"] = self.wiki_object.update_main_json(original_comp_name, company, comp_url, over_json, self.wiki_object.wikiLogin())
        
    def bloombergThread(self, country_code, mongo_compnay_name, ticker_list ):
        if "us" in country_code.lower():
            try:
                data_sent = dict(company_name = mongo_compnay_name, ticker_list = ticker_list, country_code = "US", type = "company_overview")
                blmbrg_data = json.loads(self.gm_client.submit_job("bloomberg_request", json.dumps(data_sent)).result)

                if blmbrg_data:
                    self.thread_dict["bloomberg"] = blmbrg_data
            except:
                print "Error in bloomberg!"


    def storeCompanyRedis(self, timestamp, company_name):
        rkey = str(timestamp) + "_company_name"
        self.redis_obj.setex(rkey, self.ttl_company_name, json.dumps({"company_name":company_name}))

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
            ppt_found_flag = data_dict.get("ppt_found", False)
            req_obj_dict = {
                        "req_obj_kable" : data_dict["req_obj_kable"],
                        "req_obj_iv" : data_dict["req_obj_iv"],
                        "req_obj_discover" : data_dict["req_obj_discover"],
                        "timestamp" : data_dict["timestamp"],
                        "channel" : data_dict["channel"],
                        "ppt_found" : ppt_found_flag

                }
            socket_id = data_dict["socket_id"]
            company = ""
            mongo_compnay_name = ""
            comp_url = ""
            node_name = ""
            summary_link = ""
            orginal_com_name = ""
            ticker_list = [ ]
            country_code = ""
            over_db = False
            kable_source = ""
            empty_data = True
            
            if len(company_dict) >= 0:
                if "company_name" in company_dict[0]: orginal_com_name = company_dict[0]["company_name"]
                if "search_term" in company_dict[0]: company = company_dict[0]["search_term"]
                if "stripped_name" in company_dict[0]: mongo_compnay_name = company_dict[0]["stripped_name"]
                if "stripped_url" in company_dict[0]: comp_url = company_dict[0]["stripped_url"]
                if "stripped_country" in company_dict[0] : country_code = company_dict[0]["stripped_country"]
                if "ticker" in company_dict[0] : ticker_list.extend(company_dict[0]["ticker"].split(","))
                     
            self.storeCompanyRedis(deepcopy(data_dict["timestamp"]), orginal_com_name)
            for cdict in company_dict:
                if "site_link" in cdict and "kable" in cdict["site_link"]:  node_name = cdict["site_link"]["kable"]
            
            if node_name:
                summary_link = "http://intelligence.kable.co.uk/ict-client-prospector/Summary?Id="+ str(node_name)
                kable_source = "http://intelligence.kable.co.uk/ict-client-prospector/#/prospectorDetails?q=" + str(orginal_com_name) + "&n=" + str(company_dict[0]["pid"])

            mongo_result = self.getDataFromMongo(mongo_compnay_name)

            if not mongo_result[self.config["overview_collection"]] or True:
                print "\n\t\tThreads called for extraction overview data from sources."
                t1 = threading.Thread(target=self.kableThread, args=(kable_source, req_obj_kable, summary_link, socket_id, company_dict, mongo_result, channel, req_obj_dict, ))
                t2 = threading.Thread(target=self.ivThread, args=(pickle.dumps(req_obj_iv), company_dict,))
                t3 = threading.Thread(target=self.wikiThread, args=(orginal_com_name, company, comp_url, {},))
                t4 = threading.Thread(target=self.bloombergThread, args=(country_code, mongo_compnay_name, ticker_list,))
                t1.daemon = True
                t2.daemon = True
                t3.daemon = True
                t4.daemon = True
                t1.start()
                t2.start()
                t3.start()
                t4.start()
                t1.join()
                t2.join()
                t3.join()
                t4.join()

                if "kable" in self.thread_dict and not self.thread_dict["kable"] :  self.thread_dict["kable"] = {}
                if "iv" in self.thread_dict and not self.thread_dict["iv"] :  self.thread_dict["iv"] = {}
                if "wiki" in self.thread_dict and not self.thread_dict["wiki"] :  self.thread_dict["wiki"] = {}

                kable_iv_merged = self.overview_obj.addData(self.thread_dict["kable"], self.thread_dict["iv"])
                final_merged = self.wiki_object.wikiMerger(self.thread_dict["wiki"], kable_iv_merged, comp_url, orginal_com_name, self.thread_dict["wiki_link"])
                final_merged = self.bloombergMerger(final_merged)
                
                if ("overview" in final_merged and (final_merged["overview"] and any(value  for value in final_merged["overview"].values()))) or ("founder" in final_merged and final_merged["founder"]):
                    empty_data = False
                    if "description" in final_merged["overview"] and final_merged["overview"]["description"]:
                        final_merged["overview"]["description"] = final_merged["overview"]["description"].replace('"', '&quot;')
                        final_merged["overview"]["summarized_description"] = self.summarize_obj.run(final_merged["overview"]["description"])
                    
                    # if "founder" in final_merged and final_merged["founder"]:
                    #     if "overview" not in final_merged:
                    #         final_merged["overview"] = {}
                    #     final_merged["overview"]["founder"] = ", ".join(final_merged["founder"]).title()
                    #     del final_merged["founder
                    if "founder" in final_merged["overview"]:
                        final_merged["overview"]["founder"] = ", ".join(final_merged["overview"]["founder"])

            else:
                final_merged = mongo_result[self.config["overview_collection"]]
                over_db = True
                self.kableThread(kable_source, req_obj_kable, summary_link, socket_id, company_dict, mongo_result, channel, req_obj_dict)
                if ("overview" in final_merged and (final_merged["overview"] and any(value  for value in final_merged["overview"].values()))) or ("founder" in final_merged and final_merged["founder"]):
                    empty_data = False


            overviewToPpt = deepcopy(final_merged)
            if empty_data:
                overviewToPpt = {}
            
            if not ppt_found_flag:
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
                    # call to mongo store
            elif data_dict["channel"] in ["SFB"] and "classifier" in data_dict and data_dict["classifier"] in ["overview"]:
                return json.dumps(final_merged)

            swot_json = self.sendSWOT(kable_source, summary_link, mongo_result, socket_id, mongo_compnay_name, data_dict, req_obj_dict, ppt_found_flag)
            if data_dict["channel"] in ["SFB"] and "classifier" in data_dict and data_dict["classifier"] in ["swot"]:
                return json.dumps(swot_json)

        except:
            print traceback.format_exc()
        return json.dumps({})

    def bloombergMerger(self, final_merged ):

        if "bloomberg" in self.thread_dict and self.thread_dict["bloomberg"]:
            blmbrg_data = self.thread_dict["bloomberg"]
            if "overview" not in final_merged:
                final_merged["overview"] = {}
            for b_k, b_v in blmbrg_data.items():
                if b_k in final_merged["overview"] and not final_merged["overview"][b_k] and b_v:
                    final_merged["overview"][b_k] = b_v
        return final_merged

    def getSummerizedSwot(self, swot_json):
     
        try:
            if "swot" in swot_json and swot_json["swot"]:
                for swot_k, swot_val_list in swot_json["swot"].items():
                    if swot_val_list:
                        new_val_list = []
                        for val_dict in swot_val_list:
                            if "Description" in val_dict and val_dict["Description"]:
                                new_val_dict = deepcopy(val_dict)
                                ratio = 0.5
                                
                                if len(val_dict["Description"].split(".")) > 2:
                                    ratio = 0.2
                                    
                                new_val_dict["Description"] = self.summarize_obj.run(val_dict["Description"], ratio)
    
                                new_val_list.append(new_val_dict)
                        swot_json["swot"][swot_k+"_summarized"]  = new_val_list
        except:
            print "Exception in getSummerizedSwot", traceback.format_exc()
        # return json.dumps(swot_json, indent = 4)
        return swot_json
                
        
    def sendSWOT(self, kable_source, summary_link, mongo_result, socket_id, mongo_compnay_name, data_dict, req_obj_dict, ppt_found_flag):
        swot_json = {}
        swot_db = False
        if not mongo_result[self.config["swot_collection"]]:
            print "\n\t\t Function called for extractiion swot data from sources."
            swot_json = self.swot_obj.scrapSWOTKable(self.summary_dict, summary_link, kable_source)
            swot_json = self.getSummerizedSwot(deepcopy(swot_json))
            print "SWOT extraction is over"
        else:
            swot_db = True
            swot_json = mongo_result[self.config["swot_collection"]]

        if all(len(value)==0 for value in swot_json["swot"].values()):
           swot_json = {}
    
        if not ppt_found_flag: 
            data_for_ppt = {
                    "data" : swot_json,
                    "ppt_name" : data_dict["timestamp"],
                    "tab_label" : "swot",
                    "channel" : req_obj_dict["channel"],
                    "socket_id" : socket_id,
                    "req_obj_kable" : req_obj_dict["req_obj_kable"],
                    "req_obj_iv" : req_obj_dict["req_obj_iv"],
                    "req_obj_discover" : req_obj_dict["req_obj_discover"]
                    }
            self.gm_client.submit_job(str(self.worker_names["tata_ppt"]), json.dumps(data_for_ppt), background= True)
            
        if swot_json and not all(len(value)==0 for value in swot_json["swot"].values()):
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
    # print OverviewSWOTCaller().getSummerizedSwot({"sources": ["https://intelligence.kable.co.uk"], "swot": {"strengths": [{"Description": "Genpact\u2019s wide service offerings enable it to enhance its scalability to cater to the distinctive requirements of its clientele. The company offers a range of enterprise general and administrative, industry-specific and technology services that concentrate on the transactional, managerial, reporting and planning needs of its clients. The company provides business process management services to a variety of industries including automotive, banking and financial services, chemicals and specialty products, CPG and retail, healthcare-payer, healthcare-provider, hi-tech and electronics, insurance, manufacturing, oil and gas and energy, pharmaceuticals, and transportation and logistics industry. With broad industry domain expertise, the company provides most suitable solutions for the specific process requirements of its clients. The service portfolio of the company includes finance and accounting, procurement and supply chain, collections and customer service, human resource services, content services, IT infrastructure services, enterprise application services, analytics and research, risk management services, reengineering, insurance operational solutions, banking operational solutions, investment management, healthcare operational solutions, pharmaceutical operational solutions, retail and CPG operational solutions and automotive operational solutions. Such a broad service offerings drives the company\u2019s top-line performance.", "Sequence": "2", "Type": "Strengths", "Id": "267803", "Title": "Wide Range of Services"}, {"Description": "Genpact\u2019s strong client base has built its brand equity and helped the company in establishing itself as a leading provider of business process management and services, ensuring its future business prospects. The company succeeded in providing the clients\u2019 needs and requirements effectively. GE has been the company\u2019s loyal client since inception and accounted for 18.7% of its total revenue in FY2015. Currently, the company provides services to most of the GE\u2019s business units such as GE capital, aviation, energy management, oil and gas, renewables, healthcare, power and water, transportation, digital and corporate. The company offers services to over 700 clients spread across different industries and geographies. The company generated approximately US$2 billion revenue from global clients in 2015, which accounted for 81.3% of the its total revenue. Genpact offers services to nearly one fifth of the Global Fortune 500 companies which include Citigroup, GE, AstraZeneca, Nissan, Walgreens, Heineken, Honeywell, Merck, Wells Fargo, Boeing and GlaxoSmithKline. In FY2015, top 10 clients accounted for 36.9% of the company\u2019s total revenue. Therefore, strong client base helps the company in attracting larger business, while improving its top-line performance.", "Sequence": "2", "Type": "Strengths", "Id": "280359", "Title": "Strong Client Base"}, {"Description": "Genpact recorded a strong operating performance in FY2015, during which it recorded revenue of US$2.5 billion, with an annual growth of 8%, at a CAGR of 11.4% during FY2011-2015. The increase was primarily a result of growth in business process outsourcing services and depreciation of foreign currencies against the US dollar. The company\u2019s operating margin was 13.2% in FY2015, which was marginally higher than its operating margin of 13% in FY2014. Its return on equity (ROE) was 18.4% during the review period, significantly higher than its ROE of 14.9% in the previous year. A strong operating performance helps enhance investor confidence and improve the company\u2019s growth prospects.", "Sequence": "3", "Type": "Strengths", "Id": "280361", "Title": "Strong Operating Performance"}], "threats": [{"Description": "Genpact operates in a highly competitive, fragmented and dynamic market. It faces competition from firms that offer products and services similar to those being offered by the company. In addition, the company also competes with its clients\u2019 in-house capabilities to perform competitive functions. Genpact competes on factors such as customer relationships, service quality, price, breadth and depth of process and technology expertise, global delivery capabilities, knowledge of industries served and marketing and sales capabilities. Few of the competitors of the company are large companies with greater financial and other resources than Genpact. The company\u2019s key competitors include Wipro Limited, Tata Consultancy Services Limited, Infosys Limited, Accenture Plc, Bayer Business Services GmbH, and ExlService Holdings, Inc. Rising competition could make it difficult for the company to attract and retain customers and the market share of the company could be severely affected. Intense competition could have negative impact on the company\u2019s operations as any failure to compete effectively in areas such as pricing, services and quality could negatively impact the revenue and overall performance of the company.", "Sequence": "2", "Type": "Threats", "Id": "20656", "Title": "Intense Competition"}, {"Description": "Unfavorable changes in foreign currency exchange rates are likely to increase the expenses for the company. Genpact has operations in 25 countries and recorded 87.6% of its total sales from international customers during FY2015. The non-US$ currencies\u2019 such as INR, AUD, CNY and JPY appreciation over US$ or vice versa could incur additional costs to the company, as well as increase capital expenditures in US$ terms. This may impact the company's competitive position against its close competitors such as Wipro Limited and Infosys Limited, in turn affecting its profitability.", "Sequence": "2", "Type": "Threats", "Id": "22376", "Title": "Foreign Currency Fluctuations"}, {"Description": "The technology market is subject to rapid changes, and, to compete effectively, the company must continually introduce new products that achieve market acceptance. The IT enabled communication equipment industry is characterized by fast technological changes, evolving industry standards, changing market conditions and frequent new product and service introductions and enhancements. The introduction of products using new technologies or the adoption of new industry standards can make the existing products or products under development obsolete or unmarketable. In order to remain competitive and in order to increase its sales, the company needs to adapt to the rapidly changing business environment.", "Sequence": "6", "Type": "Threats", "Id": "12816", "Title": "Rapidly Changing Technology"}], "opportunities": [{"Description": "Strategic acquisitions will expand the market reach of the company, which in turn will drive its top-line performance. In September 2015, the company signed an agreement to acquire Endeavour Software Technologies Private Limited, a mobile digital solutions provider in Austin, Texas and Bangalore, India. This acquisition will expand the company\u2019s operations in the US and India. This will also add mobile consulting, architecture and design, implementation, and testing services to the company\u2019s service portfolio. Earlier, in August 2015, the company acquired the U.K. OpenWealth platform from Citibank, N.A. for a value of US$3.4 million. This acquisition will set up the company\u2019s presence in wealth platform market. Such acquisitions will strengthen the company\u2019s portfolio of information technology consulting services and are likely to enhance Genpact\u2019s business across the US and the UK. ", "Sequence": "1", "Type": "Opportunities", "Id": "267808", "Title": "Strategic Acquisitions "}, {"Description": "Strong business partnerships can help companies to benefit from synergies. Genpact has collaborated with several companies to support its development. In April 2016, the company collaborated with BPI Technologies Corporation to offer gross-to-net sales (GTN) automation services across forecasting, price impact modeling, data validation, accrual management, and reconciliation functions to biotech, pharmaceutical and medical device companies. In February 2016, the company announced that it would partner with NASCO to offer digital solutions to the US healthcare market. In December 2015, the company partnered with Arria NLG to change the way of how financial services companies, banks, and other enterprises leverage automation and execute complex business reporting processes. These partnerships can support the sharing of best practices, reduce expenses and ensure that contract deadlines are met.", "Sequence": "1", "Type": "Opportunities", "Id": "280360", "Title": "Business Expansion Initiatives"}], "weaknesses": [{"Description": "The declining cash position could be a major cause of concern to the company. As of December 2015, the company had cash and short term investments of US$452.7 million compared to US$463.5 million in the previous year, representing an annual decline of 2.3%. Furthermore, the cash and short term investments declined by 19.4% from FY2013 to FY2014. This resulted in the company recording negative cash flow from financing and investing activities of US$319.4 million in FY2015. Therefore, declining cash position illustrates the company\u2019s failure to secure capital requirements.\n", "Sequence": "3", "Type": "Weaknesses", "Id": "267806", "Title": "Declining Cash Position"}]}, "summary": "Genpact is a provider of business processes management services. Strong operating performance, wide range of services and strong client base are its key strengths, even as declining cash position remains an area of concern. Going forward, foreign currency fluctuations, rapidly changing technology and intense competition may affect the company\u2019s business and profitability. However, strategic acquisitions and business expansion initiatives may present new growth opportunities for the company."})
    OverviewSWOTCaller().gm_worker.work()   
    # except:
        # pass
        # SocketConnection().disconnect()