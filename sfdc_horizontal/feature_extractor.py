# -*- coding: utf-8 -*-
import json
import os
import re
import traceback
import string
import datetime
import pandas as pd
import regex
from dateutil.relativedelta import relativedelta
from nltk import PorterStemmer, ngrams
from nltk.corpus import stopwords
from pymongo import MongoClient
from copy import deepcopy
# from datetime import datetime
from itertools import compress
# from date_extractor import DateExtractor
# from FY_date_extractor import *
from sfdc_horizontal.FY_date_extractor import *
from helper.cleaner import Cleaner

class FeatureExtractor(object):
    """docstring for FeatureExtractor."""
    def __init__(self):
        with open("./web/config.json") as filename:
            self.config = json.load(filename)
        # self.date_obj = DateExtractor()
        self.remove_words = set(stopwords.words('english'))
        self.remove_words = list(set(self.remove_words) - set(['before','won', "at",
        'more','after', 'than', 'who', 'what', 'this', 'above', 'since',
        'between', "it", "not", "no"]))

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
                'abov'],

            'or_greater': [
                'or greater', 'or more', 'or above', 'or abov', 'or higher',
                'not below', 'not lesser than', 'not less than',
                "more than equal", 'at least', 'atleast'],

            'and_lesser': [
                'within', 'less than', 'lower', 'lower thn', 'under',
                'till', 'not above', 'not abov', 'not more than', 'not more thn',
                'and less'],

            'or_lesser': [
                'or lesser', 'and lesser', 'and below', 'or below', 'or less',
                'not grtr than', 'not grtr thn', 'not higher than',
                'not greater than', 'not greater thn', 'maximum', 'max',
                'below', "less than equal", 'upto', 'up to'],
            'equal_to': ['equal']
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
        with open("./sfdc_horizontal/asked_data.json") as asked_file:
            asked_info = json.loads(asked_file.read())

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
                        if k not in feature_found:
                            feature_found["asked_info"].append(k)
                        break
            if org_query.split()[0] == "who" and 'AccountId' not in feature_found["asked_info"]:
                if "Account_Owner__c" not in feature_found["asked_info"]:
                    feature_found["asked_info"].append('Opportunity_Owner_Name__c')

            if not feature_found["asked_info"] or (len(feature_found["asked_info"]) == 1 and "Total_MRC__c" in feature_found["asked_info"]):
                if any(map(lambda x:x in org_query.lower(), ["opportunit", "funnel", "pipeline"])):
                    feature_found["asked_info"].append('Name')

            if "stage_name" in feature_found or ("top" in org_query and not feature_found.get('account_rtm', '')):
                feature_found["asked_info"].append('Total_MRC__c')

        except Exception:
            print traceback.format_exc(), "error in extractAccountInfo"
        return query

    def extractRTM(self, query, org_query, feature_found):
        replace_words = []
        with open("./sfdc_horizontal/account_rtm.json") as rtm_file:
            account_rtm = json.loads(rtm_file.read())
        try:
            if 'mecaa' in org_query.lower():
                ind = org_query.lower().split().index("mecaa")
                if len(org_query.split()) >= ind+2:
                    if set(["rtm", "accountrtm", "status"]) & set(org_query.split()[ind-1:ind+2]):
                        del feature_found["region"]
                        feature_found["account_rtm"] = "mecaa"

            for key, val in account_rtm.items():
                if any(map(lambda x:x in query, val)):
                    feature_found["account_rtm"] = key
                    replace_words.extend(list(set(query.split()) & set(val)))
                    break

            if feature_found.get("account_rtm",""):
                for each in replace_words:
                    query = query.replace(each.lower(), "")
        except Exception:
            print traceback.format_exc(), " error in extractRTM"

        return query

    def extractLoB(self, query, org_query, feature_found):
        with open("./sfdc_horizontal/lob.json") as lob_file:
            lob = json.loads(lob_file.read())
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
        with open("./sfdc_horizontal/region.json") as region_file:
            region = json.loads(region_file.read())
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
        with open('./sfdc_horizontal/product.json') as product_file:
            product_type = json.loads(product_file.read())
        feature_found["product_type"] = []
        replace_words = []
        try:
            for key, val in product_type.items():
                # for each in val:
                val_reg = "|".join(val)
                found_product = re.findall(r'\b({})\b'.format(val_reg), query, flags = re.I)
                if found_product:

                    if key not in feature_found["product_type"]:
                        feature_found["product_type"].append(key)
                        replace_words.extend(found_product)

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
                    feature_found["Opportunity_Type_Category__c"] = each
                    break

            if feature_found.get("Opportunity_Type_Category__c", ""):
                query = query.replace(feature_found["Opportunity_Type_Category__c"].lower(), "")

        except Exception:
            print traceback.format_exc(), "error in extractOpportuntyType"
        return query

    def extractIndustry(self, query, org_query, feature_found):

        try:
            tmp = []
            with open('./sfdc_horizontal/industry.json') as industry_file:
                industry_type = json.loads(industry_file.read())

            for key, val in industry_type.items():
                val_list = list(set(reduce(lambda x,y: x+y, val.values())))

                if " "+key+" " in " "+query+" ":
                    if not key in val:
                        tmp.extend(val_list)
                    else:
                        tmp.extend(industry_type[key][key])
                elif any(map(lambda x:" "+x+" " in " "+query+" ", val)):
                    tmp.extend(industry_type[key][filter(lambda x:x in query, val)[0]])
            if tmp:
                feature_found["Industry"] = tmp
        except Exception as e:
            print traceback.format_exc()
        return query

    def extractOpportuntyStage(self, query, org_query, feature_found):
        alternatives = {'open opportunit': "Opportunity pipeline",
        'funnel opportunit': "Opportunity pipeline",
        'funnel': "Opportunity pipeline", "pipeline": "Opportunity pipeline",
        'opportunity funnel': "Opportunity pipeline", 'closed':"won"}

        stage_name = { "Lost": [ "Closed Dropped", "Closed Lost"], "Duplicate":
        ["Closed Duplicate"], "Won": ["Closed Won - Order Accepted", "Closed Won – COF Received",
        "Closed Won – Order Accepted", "Closed Won – Order Processing", "Closed Won- Cof Received"
        ], "Win": ["Closed Won - Order Accepted", "Closed Won – COF Received",
        "Closed Won – Order Accepted", "Closed Won – Order Processing", "Closed Won- Cof Received"
        ], "Opportunity pipeline": ["Identified Opportunity", "Proposal Sent",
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
                    found_vals = [value[ind] for ind, val in enumerate(stemmed_val) if set(val.split()) & set(stemmed_query.split()) and len(set(val.split()) & set(stemmed_query.split())) == len(val.split())]
                    found_key = key if " ".join([self.stemmer.stem(each) for each in key.split()]) in stemmed_query else ""

                    if found_vals:
                        feature_found["stage_name"] = {'$in': found_vals}
                        replace_words.extend(found_vals)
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
        replace_words = []
        date_dict = {}
        date_var = ["***", "one", "two", "three", "four", "five", "six", \
        "seven", "eight", "nine", "ten"]
        try:
            query = query.replace('this month', "from 1st of this month till today")
            date, replace_words = fiscalYearExtractor(org_query.lower())
            for each in replace_words:
                if each in query:
                    query = query.replace(each, "")
            # if not any(map(lambda x:any(x), date)):
            #     date, query = self.date_obj.extract_data(query)
            #
            # if not any(map(lambda x:any(x), date)) and 'last year' in org_query:
            #     query = org_query.replace("last year", "last 1 year")
            #     date, query = self.date_obj.extract_data(query)

            fin_date = [each_dic["fin date"].split('T')[0] for each_dic in date if each_dic["fin date"]]
            start_date = [ each_dic["start date"].split('T')[0] for each_dic in date if each_dic["start date"]]
            date = fin_date + start_date
            date.sort()
            if date:
                date_dict["$gte"] = date[0]
                date_dict["$lte"] = date[1]

            feature_found["date"] = date_dict
        except Exception:
            print traceback.format_exc(), "error in extractDate"
        return query

    def extract_revenue(self, query, org_query, feature_found):
        op_list = []
        replace_words = []
        operator, val_compare = "", 0
        tmp_dict = {}
        op_type = {
                'and_greater': '$gt',
                'or_greater': '$gte',
                'and_lesser': '$lt',
                'or_lesser': '$lte',
                'equal_to': '$eq'
        }
        neg_dict = {
            '$lte': '$gt',
            '$lt': '$gte',
            '$gte': '$lt',
            '$gt': '$lte',
            '$ne': '$eq'
        }

        try:
            bil_mil = ""
            num_rx = regex.compile(r"((mrc|revenue)\s?(is|of))?\s?(\d+)\s?(millions?|mill?|billion|bil?|thousands?|dollars?|USD|\$|(m|k|b)\b)?|us(d|\$)?\s?(\d+)\s?(millions?|mill?|billion|thousands?|bil?|(m|k|b)\b)")
            op_rx = regex.compile(r'\b(\L<ops>)\b', ops=self.op_word_mapping.keys())
            while True:
                tmp_list = []
                _num = num_rx.search(query)
                _op = op_rx.search(query)

                if _op and _num:
                    replace_words.extend(list(filter(None, _num.groups())))
                    if _num.groups()[3]:
                        num = int(_num.groups()[3])
                        bil_mil = str(_num.groups()[4])
                    elif _num.groups()[7]:
                        num = int(_num.groups()[7])
                        bil_mil = str(_num.groups()[8])

                    if bil_mil in ['billion', 'bil', 'b']:
                        num *= 1000000000
                    if bil_mil in ['million', 'mil', 'm']:
                        num *= 1000000
                    if bil_mil in ['thousand', 'thousands', 'k']:
                        num *= 1000
                    tmp_list.append(num)

                    replace_words.extend(list(filter(None, _op.groups())))
                    op = _op.groups()[0]
                    operator = self.op_word_mapping[op]
                    tmp_list.append(operator)

                elif _num:
                    replace_words.extend(list(filter(None, _num.groups())))
                    num = int(_num.groups()[3])
                    bil_mil = str(_num.groups()[4])
                    if bil_mil in ['billion', 'bil', 'b']:
                        num *= 1000000000
                    if bil_mil in ['million', 'mil', 'm']:
                        num *= 1000000
                    if bil_mil in ['thousand', 'thousands', 'k']:
                        num *= 1000
                    tmp_list.append(num)

                if tmp_list:
                    op_list.append(tmp_list)
                    for each in replace_words:
                        query = query.replace(each, "", 1)
                else:
                    break

            zero_rx = regex.compile(r'\b(zero|0|no|not)\b.*(mrc|revenue|sales?|profit)')
            non_zero_rx = regex.compile(r'((not|non)\s?\b(zero|0)\b).*(mrc|revenue|sales?|profit)')

            negation = regex.compile(r'^(?=.*(not|no))(?=.*(mrc|revenue|sales?|profit))(?=.*('+"|".join(set(replace_words))+r')).*$', re.M)
            neg = negation.search(query)

            if op_list:
                if len(op_list) > 1 and all(map(lambda x:len(x)==1, op_list)):
                    sorted(op_list)
                    tmp_dict['$gte'] = op_list[0][0]
                    tmp_dict['$lte'] = op_list[1][0]

                else:
                    for each in op_list:
                        operator = op_type[each[1]] if len(each) >1 else ""
                        val_compare = each[0]
                        if not neg:
                            if operator:
                                tmp_dict[operator] = val_compare
                            else:
                                tmp_dict["$eq"] = val_compare
                        else:
                            if operator:
                                tmp_dict[neg_dict[operator]] = val_compare
                            else:
                                tmp_dict["$ne"] = val_compare
            elif non_zero_rx.search(query):
                tmp_dict["$ne"] = 0
            elif zero_rx.search(query):
                tmp_dict["$eq"] = 0
            if tmp_dict:
                feature_found["Total_MRC__c"] = deepcopy(tmp_dict)

        except Exception:
            print traceback.format_exc()
        return query

    def extract_win_ratio(self, match_dict, asked_attribute, org_query, industry_flag):

        min_att = ["min", "minimum", "least", "worst", "lowest"]
        max_att = ["max", "maximum", "most", "biggest", "largest", "best",
        "highest"]
        query_cond = []
        skip_del, no_record_win_ratio = False, False
        win_ratio = ""
        win_rat = 0
        sum_flag = True
        final_result, result = [], []
        match_dict_copy = deepcopy(match_dict)

        match_dict_copy["StageName"] = {'$in':["Closed Won - Order Accepted",
        "Closed Won – COF Received", "Closed Won – Order Accepted",
        "Closed Won – Order Processing", "Closed Won- Cof Received"]}
        query_cond, query_id, not_count_format = self.build_agg_query(match_dict_copy, asked_attribute, sum_flag, org_query)
        cursor = self.sfdc_database.SFDeals.aggregate(query_cond)
        result_one = [document for document in cursor if document]
        query_id = query_id.replace("$", "")
        if query_id in match_dict_copy: skip_del = True
        to_query = [each_dict['_id'] for each_dict in result_one]
        match_dict_copy[query_id] = {'$in':to_query}
        match_dict_copy["StageName"] = {'$in':["Closed Dropped", "Closed Lost"]}

        query_cond, query_id, not_count_format = self.build_agg_query(match_dict_copy, asked_attribute, sum_flag, org_query)
        query_id = query_id.replace("$", "")
        cursor = self.sfdc_database.SFDeals.aggregate(query_cond)
        result_two = [document for document in cursor if document]
        if industry_flag:
            sum_one, sum_two = 0, 0
            for each in result_one:
                sum_one = sum_one + each["SummedQuantity"]
            for each in result_two:
                sum_two = sum_two + each["SummedQuantity"]
            # final_result = [{"SummedQuantity": float(sum_one)/float(sum_two)}]
            if sum_two:
                final_result = [{"SummedQuantity": float(sum_one)/float(sum_two)}]
            else:
                no_record_win_ratio = True
        else:
            if result_one and result_two:
                for each_one in result_one:
                    for each_two in result_two:
                        if each_one['_id'] == each_two['_id']:
                            final_result.append({"_id": each_one['_id'], "SummedQuantity":
                            (float(each_one['SummedQuantity'])/float(each_two['SummedQuantity']))})
            else:
                no_record_win_ratio = True

        if set(org_query.split()) & set(min_att):
            result = sorted(final_result, key=lambda k: k['SummedQuantity'])[:1]
        elif set(org_query.split()) & set(max_att):
            result = sorted(final_result, key=lambda k: k['SummedQuantity'], reverse=True)[:1]
        else:
            result = final_result
        del match_dict_copy["StageName"]
        if not skip_del: del match_dict_copy[query_id]
        return result, no_record_win_ratio

    def build_agg_query(self, match_dict, asked_attribute, sum_flag, org_query):
        query_cond = []
        id_list = []
        apply_projection = False
        operator = ""
        not_count_format = False
        mongo_query = {"$group":{}}
        required_project = {'Opportunity_Owner_Name__c':1,
        "Account_Owner__c":1, "AccountOwnerRegion__c":1, "Product_Type":1,
        "Product_Line_of_Business":1, "Opportunity_Type_Category__c":1}
        try:
            if match_dict:
                m_dict =  deepcopy(match_dict)
                if match_dict.get('Total_MRC__c', []):
                    del m_dict['Total_MRC__c']
                    self.projection['Total_MRC__c'] = 1
                    self.projection['Total_ACV__c'] = 1
                if match_dict.get('Industry', ''):
                    del m_dict['Industry']
                if match_dict.get('Account_RTM__c', ''):
                    del m_dict['Account_RTM__c']
                if m_dict:
                    query_cond.append({"$match": m_dict})

            if "Opportunity_Owner_Name__c" in self.projection:
                mongo_query["$group"]["_id"] = "$Opportunity_Owner_Name__c"

            if "Account_Owner__c" in self.projection and "_id" not in mongo_query["$group"]:
                mongo_query["$group"]["_id"] = "$Account_Owner__c"

            if "AccountId" in self.projection:
                mongo_query["$group"]["_id"] = "$AccountId"

            if "Product_Type" in self.projection:
                mongo_query["$group"]["_id"] = "$Product_Type"

            if "Industry" in self.projection:
                mongo_query["$group"]["_id"] = "$Industry"

            if "_id" not in mongo_query["$group"]:
                for each in self.projection:
                    if each in ["Opportunity_Owner_Name__c","Account_Owner__c", "AccountOwnerRegion__c", "Product_Line_of_Business", "Name", "Industry", "Account_RTM__c"]:
                        mongo_query["$group"]["_id"] = "$"+ each

            if set(self.projection) & set(["Total_MRC__c"]) and not sum_flag:
                mongo_query["$group"]["SummedQuantity"] = {"$sum":"$Total_MRC__c"}
                mongo_query["$group"]["AccQuantity"] = {'$sum': '$Total_ACV__c'}
                if match_dict.get('Total_MRC__c', {}):
                    apply_projection = True

            else:
                mongo_query["$group"]["SummedQuantity"] = {"$sum":1}

            if set(["Opportunity_Owner_Name__c", "Opportunity_Owner_Name__c", "Product_Type", "AccountOwnerRegion__c", "Product_Line_of_Business", "AccountId"]) & set(match_dict.keys())\
            and "_id" not in mongo_query["$group"]:

                mongo_query["$group"]["_id"] = "$"+ list(set(["Opportunity_Owner_Name__c", \
                "Opportunity_Owner_Name__c", "Product_Type", "AccountOwnerRegion__c",
                "Product_Line_of_Business", "AccountId"]) & set(match_dict.keys()))[0]

            elif "_id" not in mongo_query["$group"]:
                mongo_query["$group"]["_id"] = None
                if 'Total_MRC__c' in self.projection:
                    mongo_query["$group"]["SummedQuantity"] = {"$sum":"$Total_MRC__c"}
                    mongo_query["$group"]["AccQuantity"] = {'$sum': '$Total_ACV__c'}
                else:
                    mongo_query["$group"]["SummedQuantity"] = {"$sum":1}

            if mongo_query:
                query_cond.append(mongo_query)

            if mongo_query["$group"]["_id"] in ["$AccountId", "$Account_RTM__c", "$Industry"]:
                localField = "_id"
                mongo_query["$group"]["_id"] = "$AccountId"
                if mongo_query["$group"]["_id"] in ["$Name", "$Industry"]:
                    mongo_query["$group"]["_id"] = {"AccountId":'$AccountId'}
                    localField = "_id.AccountId"

                query_cond.extend([{"$lookup": { "from": "SFAccounts",
                "localField": localField,"foreignField": "Id","as": "userinfo"}},
                {'$project': {'userinfo.Name':1, 'userinfo.Account_RTM__c':1,
                "userinfo.Industry":1, 'SummedQuantity':1, "AccQuantity":1}}])

                if apply_projection and match_dict.get('Account_RTM__c', ''):
                    project_val = match_dict.get('Total_MRC__c', {})
                    if self.projection.get('Industry', []):
                        project_val = {"$gte":0}
                    query_cond.append({"$match":{'$and':[{'SummedQuantity':project_val
                     }], "userinfo.Account_RTM__c":{'$regex':
                     match_dict.get('Account_RTM__c', ''), '$options': 'i'}}})

                elif apply_projection:
                    project_val = match_dict.get('Total_MRC__c', {})
                    if self.projection.get('Industry', []):
                        project_val = {"$gte":0}
                    query_cond.append({"$match":{'$and':[{'SummedQuantity':
                     project_val}]}})

                elif match_dict.get('Account_RTM__c', ''):
                    query_cond.append({"$match":{"userinfo.Account_RTM__c":{'$regex':
                     match_dict.get('Account_RTM__c', ''), '$options': 'i'}}})
            elif apply_projection:
                project_val = match_dict.get('Total_MRC__c', {})
                query_cond.append({"$match":{'$and':[{'SummedQuantity':
                 project_val}]}})

            if any(map(lambda x:x in asked_attribute, ["max", "maximum",
            "most", "biggest", "largest", "best", "highest", 'top'])) and not sum_flag:
                not_count_format = True
                if 'top' in org_query:
                    count = re.findall(r'top\s?(\d+)', org_query)

                    if not count:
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
            "least", "worst", "lowest"])) and not sum_flag:
                query_cond.append({"$sort":{"SummedQuantity":1}})
                query_cond.append({"$limit":1})
            else:
                query_cond.append({'$sort':{'SummedQuantity':1}})
            # print query_cond, "obatained match_dict"
            # if query_cond:
                # query_cond
        except Exception:
            print traceback.format_exc(), "error in build_agg_query"
        return query_cond, mongo_query["$group"]["_id"], not_count_format

    def create_map_dict(self, parameters_pass, match_dict, feature_found):
        org_query = parameters_pass["org_query"]
        asked_info_flag = False
        try:
            feature_found = {each:feature_found[each] for each in feature_found if feature_found[each]}
            if any(map( lambda x:x in org_query, ['what', 'which'])) and any(map( lambda x:x in org_query, ['sell', 'sold', 'selling', 'purchase'])):
                if not feature_found.get("product_type", []):
                    feature_found["asked_info"].append('Product_Type')

            if "region" in feature_found and feature_found["region"]:
                match_dict["AccountOwnerRegion__c"] = feature_found["region"]

            if "stage_name" in feature_found and feature_found["stage_name"]:
                match_dict["StageName"] = feature_found["stage_name"]

            if "Opportunity_Type_Category__c" in feature_found and feature_found["Opportunity_Type_Category__c"]:
                match_dict['Opportunity_Type_Category__c'] = feature_found["Opportunity_Type_Category__c"]

            if "line_of_business" in feature_found and feature_found["line_of_business"]:
                match_dict["Product_Line_of_Business"] = feature_found["line_of_business"]

            if "product_type" in feature_found and feature_found["product_type"]:
                match_dict["Product_Type"] = {'$in':feature_found["product_type"]}

            if "person_name" in feature_found and feature_found["person_name"]:
                match_dict["Opportunity_Owner_Name__c"] = {"$regex": feature_found["person_name"], "$options": 'i'}

            if "date" in feature_found and feature_found['date']:
                match_dict['CreatedDate'] = feature_found['date']

            if "Total_MRC__c" in feature_found and feature_found["Total_MRC__c"]:
                match_dict["Total_MRC__c"] = feature_found["Total_MRC__c"]

            if "account_rtm" in feature_found and feature_found["account_rtm"]:
                match_dict["Account_RTM__c"] = feature_found["account_rtm"]

            if "AccountId" in feature_found and feature_found["AccountId"]:
                match_dict["AccountId"] = feature_found["AccountId"]

            if "Industry" in feature_found and feature_found["Industry"]:
                match_dict["Industry"] = feature_found["Industry"]

            if "asked_info" in feature_found and feature_found["asked_info"]:
                for each in set(feature_found["asked_info"]):
                    if (each == "Total_MRC__c" or match_dict.get("Total_MRC__c",[])) and not feature_found.get('stage_name', {}):
                        match_dict['StageName'] = {'$in':["Closed Won - Order Accepted", \
                        "Closed Won – COF Received", "Closed Won – Order Accepted", \
                        "Closed Won – Order Processing", "Closed Won- Cof Received"]}
                    # if each in ["Opportunity_Owner_Name__c", "Account_Owner__c"] and feature_found.get('person_name', ""):
                    #     if not re.search(r"\b"+str(feature_found["person_name"])+r"\b", org_query, flags=re.I):
                    #         del match_dict["Opportunity_Owner_Name__c"]

                    if  each not in match_dict:
                        asked_info_flag = True
                        self.projection[each] = 1

            if "AccountId" in match_dict and len(self.projection)<=1:
                asked_info_flag = True
                self.projection["AccountId"] = 1

            if asked_info_flag and not match_dict.get('CreatedDate', {}):
                cursor = self.sfdc_database.SFDeals.aggregate([ { "$group": {
                "_id": None,
                "fin date": { "$max": "$CreatedDate" },
                "start date": { "$min": "$CreatedDate" }
                }}])
                date = [doc for doc in cursor]
                fin_date = [each_dic["fin date"].split('T')[0] for each_dic in date if each_dic["fin date"]]
                start_date = [ each_dic["start date"].split('T')[0] for each_dic in date if each_dic["start date"]]
                date = fin_date + start_date
                match_dict['CreatedDate'] = {"$gte": date[1], "$lte": date[0]}
        except Exception as e:
            print "Error in create_map_dict:\n", traceback.format_exc(), e
        return asked_info_flag

    def build_mongo_query(self, feature_found, parameters_pass):
        result, result_cleaned = [], []
        win_ratio_flag = False
        not_count_format = False
        match_dict = {}
        industry_flag = False
        sum_flag = False
        projection_dict = {}
        format_asked = []
        asked_info_flag = False
        account_name_map = []
        no_record_win_ratio = False
        m_dict = {}
        op_dict = { '$gte':[-1], '$gt':[-1, 0], '$lt':[0, 1], '$lte':[1],
              '$eq': [-1, 1], '$ne':[0]}

        try:
            asked_attribute = parameters_pass["asked_attribute"]
            org_query = parameters_pass["org_query"]
            # user_id, query_id = parameters_pass["user_id"], parameters_pass["query_id"]
            asked_info_flag = self.create_map_dict(parameters_pass, match_dict, feature_found)
            if set(["Industry"]) & set(match_dict.keys()):
                industry_flag = True

            if industry_flag:
                sf_key = {"Account_RTM__c":"Account_RTM__c"}
                m_dict["Industry"] = {"$regex":"|".join(match_dict["Industry"]), "$options": "i"}
                for each in sf_key:
                    if match_dict.get(each, ""):
                        m_dict[sf_key[each]] = match_dict[each]

                cursor = self.sfdc_database.SFAccounts.find(m_dict)
                account_list = [doc["Id"] for doc in cursor]
                m_dict = deepcopy(match_dict)

                if "AccountId" in match_dict:
                    matched_id = list(set([match_dict["AccountId"]]) & set(account_list))
                    if matched_id:
                        m_dict["AccountId"] = {"$in":matched_id}
                    else:
                        parameters_pass["company_name"] = ""
                        m_dict["AccountId"] = {"$in":account_list}
                else:
                    m_dict["AccountId"] = {"$in":account_list}
                del m_dict["Industry"]
            if "Win_Ratio" in feature_found.get("asked_info",{}):
                if 'Total_MRC__c' in self.projection:
                    del self.projection['Total_MRC__c']
                if industry_flag:
                    result, no_record_win_ratio = self.extract_win_ratio(m_dict, asked_attribute, org_query, industry_flag)
                else:
                    result, no_record_win_ratio = self.extract_win_ratio(match_dict, asked_attribute, org_query, industry_flag)

                win_ratio_flag = True

            if not win_ratio_flag:
                if set(['many', 'count', 'number']) & set(org_query.split()):
                    format_asked.append("count")
                query_cond = []
                if industry_flag:
                    query_cond, query_id, not_count_format = self.build_agg_query(m_dict, asked_attribute, sum_flag, org_query)
                else:
                    query_cond, query_id, not_count_format = self.build_agg_query(match_dict, asked_attribute, sum_flag, org_query)

                final_cond = query_cond
                if 'product_type' in feature_found.keys() or 'line_of_business' in feature_found.keys() or 'Product_Type' in feature_found.get('asked_info',[]):
                    unwind_cond = [{"$unwind":"$Products_Services__r.records"},
                    {"$addFields":{
                                       "Product_Type":"$Products_Services__r.records.Product_Type__c",
                                       "Product_Line_of_Business":"$Products_Services__r.records.Product_Line_of_Business__c"
                                    }}]
                    final_cond = unwind_cond+query_cond if query_cond else []
                cursor = self.sfdc_database.SFDeals.aggregate(final_cond)
                result = [document for document in cursor if document]
                if not_count_format:
                    format_asked = []

                if not result and match_dict.get("Opportunity_Owner_Name__c", ""):
                    del match_dict["Opportunity_Owner_Name__c"]
                    match_dict["Account_Owner__c"] = {"$regex": feature_found["person_name"], "$options": 'i'}
                    self.projection['Total_MRC__c'] = 1
                    self.projection['Total_ACV__c'] = 1
                    cursor = self.sfdc_database.SFDeals.find(match_dict, self.projection)
                    result = [document for document in cursor if document]

                if not result and match_dict.get("AccountId", "") and not (set(self.projection) - set(["Account_RTM__c", "Industry", "_id"])):
                    sfdc_projection = {"Account_RTM__c":1, "Industry":1, "_id":0, "Name":1}
                    cursor = self.sfdc_database.SFAccounts.find({"Id":match_dict["AccountId"]}, sfdc_projection)
                    result = [document for document in cursor if document]
                    key = list(set(self.projection) & set(["Account_RTM__c", "Industry", "_id"]))[0]
                    for each in result:
                        result_cleaned.append({"_id":each[key], "userinfo":[each]})
                    result = result_cleaned

                for each in result:
                    for key in each:
                        if each[key] == None:
                            each[key] = 'None'

            asked_data = deepcopy(self.projection)
            parameters_pass["result"] = result
            parameters_pass["format_asked"] = format_asked
            parameters_pass["asked_data"] = asked_data
            parameters_pass["asked_info_flag"] = asked_info_flag
            parameters_pass["win_ratio_flag"] = win_ratio_flag
            parameters_pass["industry_flag"] = industry_flag
            parameters_pass["no_record_win_ratio"] = no_record_win_ratio
            self.projection = {"_id" : 0}
        except Exception:
            print traceback.format_exc(), "error in build_mongo_query"
        return parameters_pass, feature_found, match_dict

    def generateExcel(self, parameters_pass):
        excel_path = ""
        try:
            timestamp = str(datetime.datetime.strftime(datetime.datetime.now(), '%d:%m:%Y::%H:%M:%S'))
            actual_path = "./web/docs/sfdc_horizontal/ASMI_Report_@"+str("_".join(timestamp.split(":")))+".xlsx"
            result = parameters_pass["result"]
            q_ent = parameters_pass["query_entities"].items()
            q_ent.insert(0, ("Query", parameters_pass["org_query"]))
            final_text = {"": "Report generated by ASMI on " + timestamp}
            df = pd.DataFrame.from_dict(result)
            df2 = pd.DataFrame.from_dict(q_ent)
            df1 = pd.DataFrame.from_dict(final_text.items())
            if not os.path.exists("./web/docs/sfdc_horizontal"): os.makedirs("./web/docs/sfdc_horizontal")
            writer = pd.ExcelWriter(actual_path, engine='openpyxl')
            df1.to_excel(writer, index=False, header=None)
            df2.to_excel(writer,startrow=3, index=False, header=None)
            df.to_excel(writer, startrow=len(df2)+6, index=False)
            writer.save()
            excel_path = actual_path.lstrip("./web/")
        except Exception:
            print traceback.format_exc(), "error in generateExcel"
        return excel_path

    def change_column_names(self, result, column_names={}):
        try:

            if column_names:
                result_new = []
                for data_dict in result:
                    keys, values = zip(*data_dict.items())
                    keys = map(lambda x: column_names[x], keys)
                    data_dict = dict(zip(keys, values))
                    result_new.append(data_dict)
            else:
                result_new = result

        except Exception as e:
            print "Error in change_column_names:\n", traceback.format_exc(), e
        return result_new

    def get_query_entities(self, match_dict, company_name):
        enitities_dict = {}
        comparator_dict = {
            '$gte': 'greater than equal to',
            '$lte': 'less than equal to',
            '$eq': 'equal to',
            '$gt': 'greater than',
            '$lt': 'less than',
            '$ne': 'not equal to'
            }

        map_dict = {
            'Total_MRC__c': 'MRC Value',
            'Opportunity_Owner_Name__c': 'Opportunity Owner',
            "Account_Owner__c": "Account Owner",
            "Account_RTM__c": 'RTM Status',
            'Name': 'Opportunity',
            "Industry": "Industry"
            }

        try:
            for each in match_dict:
                if each == "Product_Type":
                    products = match_dict.get('Product_Type', []).get('$in', [])
                    products_ = ", ".join(products[:-1]) + ' and ' + products[-1] if len(products) > 1 else products[0]
                    enitities_dict["Product"] = products_

                elif each == "Product_Line_of_Business":
                    enitities_dict["Line of Business"] = match_dict.get('Product_Line_of_Business', "")

                elif each == "AccountOwnerRegion__c":
                    regions = list(set(match_dict.get('AccountOwnerRegion__c', []).get('$regex', '').split("|")))
                    enitities_dict["Region"] = ", ".join(regions[:-1]) + " and " + regions[-1] if len(regions) > 1 else regions[0]

                elif each == "Opportunity_Owner_Name__c":
                    enitities_dict["Opportunity Owner"] = match_dict.get('Opportunity_Owner_Name__c','').get('$regex', '').encode('utf-8').title()

                elif each == "Account_Owner__c":
                    enitities_dict["Account Owner"] = match_dict.get('Account_Owner__c','').get('$regex', '').encode('utf-8').title()

                elif each == "StageName":
                    stage_list = match_dict.get('StageName','').get('$in', '')
                    enitities_dict["Stage Name"] = ", ".join(stage_list[:-1]) + " and " + stage_list[-1] if len(stage_list) > 1 else stage_list[0]

                elif each == "CreatedDate":
                    enitities_dict["Duration"] = str(match_dict[each].get('$gte', '')) + " to " + str(match_dict[each].get('$lte', ''))

                elif each == "Total_MRC__c":
                    tmp = []
                    for comp in match_dict[each]:
                        comparison_type = comparator_dict[comp]
                        val = match_dict[each][comp]
                        tmp.append(str(comparison_type) + " " + str(val))

                    enitities_dict["Revenue"] = " and ".join(tmp)

                elif each == "AccountId" and company_name:
                    enitities_dict["Company Name"] = str(company_name)

                elif each == "Industry":
                    ind_list = match_dict.get('Industry','')
                    enitities_dict["Industry"] = ", ".join(ind_list[:-1]) + " and " + ind_list[-1] if len(ind_list) > 1 else ind_list[0]

                else:
                    enitities_dict[map_dict[each]] = match_dict[each]

        except Exception as e:
            print "Error in get_query_entities:\n", traceback.format_exc(), e
        return enitities_dict

    def asked_info_response(self, key, parameters_pass, match_dict):
        resp_text = ""
        compare_flag = False
        result_cleaned = []
        excel_path = ""
        map_dict = {'Total_MRC__c': 'MRC Value', 'AccountOwnerRegion__c': 'Region',\
        'Product_Type': 'Product', 'Product_Line_of_Business': 'Line Of Business', \
        'Opportunity_Owner_Name__c': 'Opportunity Owner',"Account_Owner__c": "Account Owner", 'Opportunity_Owner_Name__c': 'Opportunity Owner',\
        'StageName': 'Opportunity Stage', 'CreatedDate': 'Created between', 'Name': 'Opportunity',
        'Account_RTM__c':'RTM Status', "Industry": "Industry"}

        try:
            op_dict = { '$gte': ">=", '$gt':">", '$lt':"<", '$lte':"<=",
                  '$eq': "=="}
            result = parameters_pass["result"]
            asked_info = parameters_pass["asked_data"]
            win_ratio_flag = parameters_pass["win_ratio_flag"]
            industry_flag = parameters_pass["industry_flag"]
            if key in ["Industry"]:
                if result and (asked_info.get('Total_MRC__c', "") or win_ratio_flag):
                    if not win_ratio_flag:
                        total_acv, total_mrc = 0, 0
                        ind_dict = {}
                        new_dict = {}
                        for each in result:
                            if (isinstance(each["_id"], dict) and key in each["_id"]):
                                if each['_id'][key] and str(each['_id'][key].encode('utf-8')) in ind_dict:
                                    dict_key = str(each['_id'][key].encode('utf-8'))
                                    ind_dict[dict_key]["sum"] += each["SummedQuantity"]
                                    ind_dict[dict_key]["acv"] += each["AccQuantity"]
                                elif each['_id'][key]:
                                    ind_dict[str(each['_id'][key].encode('utf-8'))] = {"sum": each['SummedQuantity'], "acv": each['AccQuantity']}
                            else:
                                if each['userinfo'] and each['userinfo'][0][key] and str(each['userinfo'][0][key].encode('utf-8')) in ind_dict:
                                    dict_key = str(each['userinfo'][0][key].encode('utf-8'))
                                    ind_dict[dict_key]["sum"] += each["SummedQuantity"]
                                    ind_dict[dict_key]["acv"] += each["AccQuantity"]
                                elif each['userinfo'] and each['userinfo'][0][key]:
                                    ind_dict[str(each['userinfo'][0][key].encode('utf-8'))] = {"sum": each['SummedQuantity'], "acv": each['AccQuantity']}

                        if len(match_dict.get("Total_MRC__c", {})) > 1:
                            val1, val2 = match_dict.get("Total_MRC__c", {"":0}).values()
                            op1, op2 = match_dict.get("Total_MRC__c", {"":0}).keys()
                        elif len(match_dict.get("Total_MRC__c", {})) == 1:
                            val1, val2 = match_dict.get("Total_MRC__c", {"":0}).values()[0], 0
                            op1, op2 = match_dict.get("Total_MRC__c", {"":0}).keys()[0], ""

                        for each in ind_dict:
                            if op1 and op2:
                                if eval(str(ind_dict[each]['sum'])+op_dict[op1]+str(val1)) and eval(str(ind_dict[each]['sum'])+op_dict[op2]+str(val2)):
                                    result_cleaned.append({"Industry":each, "SummedQuantity":ind_dict[each]['sum'], "AccQuantity": ind_dict[each]['acv']})
                            elif op1:
                                if eval(str(ind_dict[each]['sum'])+op_dict[op1]+str(val1)):
                                    result_cleaned.append({"Industry":each, "SummedQuantity":ind_dict[each]['sum'], "AccQuantity": ind_dict[each]['acv']})
                            else:
                                result_cleaned.append({"Industry":each, "SummedQuantity":ind_dict[each]['sum'], "AccQuantity": ind_dict[each]['acv']})
                        result_cleaned = sorted(result_cleaned, key = lambda x:x["SummedQuantity"])
                        result = deepcopy(result_cleaned)
                        if len(result) > 5:
                            result_cleaned = result_cleaned[:5]
                        name_list = "".join([str(ind+1)+". "+ str(each["Industry"])+ " : MRC : "
                        +str(round(float(each['SummedQuantity']/1000),5))+" ACV: "+
                        str(round(float(each['AccQuantity']/1000),5)) for ind, each in enumerate(result_cleaned)])
                        if result:
                            resp_text = map_dict[key]+" with MRC and ACV values in USD(K): "+name_list
                        else:
                            resp_text = "Sorry. I did not find data matching these requirements."
                        parameters_pass["result"] = result

            if key in ['Account_RTM__c']:
                if result and (asked_info.get('Total_MRC__c', "") or win_ratio_flag):
                    if not win_ratio_flag:
                        #what is mrc generated by ashok leyland in last 1 year
                        name_list = "".join([str(ind+1)+". "+str(each['_id'][key])\
                        +" : "+str(round(float(each['SummedQuantity']/1000),5)) \
                        if (isinstance(each["_id"], dict) and key in each["_id"]) else str(ind+1)+". "+\
                        str(each['userinfo'][0][key])+": "+\
                        str(round(float(each['SummedQuantity']/1000),5))
                        for ind, each in enumerate(result) if ( key in each or '_id' in each)])
                        resp_text += map_dict[key]+" with MRC Value (USD K): "+name_list
                    else:
                        name_list = "".join([str(ind+1)+". "+str(each['_id'][key])\
                        +" : "+str(round(float(each['SummedQuantity']),5))
                        if (isinstance(each["_id"], dict) and key in each["_id"]) else str(ind+1)+". "+str(each['userinfo'][0][key])+": "+
                        str(round(float(each['SummedQuantity']),5))
                        for ind, each in enumerate(result) if (key in each or '_id' in each)])
                        resp_text += map_dict[key]+" with average win ratio: "+name_list

                elif result:
                    #@sfdc what is a rtm status of ashok leyland
                    name_list = "".join([str(ind+1)+". "+str(each['_id'][key]) \
                    if (isinstance(each["_id"], dict) and key in each["_id"]) \
                    else str(ind+1)+". "+str(each['userinfo'][0]["Name"].encode('utf-8')) + ": "+str(each['userinfo'][0][key]) for ind, each in enumerate(parameters_pass["result"])])
                    resp_text += map_dict[key]+" "+name_list
                else:
                    resp_text += "Sorry. I did not find data matching these requirements."

            elif not resp_text:
                if result and (asked_info.get('Total_MRC__c', "") or win_ratio_flag):
                    if not win_ratio_flag:
                        name_list = [str(ind+1)+". "+str(each['_id'].encode('utf-8'))\
                        +" : "+str(round(float(each['SummedQuantity']/1000),5)) \
                        if '_id' in each else str(ind+1)+". "+\
                        each[key].encode('utf-8')+": "+\
                        str(round(float(each['Total_MRC__c']/1000),5))
                        for ind, each in enumerate(parameters_pass["result"]) if ( key in each or '_id' in each)]
                        if len(name_list) > 1:
                            resp_text+="Please Refer the table below for more details."
                        else:
                            resp_text += map_dict[key]+" with MRC Value (USD K): "+str(name_list[0])
                    else:
                        name_list = [str(ind+1)+". "+str(each['_id'].encode('utf-8'))\
                        +" : "+str(round(float(each['SummedQuantity']),5)) if '_id' in
                        each else str(ind+1)+". "+each[key].encode('utf-8')+": "+
                        str(round(float(each['Total_MRC__c']),5))
                        for ind, each in enumerate(parameters_pass["result"]) if (key in each or '_id' in each)]
                        if len(name_list) > 1 or not(resp_text):
                            resp_text += "Please Refer the table below for more details."
                        else:
                            resp_text += map_dict[key]+" with average win ratio: "+name_list[0]

                elif result:
                    name_list = [str(ind+1)+". "+str(each['_id'].encode('utf-8')) \
                    if '_id' in each else str(ind+1)+". "+ each[key].encode('utf-8') for ind, each in enumerate(parameters_pass["result"])]
                    resp_text+= "Please Refer the table below for more details." if len(name_list)>1 else map_dict[key]+":"+name_list[0]
                else:
                    resp_text += "Sorry. I did not find data matching these requirements. "

                if result:
                    column_name = {}
                    if '_id' in result[0]:
                        column_name['_id'] = key
                    if "AccountId" in result[0]:
                        column_name["AccountId"] = "Account Name"
                    if "AccQuantity" in result[0]:
                        column_name["AccQuantity"] = "Actual Contract Value"
                    if 'SummedQuantity' in result[0]:
                        if not win_ratio_flag:
                            if set(['Total_MRC__c']) & set(asked_info):
                                column_name['SummedQuantity'] = 'Total_MRC__c'
                            else:
                                column_name['SummedQuantity'] = 'Count'
                        else:
                            column_name['SummedQuantity'] = 'Average_Win_Ratio'
                    if "userinfo" not in result[0]:
                        parameters_pass["result"] = self.change_column_names(parameters_pass["result"], column_name)
                if len(result) > 5:
                    excel_path = self.generateExcel(parameters_pass)
        except Exception as e:
            print traceback.format_exc()
        return resp_text, excel_path

    def create_count_response(self, parameters_pass, asked_info, match_dict, result_count):
        resp_text = ""
        excel_path = ""
        try:
            if asked_info.get('Product_Type',[]) and match_dict.get('StageName', []):
                name_list = "".join([str(ind+1)+". "+str(each['_id'].encode('utf-8'))\
                +" : "+str(each['SummedQuantity']) \
                for ind, each in enumerate(parameters_pass["result"]) if '_id' in each])
                resp_text += "Product wise Opportunities: "+ name_list

            elif asked_info.get('Opportunity_Owner_Name__c'):
                resp_text += "Number of Opportunity Owners: "+str(len(result_count))

            elif asked_info.get('AccountId'):
                resp_text += "Number of Accounts: "+str(len(result_count))

            elif asked_info.get('Name', ''):
                resp_list = []
                if asked_info.get('Total_MRC__c', 0):
                    total_mrc, total_acv = 0, 0
                    for each in result_count:
                        if isinstance(each["_id"], dict):
                            resp_list.append({'OpportunityName': each["_id"]["Name"],
                            "SummedQuantity": each["SummedQuantity"],
                            "AccQuantity": each["AccQuantity"],"Company Name":each["userinfo"][0]["Name"] if each["userinfo"][0]["Name"] else "None"})

                        total_mrc = total_mrc + each['SummedQuantity']
                        total_acv = total_acv + each['AccQuantity']
                    tmp_txt = " MRC Value (USD K): "+str(round(float(total_mrc)/1000, 2))
                    tmp_txt = tmp_txt + "  ACV Value (USD K): "+str(round(float(total_acv)/1000, 2))
                    resp_text += "Number of Opportunities: "+str(len(result_count))+ tmp_txt

                    if resp_list:
                        column_name = {"SummedQuantity": "MRC Value",
                        "AccQuantity": "Actual Contract Value"}
                        parameters_pass["result"] = self.change_column_names(resp_list, column_name)
                        if len(resp_list)>5:
                            excel_path = self.generateExcel(parameters_pass)
                        if len(resp_list) > 1:
                            resp_text = "Please Refer the table below for more details."
                        else:
                            info = ""
                            for dic in resp_list:
                                info += "Opportunity Name: "+str(dic["OpportunityName"])+"Company Name: "+str(dic["Company Name"])+" MRC: "+str(dic["SummedQuantity"])+" ACV: "+str(dic["AccQuantity"])
                            resp_text += info
                else:
                    column_name = {"_id": "Opportunity Name", "SummedQuantity": "Count","AccQuantity": "Actual Contract Value"}
                    parameters_pass["result"] = self.change_column_names(result_count, column_name)
                    if asked_info.get('Account_Owner__c',0):
                        resp_text += "Number of Account Managers: "+str(len(result_count))
                    else:
                        resp_text += "Number of Opportunities: "+str(len(result_count))
            elif match_dict.get('StageName',[]):
                column_name = {"_id": "Stage Name", "SummedQuantity": "Count","AccQuantity": "Actual Contract Value"}
                parameters_pass["result"] = self.change_column_names(result_count, column_name)
                if asked_info.get('Account_Owner__c',0):
                    resp_text += "Number of Account Managers: "+str(len(result_count))
                else:
                    resp_text += "Number of Opportunities: "+str(len(result_count))

        except Exception:
            print traceback.format_exc()
        return resp_text, excel_path

    def calculate_revenue(self, result):
        total_val, acv_val = 0, 0
        resp_text = ""
        for each in result:
            total_val = total_val + each['SummedQuantity']
            acv_val = acv_val + each['AccQuantity']
        resp_text += "MRC Value (USD K): " + str(round(float(total_val/1000),5))
        resp_text += " ACV Value (USD K): " +str(round(float(acv_val/1000),5))
        return resp_text

    def calculate_name_list (self, result, key):
        resp_text = ""
        if key == "StageName":
            if result:
                name_list = "".join([str(round(float(each['SummedQuantity']/1000),5)) \
                if '_id' in each else str(round(float(each['Total_MRC__c']/1000),5)) for ind, each in enumerate(result)])
                resp_text += " MRC Value (USD K): "+name_list
            else:
                resp_text += "Sorry. I did not find data matching these requirements."
        else:
            if result:
                name_list = "".join([str(ind+1)+". "+str(each['_id'].encode('utf-8'))\
                +" : "+str(round(float(each['SummedQuantity']/1000),5)) \
                if ('_id' in each and each["_id"]) else str(ind+1)+". "+\
                each[key].encode('utf-8')+": "+\
                str(round(float(each['Total_MRC__c']/1000),5))
                for ind, each in enumerate(result) if (key in each or '_id' in each)])
                resp_text += " MRC Value(USD K):  " +name_list
            else:
                resp_text += " MRC Value (USD K):   " +str(0)
                resp_text += " ACV Value (USD K):   " +str(0)
        return resp_text

    def frame_response(self, parameters_pass, match_dict):
        data_to_excel = {}
        excel_link = ""
        excel_path = ""
        new_resp = ""
        resp_text = ""
        try:
            result = parameters_pass["result"]
            format_asked = parameters_pass["format_asked"]
            asked_info = parameters_pass["asked_data"]
            asked_info_flag = parameters_pass["asked_info_flag"]
            company_name = parameters_pass["company_name"]
            no_record_win_ratio = parameters_pass["no_record_win_ratio"]
            feature_list = ['Product_Type', 'Opportunity_Owner_Name__c', 'Industry', 'Product_Line_of_Business', 'AccountOwnerRegion__c', "Account_Owner__c", 'Name', 'Account_RTM__c']
            if not asked_info_flag and match_dict:
                resp_text = "I did not understand. Kindly rephrase your query."
                parameters_pass["result"] = []
            else:
                parameters_pass["query_entities"] = self.get_query_entities(match_dict, company_name)
                if "count" in format_asked:
                    resp_text, excel_path = self.create_count_response(parameters_pass, asked_info, match_dict, result)

                elif no_record_win_ratio:
                    resp_text += "Sorry. I did not find data for average win ratio."

                elif set(asked_info) & set(feature_list):
                    for each in feature_list:
                        if each in asked_info:
                            resp_text, excel_path = self.asked_info_response(each, parameters_pass, match_dict)
                            break

                elif asked_info.get('AccountId',''):
                    if result:
                        if asked_info.get("Total_MRC__c", 0):
                            result = [{"AccountId": each['userinfo'][0]['Name'],
                            "RTM Status": each['userinfo'][0]['Account_RTM__c'],
                            "SummedQuantity": each['SummedQuantity'],
                            'AccQuantity': each['AccQuantity'],
                            "Industry":each['userinfo'][0]['Industry']}
                            for each in result if each['userinfo']]
                            parameters_pass["result"] = result
                        else:
                            result = [{"AccountId": each['userinfo'][0]['Name'],
                            "RTM Status": each['userinfo'][0]['Account_RTM__c'],
                            "Industry":each['userinfo'][0]['Industry']}
                            for each in result if each['userinfo']]
                            parameters_pass["result"] = result
                    if result:
                        column_name = {}
                        if '_id' in result[0]:
                            column_name['_id'] = 'Account Name'
                        if 'AccountId' in result[0]:
                            column_name['AccountId'] = 'Account Name'
                        if 'SummedQuantity' in result[0]:
                            column_name['SummedQuantity'] = 'Total_MRC__c'
                        if 'AccQuantity' in result[0]:
                            column_name["AccQuantity"] = "Actual Contract Value"
                        parameters_pass["result"] = self.change_column_names(parameters_pass["result"], column_name)
                    if len(result) > 5:
                        excel_path = self.generateExcel(parameters_pass)

                    if result and asked_info.get("Total_MRC__c", 0):
                        name_list = "".join([str(ind+1) + ". " + each['AccountId'].encode('utf-8')\
                        +":  MRC Value: "+str(each['SummedQuantity'])\
                        + ":  ACV Value: "+str(each['AccQuantity'])\
                        for ind, each in enumerate(result)])
                        resp_text += " Accounts with MRC and ACV (USD K): "+name_list

                    elif result:
                        name_list = "".join([str(ind+1) + ". " + str(each['AccountId'].encode('utf-8'))\
                        for ind, each in enumerate(result)])
                        resp_text += " Accounts:  "+ name_list

                    else:
                        resp_text += "Sorry. I did not find data matching these requirements."

                elif asked_info.get('Total_MRC__c', "") and \
                (match_dict.get('Opportunity_Owner_Name__c','') or match_dict.get('Product_Type', []) \
                or match_dict.get('AccountOwnerRegion__c', {}) or match_dict.get('StageName', []) \
                or match_dict.get('Product_Line_of_Business', "") or match_dict.get('AccountId',[]) or match_dict.get('Industry', [])\
                or match_dict.get("CreatedDate", {})):
                    if match_dict.get('AccountId','') or match_dict.get('Industry', []):
                        resp_text = self.calculate_revenue(result)
                    elif set(["Opportunity_Owner_Name__c", "Product_Type", "AccountOwnerRegion__c", "StageName", "Product_Line_of_Business", "CreatedDate"]) & set(match_dict.keys()):
                        key = list(set(["Opportunity_Owner_Name__c", "Product_Type", "AccountOwnerRegion__c", "StageName", "Product_Line_of_Business", "CreatedDate"]) & set(match_dict.keys()))[0]
                        resp_text = self.calculate_name_list(result, key)

                elif parameters_pass.get('win_ratio_flag', False):
                    name_list = "".join([str(each["_id"])+ ": "+ str(each["SummedQuantity"]) if "_id" in each else str(each["SummedQuantity"]) for each in result])
                    resp_text += "Average Win Ratio: "+name_list

        except Exception as error:
            print traceback.format_exc(), error
        return resp_text,excel_path

    def feature_executor(self, query, feature_found):
        response_dict = {
            "text": "",
            "extracted_entities":{},
            "response_table": [],
            "excel_path": ""
            }
        parameters_pass = {}
        resp_dict = {}
        org_query = deepcopy(query)
        aggregation_words = ["min","max","most","much","largest","maximum","minimum","many","number of","count","biggest",'best','list','total','highest','top',"lowest","worst","least"]
        try:
            query = query.lower()
            if feature_found.get("person_name",""):
                query = query.replace(feature_found["person_name"].lower(), "")
            if feature_found.get("company_name",""):
                for each in feature_found["company_name"].split():
                    query = query.lower().replace(each.lower(), "")

            asked_attribute = list(set(aggregation_words) & set(query.split()))
            query = str(query).translate(None, string.punctuation)
            query = " ".join([each for each in query.lower().split() if each not in self.remove_words])
            class_methods = [
                self.extractRegion,
                self.extractOpportuntyStage,
                self.extractProduct,
                self.extractLoB,
                self.extractDate,
                self.extract_revenue,
                self.extractIndustry,
                self.extractOpportuntyType,
                self.extractRTM,
                self.extractAccountInfo
            ]

            for each_method in class_methods:
                query = each_method(query, org_query, feature_found)

            parameters_pass = {
                "asked_attribute": asked_attribute,
                "org_query": org_query,
                "company_name": feature_found.get("company_name","")
            }
            feature_found = {k:v for k,v in feature_found.items() if v}
            parameters_pass, feature_found, match_dict = self.build_mongo_query(feature_found, parameters_pass)
            resp_text,excel_path = self.frame_response(parameters_pass, match_dict)
            if parameters_pass.get("result",{}):
                if 'SummedQuantity' and 'AccQuantity' in parameters_pass.get("result",{})[0]:
                    column_name = {"SummedQuantity": "MRC Value",
                            "AccQuantity": "Actual Contract Value","_id":"_id"}
                    if "Opportunity Owner" in parameters_pass.get("query_entities",{}):
                        column_name['_id'] = 'Account_Owner__c'
                    elif "Region" in parameters_pass.get("query_entities",{}):
                        column_name['_id'] = 'AccountOwnerRegion__c'
                    elif "Product" in parameters_pass.get("query_entities",{}):
                        column_name['_id'] = 'Product_Type'
                    parameters_pass["result"] = self.change_column_names(parameters_pass.get("result",{}), column_name)
                    
            print "query_entities: ", json.dumps(parameters_pass.get("query_entities",{}), indent=4), len(parameters_pass.get("result",{}))
            print "result: ", json.dumps(parameters_pass.get("result",{})[:1], indent=4)
            print "Text: ", resp_text
            print "excel_path: ", excel_path
            resp_dict = {
                "query": org_query,
                "text": resp_text,
                "extracted_entities": parameters_pass.get("query_entities",{}),
                "response_table": parameters_pass.get("result",{}),
                "excel_path":excel_path
                }
            if excel_path:
                with open("sfdc_horizontal.json","w") as f:
                    json.dump(resp_dict, f, indent=4)
        except Exception as error:
            print error, "error in feature extractor"
        return resp_dict


if __name__ == '__main__':
    while  True:
        query = raw_input("\nenter query\n")
        person_name = raw_input("\nperson_name\n")
