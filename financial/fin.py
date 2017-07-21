import json
import random
import re
from decimal import Decimal
import traceback

class GeneratePattern():
    def __init__(self):
        # with open("main.json","r") as main:
            # self.data = json.load(main)
        with open("./financial/template.json","r") as main:
            self.template = json.load(main)
        self.data = {}
        self.selected_key = ""
        self.year_list = []
        self.quarter_list = []
        self.key_list = []
        self.final_dict = {}
        self.key_mapper_dict = {}
        self.org_dict = {}
        
    def selectKey(self, key_list):
        key = random.choice(key_list)
        return key
    
    def startProcess(self, json_data):
        merged_dict = {}
        try:
            self.org_dict = json_data
            self.data = self.dataChanger()
            to_select_key = [ 'yearly', 'quarterly' ]
            for select_key in to_select_key:
                final_dict = self.generate_template(select_key)
            if final_dict and len(final_dict.keys()) > 0:
                merged_dict = self.mergeDict(final_dict)
            merged_dict = self.keyChanger(merged_dict)
        except Exception,e :
            print "Exception Occurred", e
            print traceback.format_exc()
        return merged_dict
        
    def generate_template(self, select_key):
        self.selected_key = select_key
        to_send_template = {}
        for template_key in self.template[self.selected_key]:
            index = int(random.random() * len(self.template[self.selected_key][template_key]))
            template = self.template[self.selected_key][template_key][index]
            tag_match = re.findall(r'\[(.*?)\]',template)
            self.year_list = list(set(tag_match) & set([ 'this_year', 'previous_year' ]))
            self.quarter_list = list(set(tag_match) & set([ 'this_quarter', 'previous_quarter' ]))
            self.key_list = [x for x in tag_match if x in self.data[self.selected_key]]

            if self.selected_key == 'yearly':
                to_send_template[template_key] = self.yearlyTemplateMaker(template, template_key)
            if self.selected_key == 'quarterly':
                to_send_template[template_key] =self.quarterly(template, template_key)
        self.final_dict[select_key] = to_send_template
        return self.final_dict
    
    def yearlyTemplateMaker(self, template, template_key):
        to_send_template = {}
        for key in self.key_list:
            if not self.data[self.selected_key][key].keys():
                template = ""
            elif key in self.data[self.selected_key].keys() and len(self.data[self.selected_key][key].keys()) >= 2:
                if self.year_list and len(self.year_list) == 1:
                    max_year = max(self.data[self.selected_key][key])
                    template = template.replace('[' + key + ']', str(self.data[self.selected_key][key][max_year]))
                    template = template.replace('[this_year]', str(max_year))
                if self.year_list and len(self.year_list) == 2:
                    max_year = max(self.data[self.selected_key][key])
                    min_year_list = self.data[self.selected_key][key].keys()
                    min_year_list.remove(max_year)
                    min_year = str([ int(max_year) - 1 if (int(max_year) and int(max_year) - 1) else random.choice(min_year_list)][0])
                    if max_year and min_year:
                        val = Decimal(self.data[self.selected_key][key][max_year]) - Decimal(self.data[self.selected_key][key][min_year])
                    if val and val > 0:
                        template = template.replace('[diff]', 'increased')
                    elif val and val < 0:
                        if '[diff]' in template:
                            template = template.replace('[diff]', 'decreased')
                            # template = template.replace('-', '')
                    elif val and val == 0:
                        template = str(template_key) + " is same for [this_year] and [previous_year]"
                    elif not val:
                        template  = ""
                    template = template.replace('[' + key + ']', str(val))
                    template = template.replace('-', '')
                    template = template.replace('[this_year]', str(max_year))
                    template = template.replace('[previous_year]', str(min_year))
            elif key in self.data[self.selected_key].keys() and len(self.data[self.selected_key][key].keys()) == 1:
                template = self.template[self.selected_key][template_key][0]
                if self.year_list and len(self.year_list) == 1:
                    max_year = max(self.data[self.selected_key][key])
                    template = template.replace('[' + key + ']', str(self.data[self.selected_key][key][max_year]))
                    template = template.replace('[this_year]', str(max_year))
            template = template.replace('[currency]', str(self.data['currency']))
        return template
            
    def quarterly(self, template, template_key):
        to_send_template = {}
        for key in self.key_list:
            if not self.data[self.selected_key][key].keys():
                template = ""
            elif key in self.data[self.selected_key].keys() and len(self.data[self.selected_key][key].keys()) >= 2:
                quarters = self.sortQuarter(self.data[self.selected_key][key].keys())
                if self.quarter_list and len(self.quarter_list) == 1 and quarters:
                    template = template.replace('[' + key + ']', str(self.data[self.selected_key][key][quarters[-1]]))
                    template = template.replace('[this_quarter]', str(quarters[-1]))
                if self.quarter_list and len(self.quarter_list) == 2 and quarters:
                    val = Decimal(self.data[self.selected_key][key][quarters[-1]]) - Decimal(self.data[self.selected_key][key][quarters[-2]])
                    if val > 0:
                        template = template.replace('[diff]', 'increased')
                    elif val < 0:
                        if '[diff]' in template:
                            template = template.replace('[diff]', 'decreased')
                            # template = template.replace('-', '')
                    elif val == 0:
                        template = str(template_key) + " is same for [this_quarter] and [previous_quarter]"
                    template = template.replace('[' + key + ']', str(val))
                    template = template.replace('[this_quarter]', str(quarters[-1]))
                    template = template.replace('[previous_quarter]', str(quarters[-2]))
                # template = template.replace('[currency]', str(self.data['currency']))
            elif key in self.data[self.selected_key].keys() and len(self.data[self.selected_key][key].keys()) == 1:
                template = self.template[self.selected_key][template_key][0]
                quarters = self.sortQuarter(self.data[self.selected_key][key].keys())
                if self.quarter_list and quarters:
                    template = template.replace('[' + key + ']', str(self.data[self.selected_key][key][quarters[-1]]))
                    template = template.replace('[this_quarter]', str(quarters[-1]))
            template = template.replace('[currency]', str(self.data['currency']))
            template = template.replace('-', '')
        return template
            
    def mergeDict(self, to_send_template):
        for key in self.data['yearly']:
            key_list = sorted(self.data['yearly'][key].keys())
            test = []
            for i in key_list:
                test.append({ i: self.data['yearly'][key][i] })
            self.data['yearly'][key] = test
        for key in self.data['quarterly']:
            key_list = self.sortQuarter(self.data['quarterly'][key].keys())
            test = []
            for i in key_list:
                test.append({ i: self.data['quarterly'][key][i] })
            self.data['quarterly'][key] = test
        for key in to_send_template:
            if key in self.data:
                for i in self.data[key]:
                    self.data[key][i].append({ 'text' : to_send_template[key][i] })
        return self.data
            
    def sortQuarter(self, data):
        temp = [int(i.split("'")[1]+i.split("'")[0][1]) for i in data]
        temp.sort()
        output = ["Q"+str(i)[-1]+"'"+str(i)[:4] for i in temp]
        return output
    
    def dataChanger(self):
        changed_data = {}
        for keyz in self.org_dict:
            changed_data[keyz] = {}
            if keyz in ['yearly', 'quarterly'] and self.org_dict[keyz]:
                self.key_mapper_dict[keyz] = {}
                for key in self.org_dict[keyz]:
                    new_key = key.split('@#@')[0]
                    self.key_mapper_dict[keyz][new_key] = key
                    changed_data[keyz][new_key] = self.org_dict[keyz][key]
            else:
                changed_data[keyz] = self.org_dict[keyz]
        return changed_data
    
    def keyChanger(self, data):
        new_data = {}
        for keyz in data:
            if keyz in self.key_mapper_dict and keyz in ['yearly', 'quarterly']:
                new_data[keyz] = {}
                for key in data[keyz]:
                    n_key = self.key_mapper_dict[keyz][key]
                    new_data[keyz][n_key] = data[keyz][key]
            else:
                new_data[keyz] = data[keyz]
        # print json.dumps(new_data, indent = 4)
        return new_data
    
