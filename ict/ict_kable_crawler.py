import requests
import json
import sys
import gearman
import traceback
import os
import re
import time
import redis
import pickle
import re
import pymongo
from bs4 import BeautifulSoup
from gearman import PRIORITY_HIGH
from ict.ict_data_transformation import IctDataTransformation
from common.mongo_get_store import MongoGetStore
from ict.dataToDisplay import DisplayData
from common.get_proxy import GetProxyClass


class Helper(object):
    def __init__(self):
        super(Helper,self).__init__()
        with open("./web/config.json") as filename: self.config = json.load(filename)
        self.proxy_dict = GetProxyClass().getProxy()
        self.redis_obj_sessions = redis.StrictRedis(host='localhost', port=6379, db=9)
        self.current_milli_time = lambda: int(round(time.time() * 1000))

    def sourceSessionObject(self,source_name):
        source_session = ""
        login_obj = {}
        if self.redis_obj_sessions.exists("LOGIN_REQ_OBJECTS"+"_"+str(source_name.upper())):
            login_obj = json.loads(self.redis_obj_sessions.get("LOGIN_REQ_OBJECTS"+"_"+str(source_name.upper())))
        if (not login_obj) or (login_obj and self.current_milli_time() - int(login_obj["timestamp"]) >= 270000):
            try:
                login_job = self.gm_client.submit_job(str(self.config["login_request"]), json.dumps(source_name),priority=PRIORITY_HIGH)
                login_obj = json.loads(login_job.result)
            except Exception:
                self.gm_client.submit_job(str(self.config["login_request"]), json.dumps(source_name),background = True)
        if login_obj and login_obj["session"]:
            source_session = pickle.loads(login_obj["session"])
        del login_obj
        return source_session

    def requestHandler(self,source_name,url,timeout=10,headers={},params={},type_json=False,session_obj_needed=False):
       source_req_obj = self.sourceSessionObject(source_name) if session_obj_needed else requests
       hostname = url.split("//")[-1].split("/")[0].split('?')[0].split(':')[0]
       request_status = 400
       if url.startswith("http:") or url.startswith("https:"):
           try:

               if headers and params:
                   response = source_req_obj.get(url,proxies=self.proxy_dict,headers = headers,params = params,timeout= timeout)
               elif params:
                   response = source_req_obj.get(url,params = params,proxies=self.proxy_dict,timeout= timeout)
               elif headers:
                   response = source_req_obj.get(url,proxies=self.proxy_dict,headers = headers,timeout= timeout)
               else:
                   response = source_req_obj.get(url,proxies=self.proxy_dict,timeout= timeout)
               request_status = response.status_code
           except Exception:
               response = {} if type_json else ""
       else:
           t1_link,t2_link  = "http://"+url,"https://"+url
           try:
               if headers and params:
                   response = source_req_obj.get(url,proxies=self.proxy_dict,headers = headers,params = params,timeout= timeout)
               elif params:
                   response = source_req_obj.get(url,proxies=self.proxy_dict,params = params,timeout= timeout)
               elif headers:
                   response = source_req_obj.get(t1_link,proxies=self.proxy_dict,headers = headers, timeout= timeout)
               else:
                   response = source_req_obj.get(t1_link,proxies=self.proxy_dict,timeout= timeout)
               request_status = response.status_code
           except requests.exceptions.InvalidURL:
               hostname,request_status,response = self.requestHandler(source_name,t2_link,timeout,headers,type_json,session_obj_needed)
           except requests.exceptions.Timeout:
               hostname,request_status,response = self.requestHandler(source_name,t2_link,timeout,headers,type_json,session_obj_needed)
           except Exception:
               response = response = {} if type_json else ""
       try:
           if response:
               if type_json:
                   response = response.json()
               else:
                   response = response.content
       except Exception:
           response = {} if type_json else ""
       return hostname,request_status, response


