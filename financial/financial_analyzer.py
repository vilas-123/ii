import re
import json
import itertools
import traceback

class FinancialAnalyser():
    
    def __init__(self):
        pass
    
    def dic_diff(self,stored_value,target_value,is_diff,source_is_diff):
        temp_diff = False
        return_dic = {}
        common_key_dic = dict(map(lambda key:
                                  (key,target_value[key])
                                  if key in target_value and target_value[key] == stored_value[key]
                                  else  (key,target_value[key])
                                    if key in target_value and target_value[key]
                                    else  (key,stored_value[key]) ,
                                  stored_value.keys()))
        unique_key_dic = dict([ (key,target_value[key]) for key in target_value if key not in common_key_dic])
        return_dic = dict(itertools.chain(common_key_dic.iteritems(), unique_key_dic.iteritems()))
        diff_keys = filter(lambda key : key in target_value and target_value[key] != stored_value[key] , stored_value.keys())
        if not temp_diff:
            crawled_source_key = set(target_value.keys())
            stored_source_key = set(stored_value.keys())
            temp_diff = True if crawled_source_key.difference(stored_source_key) or diff_keys else temp_diff
        is_diff = is_diff if is_diff else temp_diff
        change_key = False if temp_diff else True
        source_is_diff = True if temp_diff else source_is_diff
        # print "dict_list : ", {
        #     "is_diff" : is_diff,
        #     "source_is_diff" : source_is_diff,
        #     "change_key" : change_key
        # }
        return return_dic,is_diff,source_is_diff,change_key
    
    def str_list(self,stored_list,crawled_list,is_diff,source_is_diff):
        return_value = crawled_list
        change_key = False
        if not source_is_diff and not crawled_list and stored_list:
            return_value = stored_list
            change_key = True
        elif not source_is_diff:
            change_key = True
        # print "str_list : ", {
        #     "is_diff" : is_diff,
        #     "source_is_diff" : source_is_diff,
        #     "change_key" : change_key
        # }
        return return_value,is_diff,source_is_diff,change_key
    
    
    def blank_field(self,source_name,source_crawled_status,key,miss_keys):
        if source_name not in source_crawled_status:
            source_crawled_status[source_name] = {key : miss_keys}
        elif key in source_crawled_status[source_name]:
            source_crawled_status[source_name][key].update(miss_keys)
        else:
            source_crawled_status[source_name][key] = miss_keys

    def financial_analyzer(self,diary):
        stored_list,target_dic =  diary["stored_data"],diary["finance_raw"]
        selected_keys = ["yearly","quarterly","insights"]
        is_diff = True if not stored_list else False
        source_crawled_status = {}
        try:
            for stored_dict in stored_list:
                source_name = stored_dict.get("source_name","")
                source_name = source_name if source_name else ""
                stored_data = stored_dict.get("company_data",{})
                if source_name and stored_data and source_name in target_dic and target_dic[source_name]:
                    target_data = target_dic[source_name]
                    for key in selected_keys:
                        source_is_diff = False
                        if key in stored_data and key in target_data:
                            crawled_source_key = set(map(lambda k : re.sub(r"@#@upvote.*$", "", k),target_dic[source_name][key]))
                            stored_source_key = set(map(lambda k : re.sub(r"@#@upvote.*$", "", k),stored_data[key]))
                            if stored_source_key.difference(crawled_source_key):
                                self.blank_field(source_name,source_crawled_status,key,stored_source_key.difference(crawled_source_key))    
                            is_diff,source_is_diff = (True,True) if crawled_source_key.difference(stored_source_key) else (is_diff,source_is_diff)
                            for stored_fk in stored_data[key]:
                                has_fk = False
                                for target_fk in target_data[key]:
                                    if re.sub(r"@#@upvote.*$", "", stored_fk) == re.sub(r"@#@upvote.*$", "", target_fk):
                                        has_fk = True
                                        change_key = False
                                        if isinstance(stored_data[key][stored_fk],dict):
                                            target_dic[source_name][key][target_fk],is_diff,source_is_diff,change_key = self.dic_diff(stored_data[key][stored_fk],target_data[key][target_fk],is_diff,source_is_diff)
                                        elif isinstance(stored_data[key][stored_fk],list) and "insights" in stored_fk:
                                            target_dic[source_name][key][target_fk],is_diff,source_is_diff,change_key = self.str_list(stored_data[key][stored_fk],target_data[key][target_fk],is_diff,source_is_diff)
                                        if change_key:
                                            value = target_dic[source_name][key][target_fk]
                                            del target_dic[source_name][key][target_fk]
                                            target_dic[source_name][key][stored_fk] = value
                                if not has_fk:
                                    target_dic[source_name][key][stored_fk] = stored_data[key][stored_fk]
                                    self.blank_field(source_name,source_crawled_status,key,set([re.sub(r"@#@upvote.*$", "", stored_fk)]))
                        elif key in stored_data:
                            target_dic[source_name][key] = stored_data[key]
                            miss_keys = set(map(lambda k : re.sub(r"@#@upvote.*$", "", k),stored_data[key]))
                            if miss_keys :self.blank_field(source_name,source_crawled_status,key,miss_keys)
                        elif key in target_data:
                            is_diff = True
                            source_is_diff = True
            if not is_diff:
                stored_source = [d["source_name"] for d in stored_list if d.get("source_name","")]
                crawled_source = target_dic.keys()
                if set(crawled_source).difference(set(stored_source)):
                    print "New Source Integrated ...."
                    is_diff = True
        except Exception as e :
            is_diff = True
            print traceback.format_exc()
        diary["finance_raw"] = target_dic
        return is_diff,source_crawled_status
                
