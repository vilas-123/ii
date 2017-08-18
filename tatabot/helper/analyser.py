
class Analyser():
    def __init__(self):
        pass
    
    def overview_analyser(self,source_dict, target_dict):
        isdiff = False
        orview_source = source_dict.get("overview",{})
        orview_target = target_dict.get("overview",{})
        if ((not (orview_target and orview_source)) or (len(orview_target) != len(orview_source))) : isdiff = True
        elif orview_target and orview_source:
            flag_list = filter(lambda flag: not flag,(list(map(lambda key: True if (("summarized_" in key) or (key in orview_target) and (orview_source[key] == orview_target[key])) else False, orview_source.keys()))))
            if flag_list:
                isdiff = True
        return isdiff
    
    def swot_analyser(self,source_dict, target_dict):
        isdiff = False
        swot_source = source_dict.get("swot",{})
        swot_target = target_dict.get("swot",{})
        selected_keys = filter(lambda key : ("_summarized" not in key) and (key in swot_target), swot_source.keys())
        if (not (swot_source and swot_target)) or (list(set(swot_source.keys()).difference(set(swot_target.keys())))) or (list(set(swot_target.keys()).difference(set(swot_source.keys())))) or any((len(swot_target[key]) != len(swot_source[key])) for key in selected_keys) : isdiff = True
        elif swot_source and swot_target:
            try:
                if not all(all(any("description" in source_dic and "description" in target_dic and source_dic["description"] == target_dic["description"] for target_dic in swot_target[key]) for source_dic in swot_source[key]) for key in selected_keys):
                    isdiff = True
            except Exception:
                isdiff = True
        return isdiff
     
    def recent_geo_analyser(self,source_dict,target_dict):
        isdiff = False
        recent_source = source_dict
        recent_target = target_dict
        if  (not (recent_source and recent_target)) or (list(set(recent_source.keys()).difference(set(recent_target.keys())))) or (list(set(recent_target.keys()).difference(set(recent_source.keys())))) : isdiff = True
        elif recent_source and recent_target:
            if not all(map(lambda key: True if (key in recent_target) and not (list(set(recent_source[key]).difference(set(recent_target[key])))) and not (list(set(recent_target[key]).difference(set(recent_source[key])))) else False, recent_source.keys())):
                isdiff = True
                
        return isdiff
            



# if __name__ == '__main__':
#     
#     
#     source_dict= {
#         "2017" : ["1111","2222"],
#         "2016" : ["abc","xyz"]
#     }
#     
#     target_dict= {
#         "2017" : ["1111","2222"],
#         "2016" : ["abc","xyz"]
#     }
#     
#     
#     print Analyser().recent_geo_analyser(source_dict,target_dict)
#     
#     
#     
#    
#    
#     source_dict = {
#     "summary"  : "",
#     "swot" : {
#             "strengths" : [ {"description":"hi"},{"description":"hello"}],
#             "strengths_summarized" : [ ],
#             "weaknesses" : [{}],
#     "threats_summarized" : [ ]
#     },
#     "source_link" : [ ]
#  }
#     target_dict = {
#     "summary"  : "",
#     "swot" : {
#             "strengths" : [{"description":"hi"},{"description":"hello"} ],
#             "strengths_summarized" : [ ],
#             "weaknesses" : [{"description":"hi"} ],
#     "threats_summarized" : [ ]
#  
#     },
#     "source_link" : [ ]
#  }
#     
#     print Analyser().swot_analyser(source_dict,target_dict)
#     
#     
#     
#     source_dict = {
#                     "overview" : {
#                         "founded" : "aaaa",
#                         "class": "",
#                         "headquarter" : "",
#                         "description" : "",
#                     "summarized_description" : "555",
#                         "founder": "",
#                         "website" : "",
#                         "address" : "",
#                         "employees" : "",
#                         "geographic_presence" : "",
#                         "industry_type" : ""
#                     },
#                     
#                     "segments" : [ ],
#                     "key_financials" : {
#                         "revenue" : "",
#                         "gross_profit" : "",
#                         "net_income" : "",
#                         "fiscal_year_end" : "",
#                         "operating_income" : "",
#                         "total_assets" : ""
#                     },
#                     "clients" : [ ],
#                     "partners" : [ ],
#                     "key_insights" : "",
#                     "products" : [ ],
#                     "owner" : [ ],
#                     "source_link" : [ ]
#                     }
#     
#     target_dict = {
#                     "overview" : {
#                         "founded" : "aaaa",
#                         "class": "",
#                         "headquarter" : "",
#                         "description" : "",
#                     "summarized_description" : "",
#                         "founder": "",
#                         "website" : "",
#                         "address" : "",
#                         "employees" : "",
#                         "geographic_presence" : "",
#                         "industry_type" : ""
#                     },
#                     
#                     "segments" : [ ],
#                     "key_financials" : {
#                         "revenue" : "",
#                         "gross_profit" : "",
#                         "net_income" : "",
#                         "fiscal_year_end" : "",
#                         "operating_income" : "",
#                         "total_assets" : ""
#                     },
#                     "clients" : [ ],
#                     "partners" : [ ],
#                     "key_insights" : "",
#                     "products" : [ ],
#                     "owner" : [ ],
#                     "source_link" : [ ]
#                     }
#     print Analyser().overview_analyser(source_dict,target_dict)
