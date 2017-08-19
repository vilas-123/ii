
class Analyser():
    def __init__(self):
        pass
    
    def overview_analyser(self,source_dict, target_dict):
        isdiff = False
        orview_source = source_dict.get("overview",{})
        orview_target = target_dict.get("overview",{})
        if (orview_target and not orview_source or orview_source and not orview_target) : isdiff = True
        elif orview_target and orview_source:
            flag_list = filter(lambda flag: not flag,(list(map(lambda key: True if (("summarized_" in key) or (key in orview_target) and (orview_source[key] == orview_target[key])) else False, orview_source.keys()))))
            if flag_list:
                isdiff = True
        return isdiff
    
    def sowt_analysis(self,source_dict, target_dict):
        isdiff = False
        swot_source = source_dict.get("swot",{})
        swot_target = target_dict.get("swot",{})
        selected_keys = filter(lambda key : ("_summarized" not in key) and (key in swot_target), swot_source.keys())
        if (swot_source and not swot_target) or (swot_target and not swot_source) or not (swot_source.keys() == swot_target.keys()) or any((len(swot_target[key]) != len(swot_source[key])) for key in selected_keys) : isdiff = True
        elif swot_source and swot_target:
            try:
                if not all(all(any("description" in source_dic and "description" in target_dic and source_dic["description"] == target_dic["description"] for target_dic in swot_target[key]) for source_dic in swot_source[key]) for key in selected_keys):
                    isdiff = True
            except Exception:
                isdiff = True
        return isdiff
     



          
# if __name__ == '__main__':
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
#     
#     
#     
#     print Analyser().sowt_analysis(source_dict,target_dict)
#                 