# if __name__ == '__main__':
#     diary = {}
#     diary["stored_data"] = [{
#         "source_name" :  
#             "yahoo"
#         ,
#         "source_link" : [ 
#             "https://in.finance.yahoo.com/quote/g/financials?p=g"
#         ],
#         "company_id" : "Z2VucGFjdCBsaW1pdGVkX2hhbWlsdG9uX2Jlcm11ZGE=",
#         "company_name" : "genpact limited",
#         "collection_name" : "tata_finance_collection",
#         "company_data" : {
#             "yearly" : {
#                 
#                 "Income After Tax@#@upvote:0@#@downvote:5@#@net_result:0@#@id:1502886134_11 AAAAAAAAAAAAA" : {
#                     "2015" : "239817",
#                     "2014" : "192171",
#                     "2016" : "267547"
#                 },
#                 "Operating Income@#@upvote:0@#@downvote:5@#@net_result:0@#@id:1502886134_12" : {
#                     "2015" : "334192",
#                     "2014" : "294031",
#                     "2016" : "340777"
#                 },
#                 "Total Revenue@#@upvote:0@#@downvote:5@#@net_result:0@#@id:1502886134_13" : {
#                     "2015" : "2461044",
#                     "2014" : "2279438",
#                     "2016" : "2570756"
#                 },
#                 "Gross Profit@#@upvote:0@#@downvote:0@#@net_result:0@#@id:AAAAAAAAAAAAAAA--14" : {
#                     "2015" : "967497",
#                     "2014" : "901350",
#                     "2016" : "1016049"
#                 },
#                 "Net Income@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_15" : {
#                     "2015" : "239817",
#                     "2014" : "192002",
#                     "2016" : "269684"
#                 },
#                 "Income Before Tax@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_16" : {
#                     "2015" : "301754",
#                     "2014" : "249590",
#                     "2016" : "329645"
#                 },
#                 "Cost of Revenue@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_17" : {
#                     "2015" : "1493547",
#                     "2014" : "1378088",
#                     "2016" : "1554707"
#                 }
#             },
#             "quarterly" : {
#             "Income After Tax@#@upvote:0@#@downvote:0@#@net_result:0@#@id:MMMMMMMMMMMMMMM" : {
#                 "Q1'2017" : "52440.0",
#                 "Q3'2016" : "68045.0",
#                 "Q2'2016" : "64120.0",
#                 "Q4'2016" : "76877.0"
#             },
#             "Total Revenue@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_36" : {
#                 "Q1'2017" : "622995",
#                 "Q3'2016" : "648783",
#                 "Q2'2016" : "630523",
#                 "Q4'2016" : "681747"
#             },
#             "Net Income@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_40" : {
#                 "Q1'2017" : "53338",
#                 "Q3'2016" : "68779",
#                 "Q2'2016" : "65002",
#                 "Q4'2016" : "77109"
#             },
#             "Operating Income@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_41" : {
#                 "Q1'2017" : "79096",
#                 "Q3'2016" : "87124",
#                 "Q2'2016" : "79940",
#                 "Q4'2016" : "98091"
#             },
#             "Cost of Revenue@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_38" : {
#                 "Q1'2017" : "383337",
#                 "Q3'2016" : "392432",
#                 "Q2'2016" : "383755",
#                 "Q4'2016" : "405672"
#             },
#             "Gross Profit@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_39" : {
#                 "Q1'2017" : "239658",
#                 "Q3'2016" : "256351",
#                 "Q2'2016" : "246768",
#                 "Q4'2016" : "276075"
#             },
#             "Income Before Tax@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_37" : {
#                 "Q1'2017" : "64685",
#                 "Q3'2016" : "85243",
#                 "Q2'2016" : "79744",
#                 "Q4'2016" : "94139"
#             }
#         },
#             "source_name" : [ 
#                 "yahoo"
#             ],
#             "format" : "THOUSANDS",
#             "source_link" : [ 
#                 "https://in.finance.yahoo.com/quote/g/financials?p=g"
#             ],
#             "currency" : "",
#             "company_name" : "genpact limited",
#             
#             "crawled_timestamp" : "1502886134.6",
#             "insights" : {
#                 "insights@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_117" : [ 
#                     "Net income applicable to common shares for the Q1'2017 quarter was 53338 thousands.", 
#                     "Net income from continuing ops is 48780 thousands for Q1'2017.", 
#                     "Net income applicable to common shares was 269684 thousands in year 2016", 
#                     "Selling general and administrative for the company for the Q1'2017 quarter was 153320 thousands.", 
#                     "Selling general and administrative in 2016 was 648089 thousands", 
#                     "Net income from continuing ops was 261986 thousands in year 2016", 
#                     "Earnings before interest and taxes 2016 was 329645 thousands", 
#                     "Income tax expense was 62098 thousands in year 2016", 
#                     "Income tax expense for the company for the Q1'2017 quarter was 12245 thousands.", 
#                     "Earnings before interest and taxes for the Q1'2017 and Q2'2016 quarter was decreased by 15059 thousands."
#                 ]
#             }
#         },
#         "crawled_timestamp" : "1502886134.6"
#     }]
#     
#     
#     diary["finance_raw"] = {
#         "yahoo" : {
#         "yearly" : {
#             "Income After Tax@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_28QQQQ" : {
#                 "2014" : "192171",
#                 "2016" : "267547"
#             },
#             "Operating Income@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_34" : {
#                 "2015" : "334192",
#                 "2014" : "294031",
#                 "2016" : "340777"
#             },
#             "Total Revenue@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_29" : {
#                 "2015" : "2461044",
#                 "2014" : "2279438",
#                 "2016" : "2570756"
#             },
#             "Gross Profit@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_32" : {
#                 "2015" : "967497",
#                 "2014" : "901350",
#                 "2016" : "1016049"
#             },
#             "Net Income@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_33" : {
#                 "2015" : "239817",
#                 "2014" : "192002",
#                 "2016" : "269684"
#             },
#             "Income Before Tax@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_30" : {
#                 "2015" : "301754",
#                 "2014" : "249590",
#                 "2016" : "329645"
#             },
#             "Cost of Revenue@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_31" : {
#                 "2015" : "1493547",
#                 "2014" : "1378088",
#                 "2016" : "1554707"
#             }
#         },
#         "quarterly" : {
#             "Income After Tax@#@upvote:0@#@downvote:0@#@net_result:0@#@id:MMMMMMMMMMMMMMM" : {
#                 "Q1'2017" : "52440.0",
#                 "Q3'2016" : "68045.0",
#                 "Q2'2016" : "64120.0",
#                 "Q4'2016" : "76877.0"
#             },
#             "Total Revenue@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_36" : {
#                 "Q1'2017" : "622995",
#                 "Q3'2016" : "648783",
#                 "Q2'2016" : "630523",
#                 "Q4'2016" : "681747"
#             },
#             "Net Income@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_40" : {
#                 "Q1'2017" : "53338",
#                 "Q3'2016" : "68779",
#                 "Q2'2016" : "65002",
#                 "Q4'2016" : "77109"
#             },
#             "Operating Income@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_41" : {
#                 "Q1'2017" : "79096",
#                 "Q3'2016" : "87124",
#                 "Q2'2016" : "79940",
#                 "Q4'2016" : "98091"
#             },
#             "Cost of Revenue@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_38" : {
#                 "Q1'2017" : "383337",
#                 "Q3'2016" : "392432",
#                 "Q2'2016" : "383755",
#                 "Q4'2016" : "405672"
#             },
#             "Gross Profit@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_39" : {
#                 "Q1'2017" : "239658",
#                 "Q3'2016" : "256351",
#                 "Q2'2016" : "246768",
#                 "Q4'2016" : "276075"
#             },
#             "Income Before Tax@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_37" : {
#                 "Q1'2017" : "64685",
#                 "Q3'2016" : "85243",
#                 "Q2'2016" : "79744",
#                 "Q4'2016" : "94139"
#             }
#         },
#         "source_name" : 
#             "yahoo",
#         "format" : "THOUSANDS",
#         "source_link" : [ 
#             "https://in.finance.yahoo.com/quote/g/financials?p=g"
#         ],
#         "currency" : "",
#         "company_name" : "genpact limited",
#         
#         "crawled_timestamp" : "1502886134.6",
#         "insights" : {
#             "insights@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1502886134_6" : [ 
#                 "Net income applicable to common shares for the Q1'2017 quarter was 53338 thousands.", 
#                 "Net income from continuing ops is 48780 thousands for Q1'2017.", 
#                 "Net income applicable to common shares was 269684 thousands in year 2016", 
#                 "Selling general and administrative for the company for the Q1'2017 quarter was 153320 thousands.", 
#                 "Selling general and administrative in 2016 was 648089 thousands", 
#                 "Net income from continuing ops was 261986 thousands in year 2016", 
#                 "Earnings before interest and taxes 2016 was 329645 thousands", 
#                 "Income tax expense was 62098 thousands in year 2016", 
#                 "Income tax expense for the company for the Q1'2017 quarter was 12245 thousands.", 
#                 "Earnings before interest and taxes for the Q1'2017 and Q2'2016 quarter was decreased by 15059 thousands."
#             ]
#         }
#     }
#     }
#     
#     FinancialAnalyser().financial_analyzer(diary)