if __name__ == '__main__':
    obj = GeneratePattern()
    json_data = {
        "yearly" : {
        },
        "source_name" : [ 
            "kable", 
            "yahoo"
        ],
        "format" : "MILLION",
        "source_link" : [ 
            "http://intelligence.kable.co.uk/Company/Summary/, https://in.finance.yahoo.com/quote/"
        ],
        "currency" : "USD",
        "company_name" : "oracle corporation",
        "quarterly" : {
            "Operating Income@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1500474259_6" : {
                "Q1'2017" : "2959.00",
                "Q3'2016" : "2641.00",
                "Q2'2016" : "3968.00",
                "Q4'2016" : "3037.00"
            },
            "Income Before Tax@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1500474259_2" : {
                "Q1'2017" : "2698.00",
                "Q3'2016" : "2373.00",
                "Q2'2016" : "3732.00",
                "Q4'2016" : "2685.00"
            },
            "Total Revenue@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1500474259_1" : {
                "Q1'2017" : "9205.00",
                "Q3'2016" : "8595.00",
                "Q2'2016" : "10594.00",
                "Q4'2016" : "9035.00"
            },
            "Net Income@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1500474259_5" : {
                "Q1'2017" : "2239.00",
                "Q3'2016" : "1832.00",
                "Q2'2016" : "2814.00",
                "Q4'2016" : "2032.00"
            },
            "Gross Profit@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1500474259_4" : {
                "Q1'2017" : "7313.00",
                "Q3'2016" : "6819.00",
                "Q2'2016" : "8658.00",
                "Q4'2016" : "7238.00"
            },
            "Income After Tax@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1500474259_0" : {
                "Q1'2017" : "2239.00",
                "Q3'2016" : "1832.00",
                "Q2'2016" : "2814.00",
                "Q4'2016" : "2032.00"
            },
            "Cost of Revenue@#@upvote:0@#@downvote:0@#@net_result:0@#@id:1500474259_3" : {
                "Q1'2017" : "1892.00",
                "Q3'2016" : "1776.00",
                "Q2'2016" : "1936.00",
                "Q4'2016" : "1797.00"
            }
        },
        "crawled_timestamp" : "1500474259.28"
    }
    obj.startProcess(json_data)
