# -*- coding: utf-8 -*-
import re, regex, json, os
from datetime import datetime
from dateutil.relativedelta import relativedelta
from date_extractor import DateExtractor
from pymongo import MongoClient
from itertools import compress
# import many_stop_words
from nltk.corpus import stopwords
from copy import deepcopy
import time
import pandas as pd

class FeatureExtractor(object):
    """docstring for FeatureExtractor."""
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.date_obj = DateExtractor()
        self.remove_words = set(stopwords.words('english'))
        self.remove_words = [each for each in self.remove_words if each not in \
        ['before','won', 'more','after', 'than', 'who', 'what', 'this']]
        # if self.config["mongo_security_flag"] :
            # uri = "mongodb://asmi:" + urllib.quote("6@62MmkgS") + "@115.110.89.124:27003/?authSource=admin"
        uri = "mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db"
        self.client = MongoClient(uri)
        self.sfdc_database = self.client.tata_sfdc_data
        self.projection = {"_id" : 0}
        self.op_word_mapping = {
            'and_greater': [
                'minimum', 'minimum of', 'min', 'min of', 'grtr', 'greater',
                'and greater', 'greater than', 'greater thn', 'hghr', 'higher',
                'higher thn', 'higher than', 'more than', 'more thn', 'above', 'abov',
                'not below', 'not lesser than', 'not less than', "more than equal to"
            ],

            'or_greater': [
                'or greater', 'or more', 'or above', 'or abov', 'or higher',
            ],

            'and_lesser': [
                'within', 'less than', 'not grtr than', 'not grtr thn',
                'not greater than', 'not greater thn', 'lower', 'lower thn',
                'not higher than', 'maximum', 'max', 'below', 'upto', 'up to', 'under',
                'till', 'not above', 'not abov', 'not more than', 'not more thn',
                'and less', "less than equal to"
            ],

            'or_lesser': [
                'or lesser', 'and lesser', 'and below', 'or below', 'or less',
            ],
            'equal_to': ['equal to']
        }
        _dict = {}
        for op in self.op_word_mapping:
            for i in self.op_word_mapping[op]:
                _dict[i] = op
        self.op_word_mapping = _dict

    def extractAccountInfo(self, query, feature_found):
        replace_words = []
        asked_info = {"Account_Owner__c":["account manager", "manager",\
        "account owner", "account managers", 'who', 'account owners'], \
        "Opportunity_Owner_Name__c": ["opportunity manager", "opportunity owner",\
        "manages opportunity"], "Name":["account id", "id account", \
        "account number", "accounts", "deal"], "account_rtm":["rtm account", \
        "account rtm", "rtm status", "status account"], \
        "Product_Line_of_Business":["lob", "line business", "line businesses"], \
        "Opportunity_MRC__c":["total mrc", "opportunity mrc", "mrc", "revenue",\
         "sell", "selling", "sold", "profit", "profits"], "Product_Type":["product type", \
         "type products", "kind products", "product", "products"], "Region_GES__c":\
         ["region", "regions", "area", "areas"]}
        feature_found["asked_info"] = []

        try:
            for k, v in asked_info.items():

                if k == "Region_GES__c" and feature_found.get("region", ""):
                    continue
                for each in v:
                    # common_words = list(set(query.split()) & set(each.lower().split()))
                    # if "account" in common_words: common_words.remove("account")
                    if " "+each+" " in " "+query+" ":
                        replace_words.append(each)
                        feature_found["asked_info"].append(k)

            if feature_found["asked_info"]:
                for each in replace_words:
                    query = query.replace(each.lower(), "")
        except Exception as error:
            print error, "error in extractAccountInfo"

        return query


    def extractRTM(self, query, feature_found):
        account_rtm = ["Partner","Direct","MES","MECAA","New Logo","Top X"]
        try:
            for each in account_rtm:
                if list(set(each.lower().split()) & set(query.split())):
                    feature_found["account_rtm"] = each
                    break
            if feature_found.get("account_rtm",""):
                query = query.replace(feature_found["account_rtm"].lower(), "")
        except Exception as e:
            print e, " error in extractRTM"

        return query


    def extractLoB(self, query, feature_found):

        lob = ["IPVPN","GMMS","Mobile", "Voice","GTS","Non TCL","GVS",\
            "Engineering","Unified Communications","Wholesale","Fulfillment",\
        "Business Enablement","Wireless","System Integration","GVG","NOC/SOC",\
        "Field Services","GVPN","Data Center","TCBIL","Managed Security Services",\
        "New Technology Introduction","Security","GNS","Service Request",\
        "Performance & SLA Management","NGN","Spares Management","IMS","Link Management"]
        replace_words = []
        try:
            for each in lob:
                matched_words = list(set(each.lower().split()) & set(query.split()))
                if matched_words:
                    if float(len(matched_words))/ float(len(each.lower().split())) > 0.6:
                        feature_found["line_of_business"] = each
                        replace_words.extend(matched_words)
                        break

            if feature_found.get("line_of_business", ""):
                for each_word in replace_words:
                    if each_word in query:
                        query = query.replace(each_word.lower(), "")

        except Exception as error:
            print error, "error in extractLoB"

        return query


    def extractRegion(self, query, feature_found):
        region_list = []
        region = {
            'india': ['ind', 'india', 'indian'],
            'europe': ['eu', 'european union', 'europe'],
            'americas': ['america', 'american', 'americas'],
            'apac': ['apac'],
            'mecaa': ['mecaa']
        }
        try:
            for _region in region:
                region_rx = regex.compile(r'(\b\L<region>\b)', region=region[_region])
                for pat in region_rx.finditer(query):
                    region_list.append([pat.span(), _region])
            has_region = True if region_list else False

            if has_region:
                # if more than one region is mentioned the mongo query by default uses a or
                region_list = [_region[1] for _region in region_list]
                region_filter = {"$regex":"|".join(region_list),"$options":"i"}
                feature_found['region'] = region_filter
            # region = ["India", "Other", "Americas", "Europe", "MENA", "Asia", "EMEA", "APAC"]
            # for each in region:
            #     if each.lower() in query:
            #         feature_found["region"] = each
            #         break
            if feature_found.get("region", ""):
                for each in region_list:
                    query = query.replace(each.lower(), "")
        except Exception:
            print "error in extractRegion"
        return query


    def extractProduct(self, query, feature_found):
        product_type = ["AAN Advanced Reporting","AAN Audit","APO","ATM,\
        Card and Switch Services","Audio Conference","Broadcasting Solutions",\
        "Bulk LNS","CDN","CPE Overlay","CUG Dial OUT","Cisco WebEx CCA",\
        "Clearing Service","Click2RTC","Co branding Tata Communications",\
        "Content","Content Aggregation Management (CAM)","Content Distribution Network",\
        "Content Service","Cross LOB Bundle","DRB","DSX","Data Center Co Location",\
        "Dedicated Collaboration Solutions","Dedicated Ethernet 10 GE",\
        "Dedicated Ethernet Point to Point","EOS Service Point to Point",\
        "EoSecure","Ethernet Hub Setup","Fraud Management Platform","GSC National",\
        "Global Dedicated Ethernet","Global SIP Connect(GSC)","Global UC Connect",\
        "Global VPN","HCC Europe","HPE","Hosted / White Label Conferencing",\
        "Hosted Contact Center (HIPCC)","Hub Global Dedicated Ethernet",\
        "Hub-National Dedicated Ethernet","ICX","IP Telephony & UC","IP Transit",\
        "IP Voice Connect","IPL","IPX New IPX Interconnect","IRS","IT IMS",\
        "ITFS","IZO Internet WAN","IZO SDWAN","Insta Compute","InstaCC",\
        "InstaCC Global","InstaHCM","InstaMEET","InstaOffice","Internet Access Service",\
        "LNS/DID","LTE MRS","Low Latency GDE","Low Latency ME","MCX Mobile Commerce Hub",\
        "MDNS","MRS","MSS SIEM","MVNx","MVOIP","Managed Hosting","Managed LAN and WLAN",\
        "Managed Messaging","Managed SMS Firewall","Managed Security Services",\
        "Managed Storage","Managed Termination","Media Management","Media Solutions",\
        "Mobile Messaging Exchange","Mobile Top Up","Mobile VOIP","MobileVOIP",\
        "Multipoint Ethernet","NPL","National Dedicated Ethernet","Neotel Service",\
        "Off Net Voice","Other","Others","Priority Ethernet","Priority Ethernet Point to MultiPoint",\
        "Priority Ethernet Point to Point","Priority Stretch","Professional Services",\
        "Ready Access","RoamPulse","SCCP","SCCP Farming","SDH Video Connect",\
        "SDX","SMS Hub Enablement","SMS Hubbing","SMS Translation","STP Transit",\
        "Spark","Streaming Audio Service","TCTSL","TTXL Voice","TV Uplinking",\
        "Tata Communications MOVE","Tata Communications w Skype for Business",\
        "Tele Medicine","Tele Radiology","Telepresence","UIFN","VAS","VCIPLC",\
        "VNO Services (CIPRIS)","VSAT","VTS","VTS Outbound & Circuit",\
        "Video Connect","Video Connect OU","Virtual POP","Voice Access Numbers for Jamvee",\
        "Voice Trading Tool Kit","Voice VPN","WGR","Web Conference","Wholesale Calling Plan"]

        feature_found["product_type"] = []
        replace_words = []
        try:
            for each in product_type:
                if each.lower() in query:
                    feature_found["product_type"].append(each)
                    replace_words.append(each)
                else:
                    matched_words = list(set(each.lower().split()) & set(query.split()))
                    if matched_words:
                        if float(len(matched_words))/ float(len(each.lower().split())) > 0.6:
                            feature_found["product_type"].append(each)
                            replace_words.extend(matched_words)

                        elif float(sum(map(lambda x:x in each.lower(), query.split())))/float(len(each.lower().split())) >= 0.8:
                            feature_found["product_type"].append(each)
                            replace_words.extend(matched_words)

            if feature_found.get("product_type", []):
                for each_word in replace_words:
                    if each_word in query:
                        query = query.replace(each_word.lower(), "")

        except Exception as e:
            print e, "error in extractProduct"

        return query

    def extractOpportuntyType(self, query, feature_found):
        opportunity_type = ["New Order"]
        try:
            for each in opportunity_type:
                if list(set(each.lower().split()) & set(query.split())):
                    feature_found["opportunity_type"] = each
                    break

            if feature_found.get("opportunity_type", ""):
                query = query.replace(feature_found["opportunity_type"].lower(), "")

        except Exception as e:
            print e, "error in extractOpportuntyType"

        return query

    def extractOpportuntyStage(self, query, feature_found):
        stage_name = {"Lost":["Closed Dropped", "Closed Lost"], "Duplicate":["Closed Duplicate"],\
        "Won":["Closed Won - Order Accepted","Closed Won – COF Received",\
        "Closed Won – Order Accepted","Closed Won – Order Processing",\
        "Closed Won- Cof Received"], "Opportunities pipeline":["Identified Opportunity","Proposal Sent",\
        "Qualified Opportunity","Short listed","Verbal Agreement"], "total Opportunities":\
        ["Identified Opportunity", "Proposal Sent","Qualified Opportunity",\
        "Short listed","Verbal Agreement"]}
        replace_words = []

        try:
            for key, value in stage_name.items():
                check_val = map(lambda x:x.lower().decode('utf-8') in query, value)
                if any(check_val):
                    feature_found["stage_name"] = {'$in':list(compress(value, check_val))}
                    replace_words.extend(list(compress(value, check_val)))
                    break

                elif key.lower() in query:
                    feature_found["stage_name"] = {'$in':value}
                    replace_words.append(key)
                    break
                # if list(set(each.lower().split()) & set(query.split())):
                #     feature_found["stage_name"] = each
                #     break

            for each in replace_words:
                query = query.replace(each.lower(), "")

        except Exception as e:
            print e, "error in extractOpportuntyStage"
        return query

    def extractDate(self, query, feature_found):
        num = ""
        date_dict = {}
        date_var = ["***", "one", "two", "three", "four", "five", "six", \
        "seven", "eight", "nine", "ten"]
        try:
            query = query.replace('this month', "from 1st of this month till today")
            if 'quarter' in query:
                for ind, each in enumerate(date_var):
                    if each in query:
                        num = str(ind * 3)
                        break
                    else:
                        num = '3'
                query = query.replace("quarter", num+" month")
                query = query.replace(each,"")

            date, query = self.date_obj.extract_data(query)

            fin_date = [each_dic["fin date"] for each_dic in date if each_dic["fin date"]]
            start_date = [ each_dic["start date"] for each_dic in date if each_dic["start date"]]
            date = fin_date + start_date
            if len(date) == 1:
                if any(map(lambda x:x in ['after', 'post'], query.split())):
                    date.append(datetime.strftime(datetime.now(), '%Y-%m-%d'))
                if any(map(lambda x:x in ['before', 'prior', 'till'], query.split())):
                    past_date = datetime.strptime(date[0],'%Y-%m-%d') - relativedelta(years = 2 )
                    date.append(datetime.strftime(past_date, '%Y-%m-%d'))
            # date = list(sum(date, ()))
            date.sort()
            # date = sorted(date, key=lambda x: datetime.strptime(x, '%Y-%m-%d'))
            if date:
                date_dict["$gte"] = date[0]
                date_dict["$lte"] = date[1]

            feature_found["date"] = date_dict
        except Exception:
            print "error in extractDate"
        return query

    def build_agg_query(self, match_dict, asked_attribute):
        query_cond = []
        mongo_query = {"$group":{}}
        try:
            if match_dict:
                query_cond.append({"$match": match_dict})
            for each in self.projection:
                if each in ["Account_Owner__c", "Opportunity_Owner_Name__c", "Product_Type","Region_GES__c", "Name", "Product_Line_of_Business"]\
                and "_id" not in mongo_query["$group"] :
                    mongo_query["$group"]["_id"] = "$"+ each

                if each in ["Opportunity_MRC__c"]:
                    mongo_query["$group"]["SummedQuantity"] = {"$sum":"$"+ each}

            if set(["Account_Owner__c", "Opportunity_Owner_Name__c", "Product_Type", "Region_GES__c", "StageName", "Product_Line_of_Business", "Name"]) & set(match_dict.keys())\
            and "_id" not in mongo_query["$group"]:
                mongo_query["$group"]["_id"] = "$"+ list(set(["Account_Owner__c", \
                "Opportunity_Owner_Name__c", "Product_Type", "Region_GES__c", "StageName", "Product_Line_of_Business", "Name"]) & set(match_dict.keys()))[0]

            elif "_id" not in mongo_query["$group"]:
                mongo_query["$group"]["_id"] = None
                if 'Opportunity_MRC__c' in self.projection:
                    mongo_query["$group"]["SummedQuantity"] = {"$sum":"$Opportunity_MRC__c"}
                else:
                    mongo_query["$group"]["SummedQuantity"] = {"$sum":1}


            if mongo_query:
                query_cond.append(mongo_query)
            # db.getCollection('Deals').aggregate([{"$match":{'Product_Type': {'$in': ['Global VPN']}}}, {"$group":{"_id":"$Account_Owner__c", "sum_mrc":{"$sum":"$Opportunity_MRC__c"}}}, {"$sort":{"sum_mrc":-1}}])
            if any(map(lambda x:x in asked_attribute, ["max", "maximum", "most", "biggest", "largest", "best"])) :
                query_cond.append({"$sort":{"SummedQuantity": -1}})
                query_cond.append({"$limit":1})

            if any(map(lambda x:x in asked_attribute, ["min", "minimum", "least", "worst"])):
                query_cond.append({"$sort":{"SummedQuantity":1}})
                query_cond.append({"$limit":1})

            print query_cond, "obatained mongo query"
        except Exception as e:
            print e, "error in build_agg_query"

        return query_cond

    def build_mongo_query(self, feature_found, agg_flag, asked_attribute, org_query, user_id, query_id):
        result, result_cleaned = [], []
        match_dict = {}
        projection_dict = {}
        format_asked = []
        asked_info_flag = False
        try:
            feature_found = {each:feature_found[each] for each in feature_found if feature_found[each]}
            if any(map( lambda x:x in org_query, ['what', 'which'])) and any(map( lambda x:x in org_query, ['sell', 'sold', 'selling'])):
                if not feature_found.get("product_type", []):
                    feature_found["asked_info"].append('Product_Type')

            if len(set(feature_found.keys()) - set(["asked_info"])) == 1:
                agg_flag = True

            if "region" in feature_found and feature_found["region"]:
                match_dict["Region_GES__c"] = feature_found["region"]

            if "stage_name" in feature_found and feature_found["stage_name"]:
                match_dict["StageName"] = feature_found["stage_name"]

            if "opportunity_type" in feature_found and feature_found["opportunity_type"]:
                match_dict['Opportunity_Type_Category__c'] = feature_found["opportunity_type"]

            if "line_of_business" in feature_found and feature_found["line_of_business"]:
                match_dict["Product_Line_of_Business"] = feature_found["line_of_business"]

            if "product_type" in feature_found and feature_found["product_type"]:
                match_dict["Product_Type"] = {'$in':feature_found["product_type"]}

            if "person_name" in feature_found and feature_found["person_name"]:
                match_dict["Account_Owner__c"] = {"$regex": feature_found["person_name"], "$options": 'i'}
            if "date" in feature_found and feature_found['date']:
                match_dict['LastModifiedDate'] = feature_found['date']

            if "asked_info" in feature_found and feature_found["asked_info"]:
                asked_info_flag = True
                for each in set(feature_found["asked_info"]):
                    self.projection[each] = 1

            if any([True if each in ['Account_Owner__c', 'Product_Type', 'StageName', 'Product_Line_of_Business', 'Region_GES__c']\
            else False for each in match_dict]) and set(['Opportunity_MRC__c']) & set(self.projection):
                agg_flag = True

            if any(map(lambda x:x in match_dict, ['Account_Owner__c'])) and (set(org_query.split())& set(['many', 'number', " count"])):
                self.projection['Opportunity_MRC__c'] = 1
                cursor = self.sfdc_database.Deals.find(match_dict, self.projection)
                format_asked.append("count")
                result = [document for document in cursor if document]

            elif not agg_flag  and match_dict:
                self.projection['Opportunity_MRC__c'] = 1
                cursor = self.sfdc_database.Deals.find(match_dict, self.projection)
                result = [document for document in cursor if document]

            elif agg_flag:
                if set(['many', 'count', 'number']) & set(org_query.split()):
                    format_asked.append("count")
                query_cond = []
                query_cond =  self.build_agg_query(match_dict, asked_attribute)
                cursor = self.sfdc_database.Deals.aggregate(query_cond)

                result = [document for document in cursor if document]

            if not result and match_dict.get("Account_Owner__c", ""):
                del match_dict["Account_Owner__c"]
                match_dict["Opportunity_Owner_Name__c"] = feature_found["person_name"]
                self.projection['Opportunity_MRC__c'] = 1
                cursor = self.sfdc_database.Deals.find(match_dict, self.projection)
                result = [document for document in cursor if document]

            for each in result:
                for key in each:
                    if each[key] == None:
                        each[key] = 'None'
            asked_data = deepcopy(self.projection)
            self.projection = {"_id" : 0}

        except Exception as error:
            print error, "error in build_mongo_query"

        return self.frame_response(result, format_asked, match_dict, asked_data, feature_found, asked_info_flag, user_id, query_id)

    def generateExcel(self, result, user_id, query_id, column_name = {}):
        excel_path = ""
        try:
            prefix = "https://" if self.config["production_server"] else "http://"
            # serverpath = prefix + str(self.config["serverip"]) + ":" + str(self.config["serverport"])
            df = pd.DataFrame.from_dict(result)
            if column_name:
                df = df.rename(columns=column_name)
            if os.path.exists("./web/docs/sfdc") and not os.path.exists("./web/docs/sfdc/proactive"):
                os.makedirs("./web/docs/sfdc/proactive")
            elif not os.path.exists("./web/docs/sfdc"):
                os.makedirs("./web/docs/sfdc")
                os.makedirs("./web/docs/sfdc/proactive")

            df.to_excel("./web/docs/sfdc/proactive/sfdc_results_"+str(user_id)+"_"+str(query_id)+'.xlsx')
            excel_path = "docs/sfdc/proactive/sfdc_results_"+str(user_id)+"_"+str(query_id)+'.xlsx'
        except Exception as error:
            print error, "error in generateExcel"

        return excel_path

    def frame_response(self, result, format_asked, match_dict, asked_info, feature_found, asked_info_flag, user_id, query_id):
        excel_link = ""
        excel_path = ""
        map_dict = {'Opportunity_MRC__c': 'Revenue', 'Region_GES__c': 'Region',\
        'Product_Type': 'Product', 'Product_Line_of_Business': 'Line Of Business', \
        'Opportunity_Owner_Name__c': 'Opportunity Owner', 'Account_Owner__c': 'Account Owner',\
        'StageName': 'Opportunity Stage'}
        resp_text = ""
        new_resp = ""
        try:
            if not asked_info_flag and match_dict:
                resp_text = "I did not understand. Kindly rephrase your query."

            else:

                for each in match_dict:
                    if each == "Product_Type":
                        products = match_dict.get('Product_Type', []).get('$in', [])
                        products_ = ", ".join(products[:-1])+' and '+products[-1] if len(products) > 1 else products[0]
                        new_resp += " for "+products_.title()+ " "

                    elif each == "Product_Line_of_Business":
                        lob = match_dict.get('Product_Line_of_Business', "")
                        new_resp += " for "+lob.title()+" "

                    if each == "Region_GES__c":
                        regions = match_dict.get('Region_GES__c', []).get('$regex', '').split("|")
                        region_ = ", ".join(regions[:-1]) and regions.split("|")[-1] if len(regions) > 1 else regions[0]
                        new_resp += " in "+region_.title()+" "

                    #if each == "Account_Owner__c":
                     #   person_name = match_dict.get('Account_Owner__c','').get('$regex', '')
                      #  new_resp += " by "+person_name.title()+" "
                    # else:
                    #     resp_text += "<b>"+str(map_dict[each])+"</b>"+": "+match_dict[each].title()+"<br>"

                result_count = result
                # if len(result) > 5:
                #     excel_path = self.generateExcel(result, user_id, query_id)
                #     result = result[:5]

                if "count" in format_asked:
                    if match_dict.get('Account_Owner__c', '') and match_dict.get('StageName',[]):
                        resp_text += "count of opportunities in "+match_dict.get('StageName',[])+" stage are :<br><b>"+str(len(result_count))+"</b><br>"

                    elif asked_info.get('Account_Owner__c'):
                        resp_text += "total number of account owners are : <br><b>"+str(len(result_count))+"</b><br>"

                    elif asked_info.get('Name'):
                        resp_text += "total number of accounts are : <br><b>"+str(len(result_count))+"</b><br>"

                    elif match_dict.get('StageName',[]):
                        resp_text += "total number of requested opportunities are : <br><b>"+str(len(result_count))+"</b><br>"

                elif asked_info.get('Product_Type', ""):# and (match_dict.get('Product_Type',[]) or match_dict.get('Region_GES__c', '')):
                    if len(result) > 5:
                        column_name = {}

                        if '_id' in result[0]:
                            column_name['_id'] = 'Product_Type'
                        if 'SummedQuantity' in result[0]:
                            column_name['SummedQuantity'] = 'Opportunity_MRC__c'

                        excel_path = self.generateExcel(result, user_id, query_id, column_name)
                        result = result[:5]

                    if result and asked_info.get('Opportunity_MRC__c', ""):
                        if len(result) > 1:
                            name_list = "<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8')\
                            +" : ")+str(round(float(each['SummedQuantity']/1000),2)) \
                            if '_id' in each else str(ind+1)+". "+\
                            each['Product_Type'].encode('utf-8')+": "+str(round(float(each['Opportunity_MRC__c']/1000),2)) for ind, each in enumerate(result) if ('Product_Type' in each or '_id' in each)])
                            resp_text += "I found following products with revenue in Thousand USD :<b><br>"+name_list+"</b>"
                            # resp_text += "It is  : <b>"+str(result[0]['_id'].encode('utf-8'))+"</b> with revenue <b>Thousand USD "+str(round(float(result[0]['SummedQuantity']))/1000)+"</b>"
                        elif len(result) == 1:
                            prod = result[0]['_id'] if '_id' in result[0] else result[0]['Product_Type']
                            rev = result[0]['SummedQuantity'] if '_id' in result[0] else result[0]['Opportunity_MRC__c']
                            resp_text += "here you have <b>"+ str(prod)+ "</b> with revenue <b>"+str(round(float(rev/1000),2))+" Thousand USD</b><br>"

                    elif result:
                        name_list = "<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8')) \
                        if '_id' in each else str(ind+1)+". "+ each['Product_Type'].encode('utf-8') for ind, each in enumerate(result)])
                        resp_text += "following products are found :<b><br>"+name_list+"</b>"

                    else:
                        resp_text += "No record found"

                elif asked_info.get('Account_Owner__c', ""):# and (match_dict.get('Product_Type',[]) or match_dict.get('Region_GES__c', '')):

                    if len(result) > 5:
                        column_name = {}

                        if '_id' in result[0]:
                            column_name['_id'] = 'Account_Owner__c'
                        if 'SummedQuantity' in result[0]:
                            column_name['SummedQuantity'] = 'Opportunity_MRC__c'

                        excel_path = self.generateExcel(result, user_id, query_id, column_name)
                        result = result[:5]

                    if result and asked_info.get('Opportunity_MRC__c', "") :
                        if len(result) > 1:
                            name_list = "<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8')\
                            +" : ")+str(round(float(each['SummedQuantity']/1000),2)) \
                            if '_id' in each else str(ind+1)+". "+\
                            each['Account_Owner__c'].encode('utf-8')+": "\
                            +str(round(float(each['Opportunity_MRC__c']/1000),2)) for ind, each in enumerate(result)])
                            resp_text += "here you have account owners with revenue they generated (in US$Thousand): <br><b>"+name_list+"</b>"
                        elif len(result) == 1:

                            acc_owner = result[0]['_id'] if '_id' in result[0] else result[0]['Account_Owner__c']
                            rev = result[0]['SummedQuantity'] if '_id' in result[0] else result[0]['Opportunity_MRC__c']
                            resp_text += "here you have <b>"+ str(acc_owner.encode('utf-8'))+ "</b> with revenue <b>"+str(round(float(rev/1000),2))+" Thousand USD</b><br>"

                    elif result:
                        if len(result) > 1:
                            name_list ="<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8')) \
                            if '_id' in each else str(ind+1)+". "+ each['Account_Owner__c'].encode('utf-8') for ind, each in enumerate(result)])
                            resp_text += "here you have account owners for your query: <br>"+name_list
                        elif len(result) == 1:
                            acc_owner = result[0]['_id'] if '_id' in result[0] else result[0]['Account_Owner__c']
                            # rev = result[0]['_id'] if '_id' in result[0] else result[0]['Account_Owner__c']
                            resp_text += "here you have <b>"+ str(acc_owner)+ "</b><br>"

                    else:
                        resp_text += "no record found"

                elif asked_info.get('Product_Line_of_Business', ""):
                    if len(result) > 5:
                        column_name = {}

                        if '_id' in result[0]:
                            column_name['_id'] = 'Product_Line_of_Business'
                        if 'SummedQuantity' in result[0]:
                            column_name['SummedQuantity'] = 'Opportunity_MRC__c'

                        excel_path = self.generateExcel(result, user_id, query_id, column_name)
                        result = result[:5]

                    if result:
                        lob_list = []
                        if len(result) > 1:
                            for each in result:
                                if 'Product_Line_of_Business' in each and each['Product_Line_of_Business'] not in lob_list:
                                    lob_list.append(each['Product_Line_of_Business'])
                                elif '_id' in each and each['_id'] not in lob_list:
                                    lob_list.append(each['_id'])
                            name_list = "<br>".join([str(ind+1)+". "+str(each.encode('utf-8'))\
                            for ind, each in enumerate(lob_list)])
                            resp_text += "here you have Line of business : <br><b>"+name_list+"</b>"

                        elif len(result) == 1:
                            lob = result[0]['_id'] if '_id' in result[0] else result[0]['Product_Line_of_Business']
                            # rev = result[0]['_id'] if '_id' in result[0] else result[0]['Account_Owner__c']
                            resp_text += "line of business is <b>"+ str(lob)+ "</b><br>"

                elif asked_info.get('Opportunity_MRC__c','') and match_dict.get('LastModifiedDate',{}):
                    if result:
                        name_list = "<br>".join([str(round(float(each['SummedQuantity']/1000), 2))\
                        if '_id' in each else str(round(float(each['Opportunity_MRC__c']/1000), 2))\
                        for ind, each in enumerate(result)])
                        resp_text += "total revenue generated in this period is (US$Thousand): <br>"+name_list
                    else:
                        resp_text += " No data found"

                elif asked_info.get('Region_GES__c',''):
                    if len(result) > 5:
                        column_name = {}
                        if '_id' in result[0]:
                            column_name['_id'] = 'Region_GES__c'
                        if 'SummedQuantity' in result[0]:
                            column_name['SummedQuantity'] = 'Opportunity_MRC__c'

                        excel_path = self.generateExcel(result, user_id, query_id, column_name)
                        result = result[:5]

                    if result:
                        name_list = "<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8')) if '_id' in each else str(ind+1)+". "+ each['Region_GES__c'].encode('utf-8') for ind, each in enumerate(result)])

                        resp_text += "these are the regions found:<br>"+name_list
                    else:
                        resp_text += "No data found"

                elif asked_info.get('Name',''):
                    if len(result) > 5:
                        column_name = {}
                        if '_id' in result[0]:
                            column_name['_id'] = 'Name'
                        if 'SummedQuantity' in result[0]:
                            column_name['SummedQuantity'] = 'Opportunity_MRC__c'
                        excel_path = self.generateExcel(result, user_id, query_id, column_name)
                        result = result[:5]

                    if result:
                        name_list = "<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8'))\
                        if '_id' in each else str(ind+1)+". "+each['Name'].encode('utf-8')\
                        for ind, each in enumerate(result)])
                        resp_text += "here is a list of accounts: <br>"+name_list
                    else:
                        resp_text += "No data found"

                elif asked_info.get('Opportunity_MRC__c', "") and \
                (match_dict.get('Account_Owner__c','') or match_dict.get('Product_Type', []) \
                or match_dict.get('Region_GES__c', []) or match_dict.get('StageName', [])) \
                or match_dict.get('Product_Line_of_Business', ""):

                    if match_dict.get('Account_Owner__c',''):
                        person_name = match_dict.get('Account_Owner__c','').get('$regex', '')

                        if result:
                            if asked_info.get('Name', ''):
                                name_list = "<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8')\
                                +" : ")+str(round(float(each['SummedQuantity']/1000),2)) \
                                if '_id' in each else str(ind+1)+". "+\
                                each['Name'].encode('utf-8')+" : "\
                                +str(round(float(each['Opportunity_MRC__c']/1000),2)) for ind, each in enumerate(result)])

                                resp_text += "here is a list of accounts with revenue (in US$Thousand) by <b>"+person_name.title()+"</b>: <br>"+name_list

                            elif asked_info.get('Opportunity_MRC__c', ''):
                                resp_text += "revenue generated (in US$Thousand) by <b>"+person_name.title()+"</b>:<b>"+str(round(float(result[0]['SummedQuantity']/1000),2))+" </b><br>"
                        else:
                            resp_text += "revenue generated by (in US$Thousand) <b>"+person_name.title()+"</b>: <b>"+str(0)+" </b><br>"

                    elif match_dict.get('Product_Type', []):
                        products = match_dict.get('Product_Type', []).get('$in', [])
                        products_ = ", ".join(products[:-1])+' and '+products[-1] if len(products) > 1 else products[0]
                        if result:
                            resp_text += "revenue generated by <b>"+products_+"</b>: <br><b>Thousand USD "+str(round(float(result[0]['SummedQuantity']/1000),2))+" </b><br>"
                        else:
                            resp_text += "revenue generated by <b>"+products_+"</b>: <br><b>USD "+str(0)+" </b><br>"

                    elif match_dict.get('Region_GES__c', []):

                        if result:
                            if asked_info.get('Name', ''):
                                name_list = "<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8')\
                                +" : ")+str(round(float(each['SummedQuantity']/1000),2)) \
                                if '_id' in each else str(ind+1)+". "+\
                                each['Name'].encode('utf-8')+" : "\
                                +str(round(float(each['Opportunity_MRC__c']/1000),2)) for ind, each in enumerate(result)])
                                resp_text += "I found following details with revenue (in US$Thousand): <br>"+name_list
                            elif asked_info.get("Opportunity_MRC__c", ""):
                                name_list = "<br>".join([str(round(float(each['SummedQuantity']/1000),2)) \
                                if '_id' in each else str(round(float(each['Opportunity_MRC__c']/1000),2)) for ind, each in enumerate(result)])
                                resp_text += "revenue is (in US$Thousand): "+name_list
                            else:
                                name_list = "<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8')\
                                +" : ")+str(round(float(each['SummedQuantity']/1000),2)) \
                                if '_id' in each else str(ind+1)+". "+\
                                each['Region_GES__c'].encode('utf-8')+" : "\
                                +str(round(float(each['Opportunity_MRC__c']/1000),2)) for ind, each in enumerate(result)])
                                resp_text += "I found following details with revenue (in US$Thousand): <br><b> "+name_list+"</b>"
                            # resp_text += "It is  : <b>"+str(result[0]['_id'].encode('utf-8'))+"</b> with revenue <b>Thousand USD "+str(round(float(result[0]['SummedQuantity']))/1000)+"</b>"
                        else:
                            resp_text += "No record found"

                    elif match_dict.get('StageName', []):

                        if result:
                            name_list = "<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8')\
                            +" : ")+str(round(float(each['SummedQuantity']/1000),2)) \
                            if '_id' in each else str(ind+1)+". "+\
                            each['StageName'].encode('utf-8')+" : "\
                            +str(round(float(each['Opportunity_MRC__c']/1000),2)) for ind, each in enumerate(result)])
                            resp_text += "I found following details with revenue (in US$Thousand): <br><b> "+name_list+"</b>"
                            # resp_text += "It is  : <b>"+str(result[0]['_id'].encode('utf-8'))+"</b> with revenue <b>Thousand USD "+str(round(float(result[0]['SummedQuantity']))/1000)+"</b>"
                        else:
                            resp_text += "No record found"

                    elif match_dict.get('Product_Line_of_Business', ""):

                        if result:
                            name_list = "<br>".join([str(round(float(each['SummedQuantity']/1000),2)) \
                            if '_id' in each else str(round(float(each['Opportunity_MRC__c']/1000),2)) for ind, each in enumerate(result)])

                            resp_text += "revenue is (in US$Thousand): <br><b> "+name_list+"</b>"
                            # resp_text += "It is  : <b>"+str(result[0]['_id'].encode('utf-8'))+"</b> with revenue <b>Thousand USD "+str(round(float(result[0]['SummedQuantity']))/1000)+"</b>"
                        else:
                            resp_text += "No record found"

            if resp_text:
                resp_text = new_resp + resp_text
                if excel_path:
                    print "excel_path", excel_path
                    resp_text = resp_text + "<br><br>For detailed statement click on excel below<br><div class='document_msg'><a href='javascript:void(0)' class='docName' data_file=" + excel_path + ">"+ "SDFC Results"+ '</a><div class="downloadDoc"><a href="' + excel_path + '"></a></div><div class="clear"></div></div>'

        except Exception as error:
            print error, "error in frame_response"

        return resp_text, feature_found

    def feature_executor(self, query, person_name, user_id, query_id):
        feature_found = {}
        op_list = []
        cond_list = []
        op_type = {
                'and_greater': '$gte',
                'or_greater': '$gte',
                'and_lesser': '$lte',
                'or_lesser': '$lte',
                'equal_to': '$eq'
        }

        map_dict = {'Opportunity_MRC__c': 'revenue', 'Region_GES__c': 'region',\
        'Product_Type': 'product_type', 'Product_Line_of_Business': 'line_of_business', \
        'Opportunity_Owner_Name__c': 'person_name', 'Account_Owner__c': 'person_name',\
        'StageName': 'stage_name'}

        org_query = deepcopy(query)
        agg_flag, comparison_flag = False, False
        aggregation_words = ["min", "max", "most", "much", "largest", "maximum",\
         "minimum", "many", "number of", "count", "biggest", 'best', 'list', 'total']

        try:
            if person_name:
                feature_found["person_name"] = person_name
                query = query.replace(person_name.lower(), "")

            asked_attribute = list(set(aggregation_words) & set(query.split()))
            if asked_attribute:
                agg_flag = True

            query = " ".join([each for each in query.lower().split() if each not in self.remove_words])

            class_methods = [self.extractRegion, self.extractOpportuntyStage, \
            self.extractProduct, self.extractLoB, self.extractOpportuntyType, \
            self.extractDate, self.extractRTM, self.extractAccountInfo]

            for each_method in class_methods:
                # print each_method, "\n"
                query = each_method(query, feature_found)

            num_rx = regex.compile(r'(\d+)\s?(million|mill?|billion|bil?)?')
            op_rx = regex.compile(r'\b\L<ops>\b', ops=self.op_word_mapping.keys())

            def cal_back(match):
                _num = num_rx.search(query[match.span()[1]:])
                if _num:
                    num = int(_num.groups()[0])
                    bil_mil = str(_num.groups()[1])
                    if bil_mil in ['billion', 'bil']:
                        num *= 1000000
                    if bil_mil in ['million', 'mil']:
                        num *= 1000
                    op_list.append((self.op_word_mapping[match.group()], match.span(), num))
                return match.group(0)
            query = op_rx.sub(cal_back, query)

            op_list.sort(key=lambda x: x[1][0])
            if op_list:
                agg_flag = True
                for each in op_list:
                    # print "operation :: ", each[0]
                    operator = op_type[each[0]]
                    val_compare = each[2]
                    span = org_query[each[1][0]-1: each[1][1]]
                    if any(map(lambda x:x in span, ['mrc', 'revenue'])):
                        cond_list.append({'Opportunity_MRC__c':{operator:str(val_compare)}})
                    if any(map(lambda x:x in span, ['opportunities', 'opportunity'])):
                        cond_list.append({'Opportunity_MRC__c':{operator:str(val_compare)}})
                    # print "query span :: ", org_query[each[1][0]-1: each[1][1]]
                    # print "value to compare :: ", each[2]
            #
            # if redis_json:
            #     for each in feature_found["asked_info"]:
            #         if map_dict[each] in redis_json and not feature_found.get(map_dict[each],""):
            #             feature_found[map_dict[each]] = redis_json[map_dict[each]]
            #             feature_found["asked_info"].remove(each)

        except Exception as error:
            print error, "error in feature extractor"

        return self.build_mongo_query(feature_found, agg_flag, asked_attribute, org_query, user_id, query_id)


if __name__ == '__main__':
    while  True:
        query = raw_input("\nenter query\n")
        person_name = raw_input("\nperson_name\n")
        # print len(FeatureExtractor().feature_executor(query.lower(), person_name))