class IctKableCrawler(Helper):

    def __init__(self):
        print "\nInside ICT Kable Crawler....."
        super(IctKableCrawler,self).__init__()
        self.mongo_obj = MongoGetStore()
        self.company_search_link  = "http://technology.globaldata.com/ict-client-prospector/ClientProspectorQuery"
        self.ict_data_transformation = IctDataTransformation()
        self.display_data = DisplayData()
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        with open('./ict/ict_flat_new.json','r') as json_d:
            self.json_data = json.load(json_d)
        self.client = pymongo.MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
        self.ict_raw_coll = self.client['tata_crawlers_data']['kable_ict']

        self.gm_client = gearman.GearmanClient([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker = gearman.GearmanWorker([ str(self.config["gearmanip"]) + ":" + str(self.config["gearmanport"]) ])
        self.gm_worker.register_task("ict_kable", self.ictKableCrawler)
        self.coll_name="kable_ict_data"
        self.customised_cols = "TPMblP_MSec,EITBP_SW,TPENP_SNMP,TPGITP_StoV,TotalEmployees,RevenuUSDMillion,TPCCP_Cbuc,TBP_SDWAN,TPSSP_MA,SBAaTP_Othr,TBP_FV,EISP_SI,TPMblP_MTEM,Linkedin,WOSignin,TPIOTP_A,TPEAP_VS,TPITSBP,TPIoTP_PCel,TPGITP_SerV,TPITSBP_SI,TPSSP_ITSM,TPCldP_Paas,TPIoTP_NS,TPBIP_Smc,DisplayRevenue,CompanyPublishDate,TBP_NS,TPCCP_Fibbr,SBAaTP_IM,TPPROP_GR,TPDCV_P,SectorId,TPENP_PEPL,Subsidary,TPIoTP_EIPlt,TPSSP_VF,TPENP_WOA,TPADMP_DevM,EITBP_Com,SampleID,TPIoTP_Prwir,YahooFinance,TPADMP_Bpm,ITCSP_SC,TPADM_C,LOBFP_PPO,ITCSP_TEOC,TPITSBP_HDCS,PrimaryIndustrySectorId,OITFP_App,LinkedInITContacts,TPSrtyP_FPTS,TPNTW_P,TPBIP_DW,Twitter,TPBIP_ArtIP,TPEA_P,TPMblP_MDM,Website,TPSOP_Srv,TPSSP_WSec,EITBP_Srv,TPEA_C,ICTSpendId,TPNTW_C,TPBIP_Bdp,TPENP_DES,TPENP_PMNS,TPNSP_WANAO,TPENP_ADC,ITSD_Total,TPPROP_SD,ITBAP_EUC,TPCldP_Clm,TPGITP_Coloc,TPENP_CDN,HBAP_DLTC,TPCld_P,city,TPSrty_C,TPNSP_MPLS,TPCLCM_C,TPADMP_Ism,TPDAN_P,TPCldP_HC,OITFP_SSHD,TPSrtyP_ETDR,RevenueYear,SBAaTP_ITMS,TIBSP_Dpt,TPGITP_Mss,SBAP_SWVSC,ITBAP_Mnt,TPSOP_OE,TBP_MC,CompanyClassification,TPSOP_ICS,TPEAP_SCM,TPENP_AES,TPGITP_Sds,TPSrtyP_ApSec,TPGITP_Shos,TPITSBP_Othr,TPSSP_SMSec,TPSSP_Sec,Facebook,TPGITP_webhs,TPGITP_Dedhst,EISP_SO,TPMblP_MTM,TPSOP_ISI,OS_App,TPENP_Dcs,TPGITP_Aphst,TPITSBP_SS,TPSOP_EDM,TPIoTP_NFC,SBAP_SaaS,Strategy,EITBP_Con,HBAP_Srvs,TPIoTP_CAP,TickerSymbol,TPENP_ELAN,TBP_MHIPPBX,TPMblP_MAPM,TPSrty_P,HBAP_Othr,TPCcmP_Tcd,HBAP_NCE,HBAP_Scrt,SBAaTP_Scrt,TPBIP_BI,TPSSP_Bus,TPSSP_MSec,TPENP_WavS,TPDAN_C,TPSrtyP_NASec,ITCSP_DRBCP,TPPROP_LET,LOBFP_HRL,TIBS_LOB,ICTUsers,TPCCP_Voip,TPIoTP_RTLT,CompanyUrlNode,TPIOT_C,TPIoTP_IMSec,TPGITP_Flhyb,SBAP_SWL,TPSrtyP_DSec,GoogleFinance,TPENP_CES,OS_Inf,ITBAP_Net,EISP_Telco,OITFP_Inf,SBAaTP_EA,OS_SSHD,TPCLCM_P,TPIoTP_AIDMT,SBaTP_CS,TPSOP_CA,SBAP_Othr,IITB_P,TPSSP_DDOS,SBAP_SDNSDWAN,TPEAP_HRM,TPCcmP_Mds,SBAaTP_SWInf,TPMblP_MMob,OS_OLH,TPSrtyP_EPS,TPSSP_MDR,OITFP_Mnt,FITB_P,FITB_C,CompanyName,TPDCV_C,TPADMP_PM,TPIoTP_TRFID,TPMbl_P,LOBFP_SMCR,TPENP_SDWAN,TPPROP_EII,ITCSP_Othr,TPCCP_Tmc,TPEAP_Fin,EndDate,TPGITP_Conhc,zip,EmployeesId,ITBAP_Com,TPCld_C,TPBIP_Cmld,TPCldP_Iaas,TPIoTP_GS,TPCCP_Uni,TPGITP_desV,TPEAP_CM,TPCCP_DInll,TPCC_P,HBAP_MD,TBP_Other,TPITSBP_AS,TPSSP_CS,TPSrtyP_UTMP,TPENP_BS,ITBAP_DC,Url,TPADM_P,ITSD_Inf,OS_Mnt,AddressLine1,EITBP_Otr,TPPROP_CFFO,TPENP_SDSWan,EventType,TPCcmP_Hpc,TBP_CS,TPADMP_CntIn,TPSrtyP_Con,TPEAP_ERP,TPCldP_Saas,TPIoTP_LPW,TPCldP_PC,EmployeesPage,EITBP_HW,LOBFP_RD,TPGITP_Dcs,TPIoTP_SHR,TPEAP_CRM,TPEAP_OP,TPCldP_Ml,TPITSBP_DSUS,TPSSP_MnSc,TPEAP_PLM,EISP_ITS,state,TBP_BB,ITCSP_SPDC,EISP_CF,Id,TPMbl_C,TPADMP_Lfcyc,TPCcmP_Mps,TPENP_CNHW,TPCldP_Cmp,ITSD_SSHD,OITBP_RESA,GeographicCoverage,RevenueId,LOBFP_FA,TPPROP_BOF,OITBP_ENITP,TPIoTP_PrSat,TPCC_C,ITBAP_SD,TPENP_WBS,TPPROP_Price,EISP_LRTP,EITB_P,TPITSBP_SPS,country,TPPROP_CSSQ,HBAP_Strg,TPIoTP_SCADA,TPIoTP_SS,Sector,GeographyId,ITSD_App,EISP_TV,ITBAP_App,TPGITP_NetV,TPCCP_IPCon,ITSD_ITMnt,TPMblP_MCM,TPSSP_IM"



    def searchCompanyData(self, intermediate_res = {}, companyName = "" , company_id = "", comp_id = ""):
        try:
            jsonFormat = {}
            jsonFormat_raw = {}
            if intermediate_res:
                companyList = intermediate_res['ClientProspectors']
                companyData = {}
                for company in companyList:
                    if company['ClientProspectorProperties']["CompanyId"] == str(company_id) :
                        companyData = company['ClientProspectorProperties']
                        if companyData: break
                if not companyData:
                    print "\n No Data Found for company : ", companyData
                if companyData:
                    jsonFormat_raw = companyData
                    for key in self.json_data:
                        if key in companyData:
                            jsonFormat.setdefault(key,self.json_data[key])['budget_numerical'] = companyData[key]
        except Exception as e:
            print "\n Error in ICT searchCompanyData : ", traceback.format_exc()
        return jsonFormat,jsonFormat_raw

    def scrap(self, pageNo = "", companyName = "", company_id = "",comp_id = ""):
        try:
            jsonFormat = {}
            jsonFormat_raw = {}
            url = "https://technology.globaldata.com/ict-client-prospector/ProspectorDetails?Id=" + company_id
            kable_req_obj = self.sourceSessionObject("kable")
            response = kable_req_obj.post(url)
            if response.status_code == 200:
                jsonFormat_raw = response.json().get('Prospector',{})
                if jsonFormat_raw:
                    self.ict_raw_coll.update({"pid":company_id},{"kable_id":jsonFormat_raw.get('UrlNode',''),"ict_data":jsonFormat_raw,"crawled_timestamp":int(time.time()),"pid":company_id},upsert=True)
                for key in self.json_data:
                    if key in jsonFormat_raw:
                        jsonFormat.setdefault(key,self.json_data[key])['budget_numerical'] = jsonFormat_raw[key]

            # company_search_param = {
            #                             "DimensionIdNumber" : "",
            #                             "AppliedDimensions" : "",
            #                             "SearchTerms" : "",
            #                             "SearchByExactWord ": False,
            #                             "ExpandMore" : "",
            #                             "ReturnContracts" : False,
            #                             "PageNumber" : "",
            #                             "RecordsPerPage": "",
            #                             "SortKeyName": "",
            #                             "SortDirection": "",
            #                             "Filters ": "",
            #                             "CompareFilters ": "",
            #                             "EqlExpression": "",
            #                             "ItEventsRequired" : False,
            #                             "MyprospectorId" : "",
            #                             "GraphList" : False,
            #                             "SortDirection":"Descending",
            #                             "SortKeyName": "fITB_P",
            #                             "CompanyIds":company_id,
            #                             "CustomizedColumns": self.customised_cols
            #                         }
            # intermediate_res = {}
            # companyName = companyName.lower()
            # company_search_param["SearchTerms"] = companyName
            # company_search_param["PageNumber"] = pageNo
            # _,status_code,intermediate_res = self.requestHandler("kable",self.company_search_link,30,{},company_search_param,True,True)
            # jsonFormat ,jsonFormat_raw= self.searchCompanyData(intermediate_res, companyName ,company_id, comp_id)
        except Exception as e:
            print "\n Error in ICT scrap : ", traceback.format_exc()
        return jsonFormat,jsonFormat_raw

    def dataCheckStatus(self, data):
       status = False
       if isinstance(data,list) and [each for each in data if each.get('y','')]:status=True
       if isinstance(data,dict ) and {key:val for key,val in data.items() if val.get('value','') or [each.get('value') for each in val.get('subSegment',{}) if each.get('value')]} : status=True
       return status

    def ictKableCrawler(self, job, gearman_job):
        json_data = json.loads(gearman_job.data)
        data_Visualize_dict = {}
        json_data["crawler_type"] = "ict"
        re_crawl = True
        json_data["crawler_name"] = "kable"
        json_data["fresh_data"] = False
        json_data["module_name"] = "ict"
        unique_id = json_data["unique_id"]
        timestamp = json_data["timestamp"]
        company_dict = json_data["company_data"]
        company_name , company_id = "" , ""
        kable_id = json_data["company_data"][0].get("site_link",{}).get("kable","")
        crawler_data = {"crawled_timestamp": timestamp, "source_name" : "", "collection_name" : self.config["ict_collection"],"company_id" : "","company_name" : "", "company_data" : {}}
        json_data["data"] = {}
        original_company_name = ""
        comp_id = ""
        ppt_found_flag = json_data.get("ppt_found", False)
        data_kable_excel_dict = {}
        if json_data["company_data"]:
            if "company_name" in json_data["company_data"][0]: original_company_name = json_data["company_data"][0]["company_name"]
            if "id" in json_data["company_data"][0]: comp_id = str(json_data["company_data"][0]["id"])
            crawler_data = {"crawled_timestamp": timestamp, "source_name" : "kable", "collection_name" : self.config["ict_collection"],"company_id" : comp_id,"company_name" : original_company_name, "company_data" : {}}

        dataToVisualise = {
            "byChannel" : [] ,
            "byFunction" : [] ,
            "bySegment" : {},
            "source_link" : []
        }
        json_data["fresh_data"] = True

        try:
            if "company_data" in json_data:
                company_dict = json_data["company_data"]
                if company_dict and company_dict[0]:
                    page_number = str(company_dict[0].get('result_page',1))
                    company_name = str(company_dict[0].get('search_term',''))
                    company_id = str(company_dict[0].get('pid',''))
                    SFAccountName = str(company_dict[0].get('SFAccounts_Name',''))
                    if "company_name" in company_dict[0] and company_dict[0]['company_name']:
                        query_name = str(company_dict[0]['company_name']).lower().strip()
                        # source = "http://technology.globaldata.com/ict-client-prospector/#/prospectorDetails?q=" + query_name + "&n=" + company_id
                        source = "https://technology.globaldata.com/prospector/details?id={}&p=1&r=20&key=fITB_P&order=Descending".format(company_id)
                    else:
                        source = "Kable"
                print "company name :",query_name

                data_from_mongo = self.mongo_obj.getKableExcelData(SFAccountName)
                if data_from_mongo:
                    total_value = data_from_mongo['ICT budget 2018 (US$m)'] if data_from_mongo['ICT budget 2018 (US$m)'] else ''
                    if total_value:
                        total_value = round(float(total_value),2)
                    data_kable_excel_dict["byFunction"]= [{'name': k.replace('(US$m)','').strip(),'value':str(round(float(v),2)) if v else '','y':str(round((round(float(v),2)/total_value)*100,2)) if v and total_value else ''} for k,v in data_from_mongo.get('By function',{}).items()]
                    data_kable_excel_dict["byChannel"] = [{'name': k.replace('(US$m)','').strip(),'value':str(round(float(v),2)) if v else '','y':str(round((round(float(v),2)/total_value)*100,2)) if v and total_value else ''} for k,v in data_from_mongo.get('By channel',{}).items()]
                    bySegmentDict = [{'name': k.replace('(US$m)','').strip(),'value':str(round(float(v),2)) if v else ''} for k,v in data_from_mongo.get('By Segment',{}).items()]
                    bySegmentDict = {each.get('name',''): {'subSegment' : [] ,'value': each.get('value','')} for each in bySegmentDict}

                    data_kable_excel_dict["byFunction"].append({"name":'Total ICT Expenditure',"y":total_value})

                    keys_to_pick = {'Network and communications':'Communications services','Hardware (including Cloud IaaS)':'Hardware','Software (including Cloud SaaS)':'Software','Consulting':'Consulting','ICT services':'IT services','Other':'Other'}
                    keys_mapping = {'Hardware (including Cloud IaaS)':'Hardware','Software (including Cloud SaaS)':'Software (By Segment)','ICT services':'ICT Services'}
                    temp = {}
                    for key,value in bySegmentDict.items():
                        temp[keys_to_pick.get(key,'')] = value
                        subSegment_key = keys_mapping.get(key,'') if key in keys_mapping else key
                        temp[keys_to_pick.get(key,'')]["subSegment"] = [{'name': k.replace('(US$m)','').strip(),'value':str(round(float(v),2)) if v else ''} for k,v in data_from_mongo.get(subSegment_key,{}).items()]
                
                    data_kable_excel_dict["bySegment"] = temp
                    if not self.dataCheckStatus(data_kable_excel_dict["byFunction"]): data_kable_excel_dict["byFunction"] = []
                    if not self.dataCheckStatus(data_kable_excel_dict["byChannel"]): data_kable_excel_dict["byChannel"] = []
                    if not self.dataCheckStatus(data_kable_excel_dict["bySegment"]): data_kable_excel_dict["bySegment"] = {}
                    else : byFunction_data_found_status = True
                    byFunction_status = self.dataCheckStatus(data_kable_excel_dict["byFunction"])
                    byChannel_status = self.dataCheckStatus(data_kable_excel_dict["byChannel"])
                    bySegment_status = self.dataCheckStatus(temp)
                    data_kable_excel_dict["source_link"] = [data_from_mongo['ICT Link 1']] if data_from_mongo['ICT Link 1'] else []
                    json_data["kable_excel_data"] = True
                if not any(data_kable_excel_dict.values()):
                    print "\nData not found in Excel DB."
                    jsonFormat_mongo = self.mongo_obj.getKableRawData(kable_id)
                    jsonFormat,jsonFormat_raw = {}, {}
                    if jsonFormat_mongo:
                        print "Found Kable Raw Data from ICT DB"
                        if not int(time.time())-int(jsonFormat_mongo.get('crawled_timestamp',0)) >=2592000:
                            re_crawl = False
                            jsonFormat_mongo = jsonFormat_mongo["ict_data"]
                            jsonFormat = {}
                            jsonFormat_mongo = {re.sub(r'^P_','',key): jsonFormat_mongo.pop(key) for key in jsonFormat_mongo.keys()}
                            for key in self.json_data:
                                if key in jsonFormat_mongo:
                                    jsonFormat.setdefault(key,self.json_data[key])['budget_numerical'] = jsonFormat_mongo[key]
                    if company_id and re_crawl:
                        print "Crawling--->", company_id
                        jsonFormat,jsonFormat_raw = self.scrap(page_number,company_name,company_id,comp_id)
                    if jsonFormat:
                        data_to_dump={"crawled_timestamp": timestamp,"collection_name":self.coll_name,"company_id":comp_id,"company_name":original_company_name,"company_data":jsonFormat,"source_name":"kable"}
                        self.mongo_obj.storeCompanyData(data_to_dump)
                        if not kable_id:
                            kable_id  = jsonFormat_raw.get('UrlNode','')
                            if 'site_link' in json_data["company_data"][0]:json_data["company_data"][0]["site_link"]["kable"] = kable_id
                            else:json_data["company_data"][0]['site_link']={"kable":kable_id}
                        processed_dict = self.ict_data_transformation.main(jsonFormat)
                        data_Visualize_dict = self.display_data.main(processed_dict,source)
                data_Visualize_dict = {k: data_kable_excel_dict[k] if data_kable_excel_dict.get(k,{} if k=="bySegment" else [])  else data_Visualize_dict.get(k,{} if k=="bySegment" else [])  for k in ["byFunction","byChannel","bySegment","source_link"]}
                if ("byChannel" in data_Visualize_dict and not data_Visualize_dict["byChannel"]) and ("byFunction" in data_Visualize_dict and not data_Visualize_dict["byFunction"]) and ("bySegment" in data_Visualize_dict and not data_Visualize_dict["bySegment"]):
                    data_Visualize_dict = {}
                    print "no data found"
                if data_Visualize_dict:
                    company_data ={"ict@#@upvote:0@#@downvote:0@#@net_result:0@#@id:" + str(timestamp) + "_kable" : data_Visualize_dict}
                else:
                    company_data = {}
                crawler_data = {"crawled_timestamp": timestamp, "source_name" : "kable",
                                "collection_name" : self.config["ict_collection"],"company_id" : comp_id,
                                "company_name" : original_company_name,
                                "company_data" : company_data}
        except Exception as e:
            print "\n Error in ICT main : ", traceback.format_exc()
            print "ERROR !!! data not sent"
        json_data["data"] = crawler_data["company_data"]
        self.gm_client.submit_job("ict_accumulator", json.dumps(json_data), background= True)
        print "Data to Accumulator----->"
        return json.dumps({})

if __name__ == "__main__":
    IctKableCrawler().gm_worker.work()
