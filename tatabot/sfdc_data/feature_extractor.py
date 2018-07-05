# -*- coding: utf-8 -*-
import json
import os
import re
import time
import traceback
import string
import pandas as pd
import regex
from dateutil.relativedelta import relativedelta
from nltk import PorterStemmer, ngrams
from nltk.corpus import stopwords
from pymongo import MongoClient
from copy import deepcopy
from datetime import datetime
from itertools import compress
from date_extractor import DateExtractor
from FY_date_extractor import *
from helper.cleaner import Cleaner

class FeatureExtractor(object):
    """docstring for FeatureExtractor."""
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        self.date_obj = DateExtractor()
        self.remove_words = set(stopwords.words('english'))
        self.remove_words = list(set(self.remove_words) - set(['before','won',
        'more','after', 'than', 'who', 'what', 'this', 'above', 'in', 'since']))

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
                'higher thn', 'higher than', 'more than', 'more thn', 'above',
                'abov', 'at least', 'atleast'],

            'or_greater': [
                'or greater', 'or more', 'or above', 'or abov', 'or higher',
                'not below', 'not lesser than', 'not less than',
                "more than equal"],

            'and_lesser': [
                'within', 'less than', 'lower', 'lower thn', 'under',
                'till', 'not above', 'not abov', 'not more than', 'not more thn',
                'and less'],

            'or_lesser': [
                'or lesser', 'and lesser', 'and below', 'or below', 'or less',
                'not grtr than', 'not grtr thn', 'not higher than',
                'not greater than', 'not greater thn', 'maximum', 'max',
                'below', "less than equal", 'upto', 'up to'],
            'equal_to': ['equal to']
        }
        self.stemmer = PorterStemmer()
        _dict = {}
        for op in self.op_word_mapping:
            for i in self.op_word_mapping[op]:
                _dict[i] = op
        self.op_word_mapping = _dict
        self.clean_obj = Cleaner()

    def extractAccountInfo(self, query, org_query, feature_found):
        replace_words = []
        asked_info = {"Account_Owner__c":["account manager", "manager",
            "account owner"], "AccountId":["account id", "id account",
            "account number", "accounts", "company", "business"],
            "Account_RTM__c":["rtm account", "account rtm",
            "rtm status", "status account"], "Product_Line_of_Business":["lob",
            "line business"], "Total_MRC__c":["total mrc",
            "opportunity mrc", "mrc", "revenue", "sell", "selling", "sold",
            "purchase", "profit", "deal size"], "Product_Type":["product"],
            "AccountOwnerRegion__c": ["region", "area"], 'Win_Ratio':
            ['winning ratio', 'ratio', 'average ratio', 'win ratio',
            "win rate", 'winning rate', 'avg ratio'], 'Name': ['deal']}

        stemmed_query = " ".join([self.stemmer.stem(token) for token in query.split()])
        limit = len(stemmed_query.split())
        feature_found["asked_info"] = []
        try:
            for k, v in asked_info.items():
                n_grams = []
                if k == "AccountOwnerRegion__c" and feature_found.get("region", ""):
                    continue
                for i in range(limit, 0, -1):
                    n_grams.append(map(' '.join,list(ngrams(stemmed_query.split(), i))))

                stemmed_val = [" ".join([self.stemmer.stem(token) for token in each.decode('utf-8').split()]) for each in v]
                for each in n_grams:
                    if set(each) & set(stemmed_val):
                        stemmed_query = stemmed_query.replace(list(set(each) & set(stemmed_val))[0], "")
                        feature_found["asked_info"].append(k)
                        break

            if org_query.split()[0] == "who":
                feature_found["asked_info"].append('Account_Owner__c')

            if not feature_found["asked_info"] and any(map(lambda x:x in org_query, ["opportunit", "funnel", "pipeline"])):
                feature_found["asked_info"].append('Name')

            if "stage_name" in feature_found:
                feature_found["asked_info"].append('Total_MRC__c')

        except Exception:
            print traceback.format_exc(), "error in extractAccountInfo"
        return query

    def extractRTM(self, query, org_query, feature_found):
        account_rtm = ["Partner","Direct","MES","MECAA","New Logo","Top X"]
        try:
            for each in account_rtm:
                if " "+each.lower()+" " in " "+query+ " ":
                    feature_found["account_rtm"] = each
                    break
            if feature_found.get("account_rtm",""):
                query = query.replace(feature_found["account_rtm"].lower(), "")
        except Exception:
            print traceback.format_exc(), " error in extractRTM"

        return query

    def extractLoB(self, query, org_query, feature_found):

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

        except Exception:
            print traceback.format_exc(), "error in extractLoB"

        return query

    def extractRegion(self, query, org_query, feature_found):
        region_list = []
        region = {
            'india': ['ind', 'india', 'indian'], 'europe': ['eu',
            'european union', 'europe'], 'americas': ['america', 'american',
            'americas'], 'apac': ['apac', 'asia pacific'],
            'mecaa': ['mecaa'], "mena": ['mena'], "africa":["africa"],
            "sri lanka": ['sri lanka', 'lanka', 'srilanka'], 'imea': ['imea',
            'india, middle east and africa', 'middle east and africa'],
            'sea/anz': ['sea/anz', 'anz', 'sea'], 'nam': ['nam'],
            "south africa": ["south africa"], 'other': ['other', 'others']}
        try:
            for _region in region:
                region_rx = regex.compile(r'(\b\L<region>\b)', region=region[_region])
                for pat in region_rx.finditer(query):
                    region_list.append([pat.span(), _region])
            has_region = True if region_list else False

            if has_region:
                region_list = [_region[1] for _region in region_list]
                region_filter = {"$regex":"|".join(region_list),"$options":"i"}
                feature_found['region'] = region_filter

            if feature_found.get("region", ""):
                for each in region_list:
                    query = query.replace(each.lower(), "")
        except Exception:
            print traceback.format_exc(), "error in extractRegion"
        return query

    def extractProduct(self, query, org_query, feature_found):
        product_type = {'AAN Advanced Reporting': ['AAN Advanced Reporting'],
        'AAN Audit': ['AAN Audit'], 'APO': ['APO'], 'ATM, Card and Switch Services':
        ['ATM, Card and Switch Services', 'ATM Card Switch Services'], 'Audio Conference': ['Audio Conference'],
        'Broadcasting Solutions': ['Broadcasting Solutions'], 'Bulk LNS': ['Bulk LNS', 'BLNS'],
        'CDN': ['CDN', 'Content Distribution Network'], 'CPE Overlay': ['CPE Overlay', 'CPEO'],
        'CUG Dial OUT': ['CUG Dial OUT'], 'Cisco WebEx CCA': ['Cisco WebEx CCA'],
        'Clearing Service': ['Clearing Service'], 'Click2RTC': ['Click2RTC'],
        'Co branding Tata Communications': ['Co branding Tata Communications'],
        'Content': ['Content'], 'Content Aggregation Management (CAM)':
        ['Content Aggregation Management', 'CAM'], 'Content Distribution Network':
        ['Content Distribution Network', 'CDN'], 'Content Service': ['Content Service'],
        'Cross LOB Bundle': ['Cross LOB Bundle'], 'DRB': ['DRB'], 'DSX': ['DSX'],
        'Data Center Co Location': ['Data Center Co Location'], 'Dedicated Collaboration Solutions':
        ['Dedicated Collaboration Solutions'], 'Dedicated Ethernet 10 GE':
        ['Dedicated Ethernet 10 GE', 'Dedicated Ethernet'], 'Dedicated Ethernet Point to Point':
        ['Dedicated Ethernet Point to Point', 'Dedicated Ethernet'], 'EOS Service Point to Point':
        ['EOS Service Point to Point'], 'EoSecure': ['EoSecure'], 'Ethernet Hub Setup':
        ['Ethernet Hub Setup'], 'Fraud Management Platform': ['Fraud Management Platform'],
        'GSC National': ['GSC National'], 'Global Dedicated Ethernet': ['Global Dedicated Ethernet',
        'Dedicated Ethernet', 'Global Ethernet'],'Global SIP Connect(GSC)':
        ['Global SIP Connect', 'GSC', 'GSIP'], 'Global UC Connect': ['Global UC Connect', 'GUC Connect'],
        'Global VPN': ['Global VPN', 'GVPN'], 'HCC Europe': ['HCC Europe'],
        'HPE': ['HPE'], 'Hosted / White Label Conferencing': ['Hosted White Label Conferencing',
        'White Label Conferencing', 'Hosted Label Conferencing'], 'Hosted Contact Center (HIPCC)':
        ['Hosted Contact Center', 'HIPCC'], 'Hub Global Dedicated Ethernet': ['Hub Global Dedicated Ethernet',
        'Dedicated Ethernet'], 'Hub-National Dedicated Ethernet': ['Hub-National Dedicated Ethernet',
        'Dedicated Ethernet'],'ICX': ['ICX'], 'IP Telephony & UC': ['IP Telephony & UC',
        'IP Telephony and UC', 'IP Telephony', 'UC'], 'IP Transit': ['IP Transit'], 'IP Voice Connect': ['IP Voice Connect',
        'IPVC'], 'IPL': ['IPL'], 'IPX New IPX Interconnect': ['IPX New IPX Interconnect',
        'IPX New', 'IPX Interconnect'], 'IRS': ['IRS'], 'IT IMS': ['IT IMS'],
        'ITFS': ['ITFS'], 'IZO Internet WAN': ['IZO Internet WAN', 'IZO WAN'],
        'IZO SDWAN': ['IZO SDWAN', 'IZO WAN', 'IZO'], 'Insta Compute':['Insta Compute'],
        'InstaCC': ['InstaCC'], 'InstaCC Global': ['InstaCC Global'], 'InstaHCM':
        ['InstaHCM'], 'InstaMEET': ['InstaMEET'], 'InstaOffice': ['InstaOffice'],
        'Internet Access Service': ['Internet Access Service'], 'LNS/DID': ['LNS/DID',
        'LNS', 'DID'], 'LTE MRS': ['LTE MRS'], 'Low Latency GDE': ['Low Latency GDE'],
        'Low Latency ME': ['Low Latency ME'], 'MCX Mobile Commerce Hub':
        ['MCX Mobile Commerce Hub', 'MCX'], 'MDNS': ['MDNS'], 'MRS': ['MRS'],
        'MSS SIEM': ['MSS SIEM'], 'MVNx': ['MVNx'], 'MVOIP': ['MVOIP', 'Mobile VOIP',
        'MobileVOIP'], 'Managed Hosting': ['Managed Hosting'], 'Managed LAN and WLAN':
        ['Managed LAN and WLAN', 'Managed LAN', 'Managed LAN WLAN', 'Managed WLAN'],
        'Managed Messaging': ['Managed Messaging'], 'Managed SMS Firewall': ['Managed SMS Firewall',
        'Managed Firewall', 'SMS Firewall', 'Firewall'], 'Managed Security Services': ['Managed Security Services', 'MSS'],
        'Managed Storage': ['Managed Storage'], 'Managed Termination': ['Managed Termination'],
        'Media Management':['Media Management'], 'Media Solutions': ['Media Solutions'],
        'Mobile Messaging Exchange': ['Mobile Messaging Exchange', 'Mobile Messaging',
        'Mobile Msg'], 'Mobile Top Up': ['Mobile Top Up'], 'Mobile VOIP': ['Mobile VOIP',
        'MobileVOIP', 'MVOIP'], 'MobileVOIP': ['MobileVOIP', 'Mobile VOIP', 'MVOIP'],
        'Multipoint Ethernet': ['Multipoint Ethernet'], 'NPL': ['NPL'], 'National Dedicated Ethernet':
        ['National Dedicated Ethernet', 'Dedicated Ethernet'], 'Neotel Service': ['Neotel Service'],
        'Off Net Voice': ['Off Net Voice'], 'Other': ['Other', 'Others'],
        'Others': ['Others', 'Other'], 'Priority Ethernet': ['Priority Ethernet'],
        'Priority Ethernet Point to MultiPoint': ['Priority Ethernet Point to MultiPoint', 'Ethernet'],
        'Priority Ethernet Point to Point':['Priority Ethernet Point to Point'], 'Priority Stretch':
        ['Priority Stretch'], 'Professional Services': ['Professional Services'],
        'Ready Access': ['Ready Access'], 'RoamPulse': ['RoamPulse'], 'SCCP': ['SCCP'],
        'SCCP Farming': ['SCCP Farming'], 'SDH Video Connect': ['SDH Video Connect'],
        'SDX': ['SDX'], 'SMS Hub Enablement': ['SMS Hub Enablement', 'SMS Hub'],
        'SMS Hubbing': ['SMS Hubbing', 'SMS Hub'], 'SMS Translation':
        ['SMS Translation'], 'STP Transit': ['STP Transit', 'STPT'], 'Spark': ['Spark'],
        'Streaming Audio Service': ['Streaming Audio Service'], 'TCTSL': ['TCTSL'],
        'TTXL Voice': ['TTXL Voice'], 'TV Uplinking': ['TV Uplinking'], 'Tata Communications MOVE':
        ['Tata Communications MOVE', 'TATA MOVE', 'MOVE'], 'Tata Communications w Skype for Business':
        ['Tata Communications w Skype for Business', 'Tata Communications Skype for Business',
        'Tata Skype for Business', 'Skype for Business'], 'Tele Medicine': ['Tele Medicine'], 'Tele Radiology':
        ['Tele Radiology'], 'Telepresence': ['Telepresence'], 'UIFN': ['UIFN'],
        'VAS': ['VAS'], 'VCIPLC': ['VCIPLC'], 'VNO Services (CIPRIS)': ['VNO Services', 'CIPRIS'],
        'VSAT': ['VSAT'], 'VTS': ['VTS'], 'VTS Outbound & Circuit': ['VTS Outbound & Circuit'],
        'Video Connect': ['Video Connect'], 'Video Connect OU': ['Video Connect OU'],
        'Virtual POP': ['Virtual POP'], 'Voice Access Numbers for Jamvee': ['Voice Access Numbers for Jamvee'],
        'Voice Trading Tool Kit': ['Voice Trading Tool Kit'], 'Voice VPN': ['Voice VPN', 'VVPN'],
        'WGR': ['WGR'], 'Web Conference': ['Web Conference'], 'Wholesale Calling Plan': ['Wholesale Calling Plan', 'Wholesale Calling']}

        feature_found["product_type"] = []
        replace_words = []
        try:
            for key, val in product_type.items():
                for each in val:
                    if " "+each.lower()+" " in " "+query+" ":
                        if key not in feature_found["product_type"]:
                            feature_found["product_type"].append(key)
                            replace_words.append(each.lower())
                # else:
                #     matched_words = list(set(each.lower().split()) & set(query.split()))
                #     if matched_words:
                #         if float(len(matched_words))/ float(len(each.lower().split())) > 0.6:
                #             feature_found["product_type"].append(each)
                #             replace_words.extend(matched_words)

            if feature_found.get("product_type", []):
                for each_word in replace_words:
                    if each_word in query:
                        query = query.replace(each_word.lower(), "")

        except Exception:
            print traceback.format_exc(), "error in extractProduct"

        return query

    def extractOpportuntyType(self, query, org_query, feature_found):
        opportunity_type = ["New Order"]
        try:
            for each in opportunity_type:
                if " " + each.lower() + " " in " " + query + " ":
                    feature_found["opportunity_type"] = each
                    break

            if feature_found.get("opportunity_type", ""):
                query = query.replace(feature_found["opportunity_type"].lower(), "")

        except Exception:
            print traceback.format_exc(), "error in extractOpportuntyType"

        return query

    def extractOpportuntyStage(self, query, org_query, feature_found):
        alternatives = {'open opportunit': "Opportunity pipeline",
        'funnel opportunit': "Opportunity pipeline",
        'funnel': "Opportunity pipeline", "pipeline": "Opportunity pipeline",
        'opportunity funnel': "Opportunity pipeline", 'closed':"won"}

        stage_name = {"Lost":["Closed Dropped", "Closed Lost"], \
        "Duplicate":["Closed Duplicate"], "Won":["Closed Won - Order Accepted", \
        "Closed Won – COF Received", "Closed Won – Order Accepted", \
        "Closed Won – Order Processing", "Closed Won- Cof Received"], \
        "Opportunity pipeline": ["Identified Opportunity", "Proposal Sent", \
        "Qualified Opportunity", "Short listed", "Verbal Agreement"]}

        replace_words = []
        try:
            for key, val in alternatives.items():
                if key in query:
                    query = query.replace(key, val)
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

                else:
                    found_vals, found_key = [], ""
                    stemmed_query = " ".join([self.stemmer.stem(token) for token in query.split()])
                    stemmed_val = [" ".join([self.stemmer.stem(token) for token in each.decode('utf-8').split()]) for each in value]
                    found_vals = [value[ind] for ind, val in enumerate(stemmed_val) if val in stemmed_query]
                    found_key = key if " ".join([self.stemmer.stem(each) for each in key.split()]) in stemmed_query else ""

                    if found_vals:
                        feature_found["stage_name"] = {'$in': found_vals}
                        replace_words.append(found_vals)
                    elif found_key:
                        feature_found["stage_name"] = {'$in': value}
                        replace_words.append(found_key)

                # if list(set(each.lower().split()) & set(query.split())):
                #     feature_found["stage_name"] = each
                #     break
            for each in replace_words:
                # query = query.replace(each.lower(), "")
                query = re.sub(r''+ each.lower(), '', query.lower(), flags=re.I)

        except Exception:
            print traceback.format_exc(), "error in extractOpportuntyStage"
        return query

    def extractDate(self, query, org_query, feature_found):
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

            org_query = deepcopy(query)
            date, query = self.date_obj.extract_data(query)
            # import pdb; pdb.set_trace()

            if not date and 'last year' in org_query:
                query = org_query.replace("last year", "last 1 year")
                date, query = self.date_obj.extract_data(query)

            if not date:
                date = fiscalYearExtractor(query)

            if not date:
                cursor = self.sfdc_database.Deals.aggregate([ { "$group": {
                "_id": None,
                "fin date": { "$max": "$LastModifiedDate" },
                "start date": { "$min": "$LastModifiedDate" }
                }}])
                date = [doc for doc in cursor]

            fin_date = [each_dic["fin date"].split('T')[0] for each_dic in date if each_dic["fin date"]]
            start_date = [ each_dic["start date"].split('T')[0] for each_dic in date if each_dic["start date"]]
            date = fin_date + start_date
            if len(date) == 1:
                if any(map(lambda x:x in ['after', 'post', 'since'], query.split())):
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
            print traceback.format_exc(), "error in extractDate"
        return query

    def extract_revenue(self, query, org_query, feature_found):
        op_list = []
        cond_list = []
        operator, val_compare = "", 0
        op_type = {
                'and_greater': '$gt',
                'or_greater': '$gte',
                'and_lesser': '$lt',
                'or_lesser': '$lte',
                'equal_to': '$eq'
        }

        try:
            num_rx = regex.compile(r'(\d+)\s?(million|mill?|billion|bil?|dollar|USD|\$)|US(D|\$)?\s?\d+\s?(million|mill?|billion|bil?|dollar)?')
            op_rx = regex.compile(r'\b\L<ops>\b', ops=self.op_word_mapping.keys())

            def cal_back(match):
                _num = num_rx.search(query[match.span()[1]:])
                if _num:
                    num = int(_num.groups()[0])
                    bil_mil = str(_num.groups()[1])
                    if bil_mil in ['billion', 'bil']:
                        num *= 1000000000
                    if bil_mil in ['million', 'mil']:
                        num *= 1000000
                    op_list.append((self.op_word_mapping[match.group()], match.span(), num))
                return match.group(0)
            query = op_rx.sub(cal_back, query)

            op_list.sort(key=lambda x: x[1][0])
            if op_list:
                for each in op_list:
                    operator = op_type[each[0]]
                    val_compare = each[2]
                    query = query.replace(str(val_compare), "")
                    if operator and val_compare:
                        feature_found['revenue'] = [operator, val_compare]
                    # if any(map(lambda x:x in span, ['opportunities', 'opportunity'])):
                    #     feature_found['revenue'] = [operator, val_compare]
        except Exception:
            print traceback.format_exc()
        return query

    def extract_win_ratio(self, match_dict, asked_attribute, org_query):
        min_att = ["min", "minimum", "least", "worst", "lowest"]
        max_att = ["max", "maximum", "most", "biggest", "largest", "best",
        "highest"]
        query_cond = []
        win_ratio = ""
        sum_flag = True
        final_result, result = [], []

        match_dict["StageName"] = {'$in':["Closed Won - Order Accepted",
        "Closed Won – COF Received", "Closed Won – Order Accepted",
        "Closed Won – Order Processing", "Closed Won- Cof Received"]}

        query_cond, operator, query_id = self.build_agg_query(match_dict, asked_attribute, sum_flag, org_query)
        cursor = self.sfdc_database.Deals.aggregate(query_cond)
        result_one = [document for document in cursor if document]
        query_id = query_id.replace("$", "")
        to_query = [each_dict['_id'] for each_dict in result_one]
        match_dict[query_id] = {'$in':to_query}
        match_dict["StageName"] = {'$in':["Closed Dropped", "Closed Lost"]}

        query_cond, operator, query_id = self.build_agg_query(match_dict, asked_attribute, sum_flag, org_query)
        query_id = query_id.replace("$", "")
        cursor = self.sfdc_database.Deals.aggregate(query_cond)
        result_two = [document for document in cursor if document]
        for each_one in result_one:
            for each_two in result_two:
                if each_one['_id'] == each_two['_id']:
                    final_result.append({"_id": each_one['_id'], "SummedQuantity":
                    (float(each_one['SummedQuantity'])/float(each_two['SummedQuantity']))})
        if set(org_query.split()) & set(min_att):
            result = sorted(final_result, key=lambda k: k['SummedQuantity'])[:1]
        elif set(org_query.split()) & set(max_att):
            result = sorted(final_result, key=lambda k: k['SummedQuantity'], reverse=True)[:1]
        else:
            result = final_result
        del match_dict["StageName"], match_dict[query_id]
        return result

    def build_agg_query(self, match_dict, asked_attribute, sum_flag, org_query):
        query_cond = []
        apply_projection = False
        project_present = False
        operator = ""
        mongo_query = {"$group":{}}
        try:
            if match_dict:
                m_dict =  deepcopy(match_dict)
                if match_dict.get('Total_MRC__c', []):
                    del m_dict['Total_MRC__c']
                    self.projection['Total_MRC__c'] = 1
                    self.projection['Total_ACV__c'] = 1
                # if match_dict.get('AccountId', ''):
                #     del m_dict['AccountId']
                # if match_dict.get('Account_RTM__c', ''):
                #     del m_dict['Account_RTM__c']
                if m_dict:
                    query_cond.append({"$match": m_dict})

            for each in self.projection:
                if each in ["Account_Owner__c", "Opportunity_Owner_Name__c",
                "Product_Type","AccountOwnerRegion__c", "AccountId",
                "Product_Line_of_Business", "Name"]\
                and "_id" not in mongo_query["$group"] :
                    mongo_query["$group"]["_id"] = "$"+ each

            if set(self.projection) & set(["Total_MRC__c"]) and not sum_flag:
                mongo_query["$group"]["SummedQuantity"] = {"$sum":"$Total_MRC__c"}
                mongo_query["$group"]["AccQuantity"] = {'$sum': '$Total_ACV__c'}
                if match_dict.get('Total_MRC__c', []):
                    operator = match_dict.get('Total_MRC__c', [])[0]
                    val = match_dict.get('Total_MRC__c', [])[1]
                    apply_projection = True

            else:
                mongo_query["$group"]["SummedQuantity"] = {"$sum":1}

            if set(["Account_Owner__c", "Opportunity_Owner_Name__c", "Product_Type", "AccountOwnerRegion__c", "StageName", "Product_Line_of_Business", "AccountId"]) & set(match_dict.keys())\
            and "_id" not in mongo_query["$group"]:
                mongo_query["$group"]["_id"] = "$"+ list(set(["Account_Owner__c", \
                "Opportunity_Owner_Name__c", "Product_Type", "AccountOwnerRegion__c",
                "StageName", "Product_Line_of_Business", "AccountId"]) & set(match_dict.keys()))[0]

            elif "_id" not in mongo_query["$group"]:
                mongo_query["$group"]["_id"] = None
                if 'Total_MRC__c' in self.projection or mongo_query["$group"]["_id"] in ["$Account_Owner__c"] :
                    mongo_query["$group"]["SummedQuantity"] = {"$sum":"$Total_MRC__c"}
                    mongo_query["$group"]["AccQuantity"] = {'$sum': '$Total_ACV__c'}
                else:
                    mongo_query["$group"]["SummedQuantity"] = {"$sum":1}

            if mongo_query:
                query_cond.append(mongo_query)

            if mongo_query["$group"]["_id"] in ["$AccountId", "$Account_RTM__c", "$Name"]:
                localField = "_id"
                if mongo_query["$group"]["_id"] == "$Name":
                    mongo_query["$group"]["_id"] = {'Name':'$Name','AccountId':'$AccountId'}
                    localField = "_id.AccountId"
                if "Total_MRC__c" in self.projection:
                    query_cond.extend([{"$lookup": { "from": "SFAccounts",
                    "localField": localField,"foreignField": "Id","as": "userinfo"}},
                    {'$project': {'userinfo.Name':1, 'userinfo.Account_RTM__c':1,
                    'SummedQuantity':1, "AccQuantity":1}}])
                else:
                    query_cond.extend([{"$lookup": { "from": "SFAccounts",
                    "localField": localField,"foreignField": "Id","as": "userinfo"}},
                    {'$project': {'userinfo.Name':1, 'userinfo.Account_RTM__c':1}}])

                project_present = True
                if match_dict.get('Account_RTM__c', ''):
                    query_cond.append({"$match":{"userinfo.Account_RTM__c":
                     match_dict.get('Account_RTM__c', '')}})

                if match_dict.get('AccountId', ''):
                    query_cond.append({"$match":{"userinfo.AccountId":
                     match_dict.get('AccountId', '')}})

            if any(map(lambda x:x in asked_attribute, ["max", "maximum",
            "most", "biggest", "largest", "best", "highest", 'top'])) and not sum_flag:
                if 'top' in org_query:
                    if not re.findall(r'top\s?(\d+)', org_query):
                        query_cond.append({"$sort":{"SummedQuantity": -1}})
                        query_cond.append({"$limit":5})
                    else:
                        count = int(re.findall(r'top\s?(\d+)', org_query)[0])
                        query_cond.append({"$sort":{"SummedQuantity": -1}})
                        query_cond.append({"$limit":count})
                else:
                    query_cond.append({"$sort":{"SummedQuantity": -1}})
                    query_cond.append({"$limit":1})

            elif any(map(lambda x:x in asked_attribute, ["min", "minimum",
            "least", "worst"])) and not sum_flag:
                query_cond.append({"$sort":{"SummedQuantity":1}})
                query_cond.append({"$limit":1})

            if apply_projection:
                if project_present:
                    ind_ = [ind for ind, dic in enumerate(query_cond) if '$project' in dic][0]
                    query_cond[ind_]['$project']['comp'] = {'$cmp':["$SummedQuantity", val]}
                    query_cond[ind_]['$project']['SummedQuantity'] = 1
                else:
                    query_cond.append({'$project': {'comp':{'$cmp':["$SummedQuantity", val]},'SummedQuantity':1}})

            print query_cond, "obatained mongo query"
        except Exception:
            print traceback.format_exc(), "error in build_agg_query"

        return query_cond, operator, mongo_query["$group"]["_id"]

    def create_map_dict(self, parameters_pass, match_dict, feature_found):
        agg_flag = parameters_pass["agg_flag"]
        asked_attribute = parameters_pass["asked_attribute"]
        org_query = parameters_pass["org_query"]
        user_id, query_id = parameters_pass["user_id"], parameters_pass["query_id"]
        asked_info_flag = False
        try:
            feature_found = {each:feature_found[each] for each in feature_found if feature_found[each]}
            if any(map( lambda x:x in org_query, ['what', 'which'])) and any(map( lambda x:x in org_query, ['sell', 'sold', 'selling', 'purchase'])):
                if not feature_found.get("product_type", []):
                    feature_found["asked_info"].append('Product_Type')

            if len(set(feature_found.keys()) - set(["asked_info"])) == 1:
                agg_flag = True

            if "region" in feature_found and feature_found["region"]:
                match_dict["AccountOwnerRegion__c"] = feature_found["region"]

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

            if "revenue" in feature_found and feature_found["revenue"]:
                agg_flag = True
                match_dict["Total_MRC__c"] = feature_found["revenue"]

            if "account_rtm" in feature_found and feature_found["account_rtm"]:
                match_dict["Account_RTM__c"] = feature_found["account_rtm"]

            if "account_id" in feature_found and feature_found["account_id"]:
                match_dict["AccountId"] = feature_found["account_id"]

            if "asked_info" in feature_found and feature_found["asked_info"]:
                asked_info_flag = True
                for each in set(feature_found["asked_info"]):
                    if each == "Total_MRC__c" and not feature_found.get('stage_name', {}):
                        match_dict['StageName'] = {'$in':["Closed Won - Order Accepted", \
                        "Closed Won – COF Received", "Closed Won – Order Accepted", \
                        "Closed Won – Order Processing", "Closed Won- Cof Received"]}

                    if each == "Win_Ratio":
                        continue
                    else:
                        self.projection[each] = 1

        except Exception as e:
            print traceback.format_exc()
        return asked_info_flag, agg_flag

    def build_mongo_query(self, feature_found, parameters_pass):
        result, result_cleaned = [], []
        win_ratio_flag = False
        operator, resp_text = "", ""
        match_dict = {}
        sum_flag = False
        projection_dict = {}
        format_asked = []
        asked_info_flag = False

        op_dict = { '$gte':[-1], '$gt':[-1, 0], '$lt':[0, 1], '$lte':[1],
              '$eq': [-1, 1]}
        try:
            agg_flag = parameters_pass["agg_flag"]
            asked_attribute = parameters_pass["asked_attribute"]
            org_query = parameters_pass["org_query"]
            user_id, query_id = parameters_pass["user_id"], parameters_pass["query_id"]

            asked_info_flag, agg_flag = self.create_map_dict(parameters_pass, match_dict, feature_found)

            if "Win_Ratio" in feature_found["asked_info"]:
                if 'Total_MRC__c' in self.projection:
                    del self.projection['Total_MRC__c']
                result = self.extract_win_ratio(match_dict, asked_attribute, org_query)
                win_ratio_flag = True

            if not win_ratio_flag:
                if any([True if each in ['Account_Owner__c', 'Product_Type',
                'StageName', 'Product_Line_of_Business',
                'AccountOwnerRegion__c', 'AccountId'] else False
                for each in match_dict]) :#and set(['Total_MRC__c', 'AccountId']) & set(self.projection):
                    agg_flag = True

                if set(match_dict.keys()) & set(['Account_Owner__c']) and set(org_query.split()) & set(['many', 'number', " count"]) and not set(self.projection) & set(['Product_Type', 'Product_Line_of_Business']) :
                    self.projection['Total_MRC__c'] = 1
                    self.projection['Total_ACV__c'] = 1
                    cursor = self.sfdc_database.Deals.find(match_dict, self.projection)
                    format_asked.append("count")
                    result = [document for document in cursor if document]

                if not agg_flag  and match_dict:
                    self.projection['Total_MRC__c'] = 1
                    self.projection['Total_ACV__c'] = 1
                    cursor = self.sfdc_database.Deals.find(match_dict, self.projection)
                    result = [document for document in cursor if document]

                elif agg_flag:
                    if set(['many', 'count', 'number']) & set(org_query.split())\
                    or (set(match_dict.keys()) & set(['StageName']) and set(self.projection) & set(['Name'])):
                        format_asked.append("count")
                    query_cond = []
                    query_cond, operator, query_id = self.build_agg_query(match_dict, asked_attribute, sum_flag, org_query)
                    cursor = self.sfdc_database.Deals.aggregate(query_cond)

                    result = [document for document in cursor if document]

                if not result and match_dict.get("Account_Owner__c", ""):
                    del match_dict["Account_Owner__c"]
                    match_dict["Opportunity_Owner_Name__c"] = feature_found["person_name"]
                    self.projection['Total_MRC__c'] = 1
                    self.projection['Total_ACV__c'] = 1
                    cursor = self.sfdc_database.Deals.find(match_dict, self.projection)
                    result = [document for document in cursor if document]

                for each in result:
                    for key in each:
                        if each[key] == None:
                            each[key] = 'None'
                if operator:
                    result = [doc for doc in result if 'comp' in doc and doc['comp'] not in op_dict[operator]]
            asked_data = deepcopy(self.projection)
            parameters_pass["result"] = result
            parameters_pass["format_asked"] = format_asked
            parameters_pass["asked_data"] = asked_data
            parameters_pass["asked_info_flag"] = asked_info_flag
            parameters_pass["win_ratio_flag"] = win_ratio_flag

            self.projection = {"_id" : 0}
            resp_text, feature_found = self.frame_response(parameters_pass, match_dict, feature_found)

        except Exception:
            print traceback.format_exc(), "error in build_mongo_query"
        return resp_text, feature_found

    def generateExcel(self, parameters_pass, column_name = {}):
        excel_path = ""
        try:
            result = parameters_pass["result"]
            user_id = parameters_pass["user_id"]
            query_id = parameters_pass["query_id"]
            description = parameters_pass["description"]

            prefix = "https://" if self.config["production_server"] else "http://"
            df = pd.DataFrame.from_dict(result)
            df2 = pd.DataFrame.from_dict(description.items())
            # df2[""] = ""

            # df.append(df2)
            # df.insert(0, df2)
            if column_name:
                df = df.rename(columns=column_name)
            # df = pd.concat([df2, df], ignore_index=True)

            if os.path.exists("./web/docs/sfdc") and not os.path.exists("./web/docs/sfdc/proactive"):
                os.makedirs("./web/docs/sfdc/proactive")
            elif not os.path.exists("./web/docs/sfdc"):
                os.makedirs("./web/docs/sfdc")
                os.makedirs("./web/docs/sfdc/proactive")

            actual_path = "./web/docs/sfdc/proactive/sfdc_results_"+str(user_id)+"_"+str(query_id)+'.xlsx'
            writer = pd.ExcelWriter(actual_path, engine='openpyxl')
            df2.to_excel(writer, index=False)
            df.to_excel(writer, startrow=len(df2)+3, index=False)
            writer.save()
            excel_path = "docs/sfdc/proactive/sfdc_results_"+str(user_id)+"_"+str(query_id)+'.xlsx'

        except Exception:
            print traceback.format_exc(), "error in generateExcel"

        return excel_path

    def initial_respose(self, match_dict, company_name):
        new_resp = "This is what I extracted from your query:<br>"
        data_to_excel = {}
        comparator_dict = {'$gte': 'greater than equal to',
        '$lte': 'less than equal to', '$eq': 'equal to', '$gt': 'greater than',
        '$lt': 'less than'}

        map_dict = {'Total_MRC__c': 'MRC Value', 'Opportunity_Owner_Name__c':
        'Opportunity Owner', "Account_RTM__c": 'RTM Status', 'Name':
        'Opportunity'}
        try:
            for each in match_dict:
                if each == "Product_Type":
                    products = match_dict.get('Product_Type', []).get('$in', [])
                    products_ = ", ".join(products[:-1])+' and '+products[-1] if len(products) > 1 else products[0]
                    new_resp += "<b>Product:</b> "+  products_ + "<br>"
                    data_to_excel["Product"] = products_

                elif each == "Product_Line_of_Business":
                    lob = match_dict.get('Product_Line_of_Business', "")
                    new_resp += "<b>Line of Business:</b> "+  lob + "<br>"
                    data_to_excel["Line of Business"] = lob

                elif each == "AccountOwnerRegion__c":
                    regions = match_dict.get('AccountOwnerRegion__c', []).get('$regex', '').split("|")
                    regions = list(set(regions))
                    region_ = ", ".join(regions[:-1]) and regions[-1] if len(regions) > 1 else regions[0]
                    new_resp += "<b>Region:</b> "+  region_ + "<br>"
                    data_to_excel["Region"] = region_

                elif each == "Account_Owner__c":
                    person_name = match_dict.get('Account_Owner__c','').get('$regex', '')
                    new_resp += "<b>Account Owner:</b> "+  person_name.encode('utf-8').title() + "<br>"
                    data_to_excel["Account Owner"] = person_name.encode('utf-8').title()

                elif each == "StageName":
                   stage_list = match_dict.get('StageName','').get('$in', '')
                   stage_ = ", ".join(stage_list[:-1])+" and " + stage_list[-1] if len(stage_list) > 1 else stage_list[0]
                   new_resp += "<b>Stage Name:</b> "+  stage_.decode('utf-8')+ "<br>"
                   data_to_excel["Stage Name"] = stage_

                elif each == "LastModifiedDate":
                    from_date = match_dict[each].get('$gte', '')
                    to_date = match_dict[each].get('$lte', '')
                    new_resp += "<b>Duration: </b> "+ str(from_date)+" <b>-</b> "+str(to_date) +"<br>"
                    data_to_excel["Duration"] = str(from_date)+" to "+str(to_date)

                elif each == "Total_MRC__c":
                    comparison_type = comparator_dict[match_dict[each][0]]
                    val = match_dict[each][1]
                    new_resp += "<b>MRC Value: </b> " + str(comparison_type) + " " + str(val) + "<br>"
                    data_to_excel["Revenue"] = str(comparison_type) + " " + str(val)

                elif each == "AccountId":
                    new_resp += "<b>Company Name: </b> " + str(company_name) + "<br>"
                    data_to_excel["Company Name"] = str(company_name)

                else:
                    new_resp += "<b>"+str(map_dict[each])+"</b>"+": "+match_dict[each]+"<br>"
                    data_to_excel[map_dict[each]] = match_dict[each]

        except Exception as e:
            traceback.format_exc()
        return new_resp, data_to_excel

    def asked_info_response(self, key, parameters_pass):
        resp_text = ""
        excel_path = ""
        map_dict = {'Total_MRC__c': 'MRC Value', 'AccountOwnerRegion__c': 'Region',\
        'Product_Type': 'Product', 'Product_Line_of_Business': 'Line Of Business', \
        'Opportunity_Owner_Name__c': 'Opportunity Owner', 'Account_Owner__c': 'Account Owner',\
        'StageName': 'Opportunity Stage', 'LastModifiedDate': 'Duration', 'Name': 'Opportunity'}

        try:
            result = parameters_pass["result"]
            asked_info = parameters_pass["asked_data"]
            user_id = parameters_pass["user_id"]
            query_id = parameters_pass["query_id"]
            win_ratio_flag = parameters_pass["win_ratio_flag"]
            if len(result) > 5:
                column_name = {}
                if '_id' in result[0]:
                    column_name['_id'] = key
                if 'SummedQuantity' in result[0]:
                    if not win_ratio_flag:
                        if set(['Total_MRC__c']) & set(asked_info):
                            column_name['SummedQuantity'] = 'Total_MRC__c'
                        else:
                            column_name['SummedQuantity'] = 'Count'
                    else:
                        column_name['SummedQuantity'] = 'Average_Win_Ratio'

                excel_path = self.generateExcel(parameters_pass, column_name)
                result = result[:5]

            if result and (asked_info.get('Total_MRC__c', "") or win_ratio_flag):
                if not win_ratio_flag:
                    name_list = "<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8')\
                    +" : ")+str(round(float(each['SummedQuantity']/1000),5)) \
                    if '_id' in each else str(ind+1)+". "+\
                    each[key].encode('utf-8')+": "+\
                    str(round(float(each['Total_MRC__c']/1000),5))
                    for ind, each in enumerate(result) if ( key in each or '_id' in each)])
                    resp_text += "<br><b>"+map_dict[key]+" with MRC Value (USD K): </b><br>"+name_list+"<br>"
                else:
                    name_list = "<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8')\
                    +" : ")+str(round(float(each['SummedQuantity']),5)) if '_id' in
                    each else str(ind+1)+". "+each[key].encode('utf-8')+": "+
                    str(round(float(each['Total_MRC__c']),5))
                    for ind, each in enumerate(result) if (key in each or '_id' in each)])
                    resp_text += "<br><b>"+map_dict[key]+" with average win ratio: </b><br>"+name_list+"<br>"

            elif result:
                name_list = "<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8')) \
                if '_id' in each else str(ind+1)+". "+ each[key].encode('utf-8') for ind, each in enumerate(result)])
                resp_text += "<br><b>"+map_dict[key]+"</b><br>"+name_list+"<br>"
            else:
                resp_text += "<br>Sorry. I did not find data matching these requirements. "
        except Exception as e:
            print traceback.format_exc()
        return resp_text, excel_path

    def create_count_response(self, parameters_pass, asked_info, match_dict, result_count):
        resp_text = ""
        excel_path = ""
        try:
            if asked_info.get('Product_Type',[]) and match_dict.get('StageName', []):
                name_list = "<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8'))\
                +" : "+str(each['SummedQuantity']) \
                 for ind, each in enumerate(result) if '_id' in each])

                resp_text += "<br>Product wise Opportunities: <b><br>"+name_list+" </b><br>"

            elif asked_info.get('Account_Owner__c'):
                resp_text += "<br>Number of Account Owners: <b>"+str(len(result_count))+" </b><br>"

            elif asked_info.get('AccountId'):
                resp_text += "<br>Number of Accounts: <b>"+str(len(result_count))+" </b><br>"

            elif asked_info.get('Name', ''):
                resp_list = []
                if asked_info.get('Total_MRC__c', 0):
                    total_mrc, total_acv = 0, 0
                    for each in result_count:
                        if isinstance(each["_id"], dict):
                            resp_list.append({'OpportunityName': each["_id"]["Name"],
                            "SummedQuantity": each["SummedQuantity"],
                            "AccQuantity": each["AccQuantity"],"Company Name":each["userinfo"][0]["Name"]})

                        total_mrc = total_mrc + each['SummedQuantity']
                        total_acv = total_acv + each['AccQuantity']
                    tmp_txt = "<br><b>MRC Value (USD K): </b>"+str(round(float(total_mrc)/1000, 2))
                    tmp_txt = tmp_txt + "<br><b>ACV Value (USD K): </b>"+str(round(float(total_acv)/1000, 2))+ "<br>"
                    resp_text += "<br><b>Number of Opportunities: </b>"+str(len(result_count))+ tmp_txt

                    if len(resp_list) > 2:
                        column_name = {"SummedQuantity": "MRC Value",
                        "AccQuantity": "ACV Value"}
                        parameters_pass["result"] = resp_list
                        excel_path = self.generateExcel(parameters_pass, column_name)
                        resp_list = resp_list[:2]
                        info = ""
                        for ind, dic in enumerate(resp_list):
                            info += "<b>"+str(ind+1)+". Opportunity Name: "+str(dic["OpportunityName"])+"</b> <br><b>Company Name:</b>"+str(dic["Company Name"])+"<br> MRC: "+str(dic["SummedQuantity"])+"<br> ACV: "+str(dic["AccQuantity"])+"<br>"
                        resp_text += info
                    else:
                        info = ""
                        for ind, dic in enumerate(resp_list):
                            info += "<b>"+str(ind+1)+". Opportunity Name: "+str(dic["OpportunityName"])+"</b> <br><b>Company Name:</b>"+str(dic["Company Name"])+"<br> MRC: "+str(dic["SummedQuantity"])+"<br> ACV: "+str(dic["AccQuantity"])+"<br>"
                        resp_text += info
                else:
                    resp_text += "<br>Number of Opportunities: <b>"+str(len(result_count))+" </b><br>"

            elif match_dict.get('StageName',[]):
                resp_text += "<br>Number of Opportunities: <b>"+str(len(result_count))+" </b><br>"

        except Exception:
            print traceback.format_exc()
        return resp_text, excel_path

    def frame_response(self, parameters_pass, match_dict, feature_found):
        data_to_excel = {}
        excel_link = ""
        excel_path = ""
        new_resp = ""
        resp_text = ""
        try:
            # import pdb; pdb.set_trace()
            result = parameters_pass["result"]
            format_asked = parameters_pass["format_asked"]
            asked_info = parameters_pass["asked_data"]
            asked_info_flag = parameters_pass["asked_info_flag"]
            company_name = parameters_pass["company_name"]
            if not asked_info_flag and match_dict:
                resp_text = "I did not understand. Kindly rephrase your query."

            else:
                new_resp, data_to_excel = self.initial_respose(match_dict, company_name)
                parameters_pass["description"] = data_to_excel

                if "count" in format_asked:
                    resp_text, excel_path = self.create_count_response(parameters_pass, asked_info, match_dict, result)

                elif asked_info.get('Product_Type', ""):
                    resp_text, excel_path = self.asked_info_response('Product_Type',
                    parameters_pass)

                elif asked_info.get('Account_Owner__c', ""):
                    resp_text, excel_path = self.asked_info_response('Account_Owner__c',
                     parameters_pass)

                elif asked_info.get('Product_Line_of_Business', ""):
                    resp_text, excel_path = self.asked_info_response('Product_Line_of_Business',
                    parameters_pass)

                elif asked_info.get('AccountOwnerRegion__c',''):
                    resp_text, excel_path = self.asked_info_response('AccountOwnerRegion__c',
                    parameters_pass)

                elif asked_info.get('Name',''):
                    resp_text, excel_path = self.asked_info_response('Name',
                    parameters_pass)

                elif asked_info.get('AccountId',''):

                    if result:
                        if asked_info.get("Total_MRC__c", 0):
                            result = [{"AccountId": each['userinfo'][0]['Name'],
                            "RTM Status": each['userinfo'][0]['Account_RTM__c'],
                            "SummedQuantity": each['SummedQuantity'],
                            'AccQuantity': each['AccQuantity']}
                            for each in result if each['userinfo']]
                            parameters_pass["result"] = result
                        else:
                            result = [{"AccountId": each['userinfo'][0]['Name'],
                            "RTM Status": each['userinfo'][0]['Account_RTM__c']}
                            for each in result if each['userinfo']]
                            parameters_pass["result"] = result

                    if len(result) > 5:
                        column_name = {}
                        if '_id' in result[0]:
                            column_name['_id'] = 'Name Of Account'
                        if 'SummedQuantity' in result[0]:
                            column_name['SummedQuantity'] = 'Total_MRC__c'
                        excel_path = self.generateExcel(parameters_pass, column_name)
                        result = result[:5]
                    if result and asked_info.get("Total_MRC__c", 0):
                        name_list = "<br>".join([str(ind+1) + ". " + str(each['AccountId'].encode('utf-8'))\
                        +": <br> MRC Value: "+str(each['SummedQuantity'])\
                        + ": <br> ACV Value: "+str(each['AccQuantity'])\
                        for ind, each in enumerate(result)])
                        resp_text += "<br><b>Accounts with MRC and ACV (USD K): </b><br>"+name_list+"<br>"

                    elif result:
                        name_list = "<br>".join([str(ind+1) + ". " + str(each['AccountId'].encode('utf-8'))\
                        +": "+str(each['RTM Status'])\
                        for ind, each in enumerate(result)])
                        resp_text += "<br><b>Accounts with RTM Status: </b><br>"+name_list+"<br>"

                    else:
                        resp_text += "<br>Sorry. I did not find data matching these requirements."

                elif asked_info.get('Total_MRC__c', "") and \
                (match_dict.get('Account_Owner__c','') or match_dict.get('Product_Type', []) \
                or match_dict.get('AccountOwnerRegion__c', []) or match_dict.get('StageName', [])) \
                or match_dict.get('Product_Line_of_Business', ""):

                    if match_dict.get('Account_Owner__c',''):
                        person_name = match_dict.get('Account_Owner__c','').get('$regex', '')

                        if result:
                            if asked_info.get('AccountId', ''):
                                name_list = "<br>".join([str(ind+1)+". "+str(each['userinfo'][0]['Name'].encode('utf-8')\
                                +" : ")+str(round(float(each['SummedQuantity']/1000),5)) \
                                if '_id' in each else str(ind+1)+". "+\
                                each['AccountId'].encode('utf-8')+" : "\
                                +str(round(float(each['Total_MRC__c']/1000),5)) for ind, each in enumerate(result)])

                                resp_text += "<br><b>Accounts with revenue (USD K): </b>"+name_list+"<br>"

                            elif asked_info.get('Total_MRC__c', ''):
                                total_val = 0
                                for each in result:
                                    total_val = total_val + each['SummedQuantity']
                                resp_text += "<br><b>MRC Value (USD K): </b><br>" + str(round(float(total_val/1000),5))+" <br>"
                                resp_text += "<b>ACV Value (USD K): </b>" +str(round(float(result[0]['AccQuantity']/1000),5))+" <br>"

                        else:
                            resp_text += "<br><b>MRC Value (USD K):</b> "+str(0)+" <br>"

                    elif match_dict.get('Product_Type', []):
                        if result:
                            if len(result) > 1:
                                name_list = "<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8')\
                                +" : ")+str(round(float(each['SummedQuantity']/1000),5)) \
                                if '_id' in each else str(ind+1)+". "+\
                                each["Product_Type"].encode('utf-8')+": "+\
                                str(round(float(each['Total_MRC__c']/1000),5))
                                for ind, each in enumerate(result) if ("Product_Type" in each or '_id' in each)])

                                resp_text += "<br><b>MRC Value per Product (USD K): </b><br>" +name_list+" <br>"
                            else:
                                resp_text += "<br><b>MRC Value (USD K): </b>" +str(round(float(result[0]['SummedQuantity']/1000),5))+" <br>"
                                resp_text += "<b>ACV Value (USD K): </b>" +str(round(float(result[0]['AccQuantity']/1000),5))+" <br>"

                        else:
                            resp_text += "<br><b>MRC Value (USD K): </b>" +str(0)+" <br>"

                    elif match_dict.get('AccountOwnerRegion__c', []):

                        if result:
                            if asked_info.get('AccountId', ''):
                                name_list = "<br>".join([str(ind+1)+". "+str(each['userinfo']['Name'].encode('utf-8')\
                                +" : ")+str(round(float(each['SummedQuantity']/1000),5)) \
                                if '_id' in each else str(ind+1)+". "+\
                                each['Name'].encode('utf-8')+" : "\
                                +str(round(float(each['Total_MRC__c']/1000),5)) for ind, each in enumerate(result)])
                                resp_text += "<b>Accounts with MRC Value (USD K): </b><br>"+name_list
                            elif asked_info.get("Total_MRC__c", ""):
                                name_list = "<br>".join([str(round(float(each['SummedQuantity']/1000),5)) \
                                if '_id' in each else str(round(float(each['Total_MRC__c']/1000),5)) for ind, each in enumerate(result)])
                                resp_text += "<br><b>MRC Value (USD K): </b>"+name_list+"<br>"

                            else:
                                name_list = "<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8')\
                                +" : ")+str(round(float(each['SummedQuantity']/1000),5)) \
                                if '_id' in each else str(ind+1)+". "+\
                                each['AccountOwnerRegion__c'].encode('utf-8')+" : "\
                                +str(round(float(each['Total_MRC__c']/1000),5)) for ind, each in enumerate(result)])
                                resp_text += "<br><b>Region with MRC Value (USD K): </b> "+name_list+"<br>"
                            # resp_text += "It is  : <b>"+str(result[0]['_id'].encode('utf-8'))+"</b> with revenue <b>Thousand USD "+str(round(float(result[0]['SummedQuantity']))/1000)+"</b>"
                        else:
                            resp_text += "<br>Sorry. I did not find data matching these requirements."

                    elif match_dict.get('StageName', []):

                        if result:
                            name_list = "<br>".join([str(ind+1)+". "+str(each['_id'].encode('utf-8')\
                            +" : ")+str(round(float(each['SummedQuantity']/1000),5)) \
                            if '_id' in each else str(ind+1)+". "+\
                            each['StageName'].encode('utf-8')+" : "\
                            +str(round(float(each['Total_MRC__c']/1000),5)) for ind, each in enumerate(result)])
                            resp_text += "<br><b>Stage Name with MRC Value (USD K): </b> "+name_list+"<br>"
                            # resp_text += "It is  : <b>"+str(result[0]['_id'].encode('utf-8'))+"</b> with revenue <b>Thousand USD "+str(round(float(result[0]['SummedQuantity']))/1000)+"</b>"
                        else:
                            resp_text += "<br>Sorry. I did not find data matching these requirements."

                    elif match_dict.get('Product_Line_of_Business', ""):

                        if result:
                            name_list = "<br>".join([str(round(float(each['SummedQuantity']/1000),5)) \
                            if '_id' in each else str(round(float(each['Total_MRC__c']/1000),5)) for ind, each in enumerate(result)])

                            resp_text += "<br><b>Line of Business with MRC Value (USD K): </b> "+name_list+"<br>"
                            # resp_text += "It is  : <b>"+str(result[0]['_id'].encode('utf-8'))+"</b> with revenue <b>Thousand USD "+str(round(float(result[0]['SummedQuantity']))/1000)+"</b>"
                        else:
                            resp_text += "<br>Sorry. I did not find data matching these requirements."

                elif asked_info.get('Total_MRC__c','') and match_dict.get('LastModifiedDate',{}):
                    if result:
                        name_list = "<br>".join([str(round(float(each['SummedQuantity']/1000), 2))\
                        if '_id' in each else str(round(float(each['Total_MRC__c']/1000), 2))\
                        for ind, each in enumerate(result)])
                        resp_text += "<b><br>MRC Value (USD K): </b>"+name_list+"<br>"

                    else:
                        resp_text += "<br>Sorry. I did not find data matching these requirements."

                elif parameters_pass.get('win_ratio_flag', False):
                    name_list = "<br>".join([str(each["_id"])+ ": "+ str(each["SummedQuantity"]) for each in result])
                    resp_text += "<b><br>Average Win Ratio: </b><br>"+name_list+"<br>"

            if resp_text:
                resp_text = new_resp + resp_text
                if excel_path:
                    print "excel_path", excel_path
                    resp_text = resp_text + "<br>For detailed statement click on excel below<br><div class='document_msg'><a href='javascript:void(0)' class='docName' data_file=" + excel_path + ">"+ "SDFC Results"+ '</a><div class="downloadDoc"><a href="' + excel_path + '"></a></div><div class="clear"></div></div>'

        except Exception as error:
            print traceback.format_exc()

        return resp_text, feature_found

    # def find_association(self, query):
    #     found_list, tmp_list = [], []
    #     associated_to = ['other', 'all', 'different', 'else']
    #     for ind, token in enumerate(query.split()):
    #         if token in associated_to:
    #             found_list.append((token, query.split()[ind+1]))
    #
    #     return found_list

    def findLatest(self, found_comp):
        found_dict = {}
        if found_comp:
            found_dict = found_comp[0]
        for each in found_comp:
            if each['LastActivityDate'] > found_dict['LastActivityDate']:
                found_dict = each
        return found_dict

    def get_account_id(self, company_name):
        account_id = ""
        cleaned_name = self.clean_obj.synonymsMatch(company_name)
        cursor = self.sfdc_database.SFAccounts.find({"Name": {'$regex': cleaned_name, '$options': "i"}})
        found_data = [doc for doc in cursor]
        found_comp = [each for each in found_data if each["Name"].lower() == cleaned_name.lower()]
        if not found_comp:
            found_comp = [each for each in found_data if self.clean_obj.synonymsMatch(each["Name"], True).lower() == cleaned_name.lower()]
        if len(found_comp) > 1:
            latest_entry = self.findLatest(found_comp)
            account_id = latest_entry["Id"]
        elif found_comp:
            account_id = found_comp[0]["Id"]
        return account_id

    def feature_executor(self, query, person_name, company_name, user_id, query_id):
        feature_found = {}
        parameters_pass = {}
        map_dict = {'Total_MRC__c': 'revenue', 'AccountOwnerRegion__c': 'region',\
        'Product_Type': 'product_type', 'Product_Line_of_Business': 'line_of_business', \
        'Opportunity_Owner_Name__c': 'person_name', 'Account_Owner__c': 'person_name',\
        'StageName': 'stage_name'}

        org_query = deepcopy(query)
        agg_flag, comparison_flag = False, False
        aggregation_words = ["min", "max", "most", "much", "largest", "maximum",
        "minimum", "many", "number of", "count", "biggest", 'best', 'list',
        'total', 'highest', 'top']

        try:
            if person_name:
                feature_found["person_name"] = person_name
                query = query.replace(person_name.lower(), "")

            if company_name:
                feature_found["account_id"] = self.get_account_id(company_name)

            asked_attribute = list(set(aggregation_words) & set(query.split()))
            if asked_attribute:
                agg_flag = True
            query = str(query).translate(None, string.punctuation)
            query = " ".join([each for each in query.lower().split() if each not in self.remove_words])

            class_methods = [self.extractRegion, self.extractOpportuntyStage,
            self.extractProduct, self.extractLoB, self.extractOpportuntyType,
            self.extract_revenue, self.extractDate, self.extractRTM,
            self.extractAccountInfo]

            for each_method in class_methods:
                query = each_method(query, org_query, feature_found)

            #
            # if redis_json:
            #     if len(feature_found["asked_info"]) > 1:
            #         found_list = self.find_association(query)
            #
            #     for each in feature_found["asked_info"]:
            #         if map_dict[each] in redis_json and not feature_found.get(map_dict[each],""):
            #             feature_found[map_dict[each]] = redis_json[map_dict[each]]
            #             feature_found["asked_info"].remove(each)
            parameters_pass = {
            "agg_flag": agg_flag,
            "asked_attribute": asked_attribute,
            "org_query": org_query,
            "user_id": user_id,
            "query_id": query_id,
            "company_name": company_name
            }
            resp_text, feature_found = self.build_mongo_query(feature_found, parameters_pass)

        except Exception as error:
            print error, "error in feature extractor"
        return resp_text, feature_found


if __name__ == '__main__':
    while  True:
        query = raw_input("\nenter query\n")
        person_name = raw_input("\nperson_name\n")
