import json
import random
import re
from decimal import Decimal
import traceback

class GeneratePattern():
    def __init__(self):
        # with open("main.json","r") as main:
            # self.data = json.load(main)
        with open("template.json","r") as main:
            self.template = json.load(main)
        self.data = {}
        self.selected_key = ""
        self.year_list = []
        self.quarter_list = []
        self.key_list = []
        self.final_dict = {}
        
    def selectKey(self, key_list):
        key = random.choice(key_list)
        return key
    
    def startProcess(self, data):
        self.data = data
        to_select_key = [ 'yearly', 'quarterly' ]
        merged_dict = {}
        for select_key in to_select_key:
            final_dict = self.generate_template(select_key)
        if final_dict and len(final_dict.keys()) == 2:
            merged_dict = self.mergeDict(final_dict)
        return merged_dict
        
    def generate_template(self, select_key):
        self.selected_key = select_key
        to_send_template = {}
        for template_key in self.template[self.selected_key]:
            print "_" * 50
            print template_key
            index = int(random.random() * len(self.template[self.selected_key][template_key]))
            template = self.template[self.selected_key][template_key][index]
            tag_match = re.findall(r'\[(.*?)\]',template)
            self.year_list = list(set(tag_match) & set([ 'this_year', 'previous_year' ]))
            self.quarter_list = list(set(tag_match) & set([ 'this_quarter', 'previous_quarter' ]))
            self.key_list = [x for x in tag_match if x in self.data[self.selected_key]]

            if self.selected_key == 'yearly':
                print "in yearly"
                to_send_template[template_key] = self.yearlyTemplateMaker(template, template_key)
            if self.selected_key == 'quarterly':
                to_send_template[template_key] =self.quarterly(template, template_key)
        self.final_dict[select_key] = to_send_template
        return self.final_dict
    
    def yearlyTemplateMaker(self, template, template_key):
        to_send_template = {}
        for key in self.key_list:
            print template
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
                    if val > 0:
                        template = template.replace('[diff]', 'increased')
                    elif val < 0:
                        if '[diff]' in template:
                            template = template.replace('[diff]', 'decreased')
                            template = template.replace('-', '')
                    elif val == 0:
                        template = str(template_key) + " is same for [this_year] and [previous_year]"
                    template = template.replace('[' + key + ']', str(val))
                    template = template.replace('[this_year]', str(max_year))
                    template = template.replace('[previous_year]', str(min_year))
            elif key in self.data[self.selected_key].keys() and len(self.data[self.selected_key][key].keys()) == 1:
                template = self.template[self.selected_key][template_key][0]
                if self.year_list and len(self.year_list) == 1:
                    max_year = max(self.data[self.selected_key][key])
                    template = template.replace('[' + key + ']', str(self.data[self.selected_key][key][max_year]))
                    template = template.replace('[this_year]', str(max_year))
            template = template.replace('[currency]', str(self.data['currency']))
            print template
            print "_" * 50
            raw_input('??')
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
                            template = template.replace('-', '')
                    elif val == 0:
                        template = str(template_key) + " is same for [this_quarter] and [previous_quarter]"
                    template = template.replace('[' + key + ']', str(val))
                    template = template.replace('[this_quarter]', str(quarters[-1]))
                    template = template.replace('[previous_quarter]', str(quarters[-2]))
                # template = template.replace('[currency]', str(self.data['currency']))
            elif key in self.data[self.selected_key].keys() and len(self.data[self.selected_key][key].keys()) == 1:
                template = self.template[self.selected_key][template_key][0]
                quarters = self.sortQuarter(self.data[self.selected_key][key].keys())
                print self.quarter_list , len(self.quarter_list), quarters
                if self.quarter_list and quarters:
                    template = template.replace('[' + key + ']', str(self.data[self.selected_key][key][quarters[-1]]))
                    template = template.replace('[this_quarter]', str(quarters[-1]))
            template = template.replace('[currency]', str(self.data['currency']))
            # template = template.replace('-', '')
            print template
            raw_input('??')
            print "_" * 50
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
        print json.dumps(self.data, indent = 4)      
        return self.data
            
    def sortQuarter(self, data):
        print data
        temp = [int(i.split("'")[1]+i.split("'")[0][1]) for i in data]
        temp.sort()
        output = ["Q"+str(i)[-1]+"'"+str(i)[:4] for i in temp]
        return output
    
if __name__ == '__main__':
    obj = GeneratePattern()
    obj.startProcess()
